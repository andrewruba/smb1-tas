#!/usr/bin/env python3
"""Change the short running jump after E461's held-camera release."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import argparse
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E480"
PARENT = HERE.parent / "E461-four-two-stacked-strip-release-phase"
MOVIE = PARENT / "candidates/release-force.fm2"
ARCHIVE = OUT.parent / "E461/carry-trial-0023"
E457 = HERE.parent / "E457-four-two-lift-release-heights"
spec = spec_from_file_location("e480_lift_height", E457 / "height.py")
height = module_from_spec(spec)
spec.loader.exec_module(height)
lift, stairs = height.lift, height.stairs
START, BRIDGE, SCREEN, SHORE, END = 6938, 6982, 6995, 7044, 7055
R, L, B, A = 1, 2, 64, 128


def original():
    samples, sha = stairs.pinned(ARCHIVE, MOVIE, START, END)
    e461 = lift.helper.load(PARENT / "evidence.json")["release"]["pinned"]["trial-0023"]
    assert sha == e461["carry_trace_sha256"] and lift.helper.digest(MOVIE) == e461["movie_sha256"]
    held = lift.observe(START, samples[START])
    assert (held["x16"], held["y"], held["camera"], held["raw"], held["force"], held["side_timer"]) == (
        13004, 112, 681, 24, 140, 1)
    assert samples[START][0x33] == 3 and samples[START][0x755] >= 112
    return samples, sha


def schedules(pads):
    base = {f: lift.decode(pads[f - 1]) for f in range(START + 1, 6953)}
    assert set(base.values()) == {R | B, R | B | A} and base[6944] == R | B | A
    no_jump = {f: pad & ~A for f, pad in base.items()}
    options = {"no-jump": no_jump}
    for launch, count, prep in product(range(6939, 6948), (1, 2, 4, 6), (R | B, L, L | B, L | R | B, B)):
        if launch == START + 1 and prep != R | B:
            continue
        rows = no_jump.copy()
        if launch - 1 in rows:
            rows[launch - 1] = prep
        rows.update(dict.fromkeys(range(launch, launch + count), R | B | A))
        options[f"a{count}-{launch}-prep{prep}"] = rows
    for launch, count, prep in product(range(6941, 6947), (1, 2), (L | B, L | R | B)):
        rows = no_jump.copy()
        rows[launch - 2] = rows[launch - 1] = prep
        rows.update(dict.fromkeys(range(launch, launch + count), R | B | A))
        options[f"a{count}-{launch}-double{prep}"] = rows
    choices, seen = {}, {tuple(base.values())}
    for name, rows in options.items():
        fingerprint = tuple(rows.values())
        if fingerprint not in seen:
            choices[name] = rows
            seen.add(fingerprint)
    assert len(choices) <= 200
    return choices


def compare(label, end, plans, pinned, pads):
    lift.OUT, lift.LAST = OUT, end
    trials = [stairs.edited_trial(case, rows, pads) for case, rows in plans.items()]
    observed, proof = lift.replay(label, MOVIE, START, trials, {f: pinned[f] for f in range(START, end + 1)})
    for f, ram in observed["baseline"].items():
        assert ram == pinned[f]
    return observed, proof


def scan(rows, end):
    positions = {f: lift.observe(f, ram) for f, ram in rows.items()}
    contact = lift.summarize(rows)
    live = [row for row in positions.values() if row["live"]]
    release = positions[START + 1]
    assert release["side_timer"] == 0 and release["sides"] == 255
    world_motion = release["x16"] // 16 - positions[START]["x16"] // 16
    camera_motion = release["camera"] - positions[START]["camera"]
    assert world_motion == camera_motion == rows[START + 1][0x6FF]
    point = {
        "release": release,
        "bridge": positions[BRIDGE],
        "end": positions[end],
        "first_raw40": next((row["frame"] for row in live if row["raw"] == 40), None),
        "first_east_correction": next((row["frame"] for row in live if row["side_timer"] == 16
                                       and row["raw"] == 0 and not row["sides"] & L), None),
        "max_live_gap": max(row["gap"] for row in live),
        "first_lift_support": contact["top_range"][0] if contact["top_range"] else None,
        "first_shore": contact["first_shore"],
        "west_stops": [row["frame"] for row in contact["side"]],
    }
    if end >= SHORE:
        point["shore_checkpoint"] = positions[SHORE]
    return point


def continuation(screened, parent):
    def rank(case):
        b = screened[case]["bridge"]
        s = screened[case]["end"]
        return (b["gap"] >= 132, s["raw"] == 40, s["x16"],
                -(screened[case]["first_lift_support"] or SCREEN + 1), -b["x16"])

    valid = (name for name, row in screened.items() if name != "baseline"
             and row["end"]["live"] and row["bridge"]["live"]
             and (row["max_live_gap"] > 131 or row["first_lift_support"]))
    leaders, seen = [], set()
    for name in sorted(valid, key=rank, reverse=True):
        r = screened[name]
        point = r["end"]
        signature = tuple(point[k] for k in ("x16", "y", "raw", "force", "gap", "vy", "yfrac", "lift_flag"))
        if signature in seen:
            continue
        seen.add(signature)
        earlier_lift = (r["first_lift_support"] is not None
                        and r["first_lift_support"] < parent["first_lift_support"])
        if r["bridge"]["x16"] >= parent["bridge"]["x16"] or earlier_lift or r["bridge"]["gap"] >= 132:
            leaders.append(name)
        if len(leaders) == 8:
            break
    return leaders


def run(pin):
    OUT.mkdir(parents=True, exist_ok=True)
    height.HERE, height.OUT = HERE, OUT
    pinned, sha = original()
    pads = stairs.movie_pads(MOVIE)
    plans = schedules(pads)
    observed, proof = compare("screen", SCREEN, plans, pinned, pads)
    assert proof["counters"]["emulated_frames"] <= 19_000
    screened = {case: scan(rows, SCREEN) for case, rows in observed.items()}
    parent = screened["baseline"]
    names = continuation(screened, parent)
    carried, further = compare("carry", END, {name: plans[name] for name in names}, pinned, pads)
    assert further["counters"]["emulated_frames"] <= 9_000
    for case, rows in carried.items():
        assert all(rows[f] == ram for f, ram in observed[case].items())
    shore_results = {case: scan(rows, END) for case, rows in carried.items()}
    source = shore_results["baseline"]["shore_checkpoint"]
    eligible = {case: row for case, row in shore_results.items() if case != "baseline" and row["first_shore"]
                and row["shore_checkpoint"]["raw"] == 40 and row["shore_checkpoint"]["gap"] >= source["gap"]
                and (row["shore_checkpoint"]["x16"] > source["x16"] or row["shore_checkpoint"]["gap"] > source["gap"])}
    winner = max(eligible, key=lambda name: (eligible[name]["shore_checkpoint"]["gap"],
                                            eligible[name]["shore_checkpoint"]["x16"]), default=None)
    pin_receipt = height.pin("carry", winner, carried[winner], "stacked-running-launch.fm2") if pin and winner else None
    bridge_best = max((name for name in screened if name != "baseline"),
                      key=lambda name: (screened[name]["bridge"]["live"], screened[name]["bridge"]["x16"]))
    lift.helper.report(OUT / "all-screens.json", screened)
    return dict(parent_trace_sha256=sha, screen=proof, carry=further, number=len(plans), bridge_best=bridge_best,
                bridge_best_result=screened[bridge_best], first_raw40=min(row["first_raw40"] for row in screened.values()
                                                                        if row["first_raw40"] is not None),
                wider_live_gap=sum(row["max_live_gap"] >= 132 for row in screened.values()),
                east_corrections=sum(row["first_east_correction"] is not None for row in screened.values()),
                above_baseline_x=sum(row["bridge"]["live"] and row["bridge"]["x16"] > parent["bridge"]["x16"]
                                     for row in screened.values()),
                lift_supports=sum(row["first_lift_support"] is not None for row in screened.values()) - 1,
                carried={name: shore_results[name] for name in ("baseline", *names)},
                winning_schedule=plans.get(winner), winner=winner, pin=pin_receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pin", action="store_true")
    print(json.dumps(run(parser.parse_args().pin), indent=2))
