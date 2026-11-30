#!/usr/bin/env python3
"""Compare earlier running jumps from the measured E130 camera hold."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E452"
E441 = HERE.parent / "E441-four-two-west-lift-contact"
spec = spec_from_file_location("early_bridge_lift", E441 / "lift_contacts.py")
lift = module_from_spec(spec)
spec.loader.exec_module(lift)
stairs = lift.stairs
lift.OUT = OUT

FIRST, BRIDGE, SHORE, COMPOSE, PLANT = 6963, 6982, 7044, 7056, 7085
PARENT = "earlier-thin-strip"
MOVIE = lift.E130 / f"candidates/{PARENT}.fm2"
FAST = E441 / "candidates/lift-fast-shore.fm2"
FAST_TRACE = OUT.parent / "E441/fceux-earlier-thin-strip-a6-on-6970-left-prep"
RB, LB, L, A = 65, 66, 2, 128
HOLDS = (1, 2, 3, 4, 6, 8, 10, 12)


def controls():
    pinned, trace_sha = stairs.pinned(lift.ARCHIVE / f"fceux-{PARENT}-001", MOVIE, FIRST, BRIDGE)
    fast, fast_sha = stairs.pinned(FAST_TRACE, FAST, 6968, COMPOSE)
    first = lift.observe(FIRST, pinned[FIRST])
    assert (first["x16"], first["raw"], first["force"], first["side_timer"], pinned[FIRST][0x33]) == (14028, 24, 140, 1, 3)
    benchmarks = {f: lift.observe(f, fast[f]) for f in (BRIDGE, SHORE, COMPOSE)}
    assert (benchmarks[BRIDGE]["x16"], benchmarks[SHORE]["x16"], benchmarks[SHORE]["gap"]) == (14684, 17164, 131)
    return pinned, benchmarks, dict(e130_trace_sha256=trace_sha, e441_trace_sha256=fast_sha,
                                   e441_movie_sha256=lift.helper.digest(FAST))


def restarts():
    options = {}
    for launch, held, prep in product(range(6965, 6970), HOLDS, (RB, LB, L)):
        pads = dict.fromkeys(range(FIRST + 1, COMPOSE + 1), RB)
        pads[launch - 1] = prep
        pads.update({f: RB | A for f in range(launch, launch + held)})
        options[f"a{held}-on-{launch}-prep{prep}"] = pads
    return options


def replay(label, plans, end, parent, limit):
    lift.LAST = end
    original = stairs.movie_pads(MOVIE)
    trials = [stairs.edited_trial(name, pads, original) for name, pads in plans.items()]
    assert FIRST + (len(trials) + 2) * (end - FIRST) <= limit
    observed, receipt = lift.replay(label, MOVIE, FIRST, trials, parent)
    observed.pop("baseline")
    return observed, receipt


def summary(rows):
    points = {f: lift.observe(f, ram) for f, ram in rows.items()}
    shore = next((v for v in points.values() if v["x16"] >= 996 * 16 and v["live"] and v["grounded"]
                  and v["y"] in (176, 192) and v["lift_flag"] in (0xFF, None)), None)
    stopped = [stop for f, row in points.items() if f > FIRST and (stop := lift.west_stop(points[f - 1], row))]
    vine = next((points[f] for f, r in rows.items() if r[0x398] and r[0x14] and r[0x1B] == 47), None)
    plant = next((f for f, r in rows.items() if any(r[0x0F + i] and r[0x16 + i] == 13
                  and r[0x6E + i] * 256 + r[0x87 + i] == 1352 for i in range(6))), None)
    first_cap = next((f for f, v in points.items() if v["live"] and v["raw"] == 40), None)
    first_lift_band = next((v for v in points.values() if 927 * 16 <= v["x16"] < 935 * 16 and v["live"]), None)
    return dict(bridge=points[BRIDGE], first_shore=shore, sample_7044=points[SHORE], sample_7056=points[COMPOSE],
                first_cap=first_cap, first_vine=vine, first_source_plant=plant, west_stops=stopped,
                first_lift_band=first_lift_band)


def pins(label, case, samples):
    lift.ROUTES[PARENT] = (FIRST, BRIDGE, 6965, 6969)
    lift.LAST = max(samples)
    proof = lift.pin(label, case, samples, False, end=lift.LAST)
    movie = lift.movie_for(label, case)
    selected = HERE / "candidates" / ("earlier-bridge-vine.fm2" if label.endswith("-coast") else "earlier-bridge-restart.fm2")
    selected.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, selected)
    return dict(proof, movie=selected.relative_to(HERE).as_posix())


def run(screen_only):
    parent, benchmarks, sources = controls()
    plans = restarts()
    assert len(plans) == 120
    initial, first = replay(PARENT, plans, COMPOSE, parent, 19_000)
    score = {case: summary(rows) for case, rows in initial.items()}
    fastest_bridge = max((case for case, row in score.items() if row["bridge"]["live"]),
                         key=lambda case: score[case]["bridge"]["x16"], default=None)
    fast_shore = [case for case, row in score.items() if row["first_shore"] and row["sample_7056"]["live"]
                  and row["sample_7056"]["raw"] == 40 and row["sample_7056"]["gap"] >= 131]
    on_pace = [case for case in fast_shore if score[case]["sample_7056"]["gap"] >= 132
               and score[case]["sample_7044"]["x16"] >= 17066]
    winner = max(on_pace or fast_shore, key=lambda case: (score[case]["sample_7044"]["x16"],
                 score[case]["sample_7056"]["gap"], score[case]["bridge"]["x16"]), default=None)
    improve = winner and (winner in on_pace or score[winner]["sample_7044"]["x16"] > benchmarks[SHORE]["x16"])
    second, extra, proof, vine_proof, bridge_proof = None, {}, None, None, None
    if improve:
        tests = {}
        for launch, held in product(range(7003, 7007), (20, 24, 28)):
            pads = {f: RB for f in range(COMPOSE + 1, PLANT + 1)} | plans[winner]
            pads.update({f: RB | A for f in range(launch, launch + held)})
            tests[f"vine-a{held}-on-{launch}"] = pads
        vines, second = replay(f"{PARENT}-coast", tests, PLANT, parent, 9_000)
        extra = {name: summary(rows) for name, rows in vines.items()}
        live_vines = [name for name, row in extra.items() if row["first_vine"] and row["first_source_plant"] is None
                      and row["sample_7056"]["live"] and row["sample_7056"]["raw"] == 40 and row["sample_7056"]["gap"] >= 131
                      and row["sample_7056"]["x16"] >= score[winner]["sample_7056"]["x16"]]
        if not screen_only:
            proof = pins(PARENT, winner, initial[winner])
            if live_vines:
                vine_case = max(live_vines, key=lambda case: extra[case]["sample_7056"]["x16"])
                vine_proof = pins(f"{PARENT}-coast", vine_case, vines[vine_case])
    elif not screen_only and fastest_bridge:
        bridge = score[fastest_bridge]["bridge"]
        if bridge["gap"] >= 131 and bridge["x16"] > benchmarks[BRIDGE]["x16"]:
            bridge_proof = pins(PARENT, fastest_bridge, initial[fastest_bridge])
    lift.helper.report(OUT / "all-results.json", dict(initial=score, vine=extra))
    return dict(sources=sources, control=benchmarks, first=first, second=second, far_shore_options=len(fast_shore),
                bridge_leader=dict(case=fastest_bridge, **score[fastest_bridge]) if fastest_bridge else None,
                shore_leader=dict(case=winner, **score[winner]) if winner else None, pinned_shore=proof,
                pinned_bridge=bridge_proof,
                vine_trials=extra, pinned_vine=vine_proof)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screen-only", action="store_true", help="skip independent FCEUX playback")
    print(json.dumps(run(parser.parse_args().screen_only), indent=2))
