#!/usr/bin/env python3
"""Carry the stock NES Mario 6943 brick restart through the lift and shore."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E472"
E470 = HERE.parent / "E470-four-two-6943-release-phase"
E457 = HERE.parent / "E457-four-two-lift-release-heights"
spec = spec_from_file_location("e472_lift_height", E457 / "height.py")
height = module_from_spec(spec)
spec.loader.exec_module(height)
lift, stairs = height.lift, height.stairs
FIRST, BRIDGE, SHORE, LAST, GATE = 6967, 6982, 7044, 7056, 7152
R, L, B, A = 1, 2, 64, 128
REQUIRED_X16 = 1336 * 16 + 10
SOURCES = {
    "x745": ("earlier-release-jump.fm2", "pin-hold1-turn6968-b0-a1-retry", 14585),
    "x746": ("east-camera-restart.fm2", "pin-east-0-plain-a1-retry", 14593),
}


def controls():
    fast, fast_sha = stairs.pinned(height.FAST_PIN, height.FAST, FIRST + 1, LAST)
    proof, inputs = {}, {}
    for label, (name, archive, x16) in SOURCES.items():
        movie = E470 / "candidates" / name
        observed, sha = stairs.pinned(OUT.parent / "E470" / archive, movie, FIRST, BRIDGE)
        bridge = lift.observe(BRIDGE, observed[BRIDGE])
        assert (bridge["x16"], bridge["y"], bridge["raw"], bridge["gap"]) == (x16, 151, 40, 131)
        proof[label] = dict(trace_sha256=sha, movie_sha256=lift.helper.digest(movie), bridge=bridge)
        inputs[label] = movie, observed
    proof["e441"] = dict(trace_sha256=fast_sha, bridge=lift.observe(BRIDGE, fast[BRIDGE]),
                        shore=lift.observe(SHORE, fast[SHORE]))
    return inputs, proof


def plan(launch, held):
    rows = dict.fromkeys(range(FIRST + 1, LAST + 1), R | B)
    rows[launch - 1] = L
    rows.update(dict.fromkeys(range(launch, launch + held), R | B | A))
    return rows


def initial_plans():
    options = {(6969, n): plan(6969, n) for n in (*range(1, 13), 16, 20, 24, 28)}
    options.update({(6970, n): plan(6970, n) for n in (1, 2, 3, 4, 5, 6, 8, 10, 12, 16)})
    return {f"a{count}-on-{launch}": rows for (launch, count), rows in options.items()}


def later_plans():
    return {f"a{count}-on-{launch}": plan(launch, count)
            for launch, count in product(range(6971, 6975), (1, 2, 3, 6))}


def prep_plans():
    variants = {}
    for launch in (6973, 6974):
        for held, prep in (*product((5, 6, 7), (R | B, L | B, L | R | B, B)),
                           *product((7, 8, 9), (L,))):
            rows = plan(launch, held)
            rows[launch - 1] = prep
            variants[f"a{held}-on-{launch}-prep{prep}"] = rows
    return variants


def check(label, source, plans):
    movie, expected = source
    old = stairs.movie_pads(movie)
    trials = [stairs.edited_trial(name, rows, old) for name, rows in plans.items()]
    observations, proof = lift.replay(label, movie, FIRST, trials, expected)
    return observations, proof


def describe(rows):
    primary = height.score(rows)
    points = {f: lift.observe(f, ram) for f, ram in rows.items()}
    head = next((f for f in range(FIRST + 2, 6982)
                 if points[f - 1]["vy"] <= -2 and points[f]["vy"] in (0, 1)
                 and 888 * 16 <= points[f]["x16"] < 904 * 16
                 and 144 <= points[f]["y"] + 18 < 160), None)
    shore = primary["shore_checkpoint"]
    projected = shore["x16"] + (GATE - SHORE) * 40 if shore["live"] else None
    return primary | dict(head=points[head] if head else None, projected_x16=projected,
                          holds_gate=bool(projected and projected >= REQUIRED_X16 and shore["raw"] == 40
                                          and shore["gap"] >= 132 and primary["first_shore"]))


def score(row):
    live = row["first_shore"] is not None and row["end"]["live"] and row["end"]["raw"] == 40
    bridge = row["bridge"]
    near = row["nearest_west_box"]
    return (row["holds_gate"], live, row["top_range"] is not None,
            -near["top_band_miss"] if near else -999, bridge["x16"])


def adaptive_plans(ranked, all_plans, all_results):
    seed = next((label for label in ranked if all_results[label]["nearest_west_box"]), None)
    if seed is None:
        return {}, None
    original = all_plans[seed]
    trials = {}
    for f, direction in product((6975, 6976, 6977, 6979, 6981, 6983), (L, 0)):
        rows = original.copy()
        rows[f] = (rows[f] & ~(L | R)) | direction
        trials[f"{seed}-trim-{f}-{direction}"] = rows
    return trials, seed


def physical_plan_checks(brief, reference, sources):
    all_rows = [row for report in brief.values() for row in report.values()]
    paced = [row for row in all_rows if row["holds_gate"]]
    e470_open = [source["bridge"]["x16"] for source in sources.values() if "movie_sha256" in source]
    most = max(e470_open)
    budget = most + (GATE - BRIDGE) * 40 - REQUIRED_X16
    return dict(e470_best_bridge_x16=most, maximum_cap_x16=budget + REQUIRED_X16, disposable_loss_x16=budget,
                one_west_correction_x16=budget + REQUIRED_X16 - 16, e441_reference_x16=reference["shore"]["x16"],
                paced_histories=len(paced))


def run(confirm):
    OUT.mkdir(parents=True, exist_ok=True)
    height.HERE = HERE
    lift.OUT = OUT
    lift.LAST = LAST
    inputs, roots = controls()
    all_scores, candidates, receipts, detailed, pins = {}, {}, {}, {}, {}
    for label, source in inputs.items():
        plans = initial_plans()
        batch = f"{label}-height"
        observed, proof = check(batch, source, plans)
        control = describe(observed.pop("baseline"))
        scores = {name: describe(rows) for name, rows in observed.items()}
        order = sorted(scores, key=lambda name: score(scores[name]), reverse=True)
        variants, seed = adaptive_plans(order, plans, scores)
        batch_two = f"{label}-trim"
        if variants:
            trimmed, second = check(batch_two, source, variants)
            trimmed.pop("baseline")
            tscores = {name: describe(rows) for name, rows in trimmed.items()}
        else:
            trimmed, second, tscores = {}, None, {}
        batch_three = f"{label}-later"
        later, third = check(batch_three, source, later_plans())
        later.pop("baseline")
        lscores = {name: describe(rows) for name, rows in later.items()}
        batch_four = f"{label}-prep"
        if label == "x746" and any(row["top_range"] for row in lscores.values()):
            prep, fourth = check(batch_four, source, prep_plans())
            prep.pop("baseline")
            assert fourth["counters"]["emulated_frames"] <= 10_000
        else:
            prep, fourth = {}, None
        pscores = {name: describe(rows) for name, rows in prep.items()}
        all_scores[label] = scores | tscores | lscores | pscores
        receipts[label] = dict(first=proof, trim=second, later=third, prep=fourth, trim_seed=seed)
        detailed[label] = dict(control=control, by_name=all_scores[label])
        for tag, traces in ((batch, observed), (batch_two, trimmed), (batch_three, later), (batch_four, prep)):
            for name, trace in traces.items():
                candidates[label, name] = trace, tag
    assert sum(arm["counters"]["emulated_frames"] for runs in receipts.values()
               for arm in (runs["first"], runs["trim"], runs["later"]) if arm) <= 55_000
    results = {}
    for label in inputs:
        scores = all_scores[label]
        live = {name: row for name, row in scores.items()
                if row["first_shore"] and row["end"]["live"] and row["end"]["raw"] == 40}
        best_bridge = max(scores, key=lambda name: (scores[name]["bridge"]["live"], scores[name]["bridge"]["x16"]))
        best_shore = max(live, key=lambda name: (live[name]["holds_gate"], live[name]["shore_checkpoint"]["x16"]),
                         default=None)
        nearest = min((name for name in scores if scores[name]["nearest_west_box"]),
                      key=lambda name: (scores[name]["nearest_west_box"]["top_band_miss"],
                                        -scores[name]["bridge"]["x16"]), default=None)
        results[label] = dict(restored=detailed[label]["control"], number=len(scores), live_shores=len(live),
                              pinned_shore=best_shore, head_bumps=sum(row["head"] is not None for row in scores.values()),
                              top_landings=sum(row["top_range"] is not None for row in scores.values()),
                              stops=sum(bool(row["west_stops"]) for row in scores.values()),
                              significant={name: scores[name] for name in (best_bridge, best_shore, nearest)
                                           if name is not None})
        if confirm and best_shore:
            trace, batch = candidates[label, best_shore]
            height.OUT = OUT / f"pinned-{label}"
            height.OUT.mkdir(exist_ok=True)
            pins[label] = height.pin(batch, best_shore, trace, f"{label}-lift-and-shore.fm2")
    lift.helper.report(OUT / "all-results.json", detailed)
    return dict(roots=roots, batches=receipts, results=results, pins=pins,
                pace=physical_plan_checks(all_scores, roots["e441"], roots))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pin", action="store_true")
    print(json.dumps(run(parser.parse_args().pin), indent=2))
