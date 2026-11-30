#!/usr/bin/env python3
"""Measure lift approach height under bounded NES controller changes."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E457"
E441 = HERE.parent / "E441-four-two-west-lift-contact"
E452 = HERE.parent / "E452-four-two-earlier-bridge-restart"
spec = spec_from_file_location("lift_height_replay", E441 / "lift_contacts.py")
lift = module_from_spec(spec)
spec.loader.exec_module(lift)
stairs = lift.stairs

FIRST, BRIDGE, SHORE, LAST = 6963, 6982, 7044, 7056
SOURCE = lift.E130 / "candidates/earlier-thin-strip.fm2"
FAST = E441 / "candidates/lift-fast-shore.fm2"
EARLY = E452 / "candidates/earlier-bridge-restart.fm2"
SOURCE_PIN = lift.ARCHIVE / "fceux-earlier-thin-strip-001"
FAST_PIN = OUT.parent / "E441/fceux-earlier-thin-strip-a6-on-6970-left-prep"
EARLY_PIN = OUT.parent / "E452/fceux-earlier-thin-strip-a1-on-6966-prep66"
R, L, B, A = 1, 2, 64, 128


def controls():
    stock, stock_sha = stairs.pinned(SOURCE_PIN, SOURCE, FIRST, BRIDGE)
    fast, fast_sha = stairs.pinned(FAST_PIN, FAST, 6968, LAST)
    early, early_sha = stairs.pinned(EARLY_PIN, EARLY, FIRST, LAST)
    root = lift.observe(FIRST, stock[FIRST])
    assert (root["x16"], root["y"], root["raw"], root["force"], root["camera"], root["side_timer"]) == (14028, 176, 24, 140, 745, 1)
    assert (lift.observe(BRIDGE, fast[BRIDGE])["x16"], lift.observe(SHORE, fast[SHORE])["x16"]) == (14684, 17164)
    marker = lift.observe(6986, early[6986])
    assert (marker["x16"], marker["player_box"][1], marker["lift_box"][3]) == (14865, 197, 180)
    assert early[FIRST] == stock[FIRST]
    return (stock, fast, early), dict(e130_trace_sha256=stock_sha, e441_trace_sha256=fast_sha,
                                     e452_trace_sha256=early_sha, e452_box_6986=marker)


def restarts():
    windows = ((range(6966, 6970), (5, 7, 9, 11, 13, 16, 20, 24, 32)),
               (range(6970, 6974), (3, 5, 7, 9, 10, 11, 13, 15, 22, 24, 28, 32)))
    histories = {}
    for dates, holds in windows:
        for launch, held in product(dates, holds):
            pads = dict.fromkeys(range(FIRST + 1, LAST + 1), R | B)
            pads[launch - 1] = L | B
            pads.update({f: R | B | A for f in range(launch, launch + held)})
            histories[f"a{held}-on-{launch}"] = pads
    for hold in (4, 6):
        pads = dict.fromkeys(range(FIRST + 1, LAST + 1), R | B)
        pads[6968] = L | B
        pads.update({f: R | B | A for f in range(6969, 6969 + hold)})
        histories[f"control-a{hold}-on-6969"] = pads
    for label, movie in (("control-e441", FAST), ("control-e452", EARLY)):
        bits = stairs.movie_pads(movie)
        histories[label] = {f: lift.decode(bits[f - 1]) for f in range(FIRST + 1, LAST + 1)}
    assert len(histories) == 88
    return histories


def compare(label, plans, expected, maximum):
    original = stairs.movie_pads(SOURCE)
    trials = [stairs.edited_trial(name, pads, original) for name, pads in plans.items()]
    assert FIRST + (len(trials) + 2) * (LAST - FIRST) <= maximum
    native, proof = lift.replay(label, SOURCE, FIRST, trials, expected)
    native.pop("baseline")
    return native, proof


def score(trace):
    points = {f: lift.observe(f, ram) for f, ram in trace.items()}
    summary = lift.summarize(trace)
    west = []
    for f, row in points.items():
        if not row["live"] or row["lift_box"] is None:
            continue
        left, top, _, bottom = row["lift_box"]
        _, player_top, right, player_bottom = row["player_box"]
        if 0 <= right - left < 8 and 927 * 16 - 16 <= row["x16"] < 935 * 16:
            depth = player_bottom - top
            miss = max(0, -depth, depth - 5)
            west.append(dict(row, top_depth=depth, top_band_miss=miss, below=player_top - bottom))
    nearest = min(west, key=lambda row: (row["top_band_miss"], row["frame"])) if west else None
    return dict(bridge=points[BRIDGE], shore_checkpoint=points[SHORE], end=points[LAST],
                nearest_west_box=nearest, first_west_box=west[0] if west else None,
                first_shore=summary["first_shore"], top_range=summary["top_range"],
                west_stops=summary["side"])


def trim(schedule, scores, control):
    options = [name for name, row in scores.items() if not name.startswith("control-")
               and row["bridge"]["live"] and row["bridge"]["x16"] > control["bridge"]["x16"]
               and row["nearest_west_box"]]
    options.sort(key=lambda name: (scores[name]["nearest_west_box"]["top_band_miss"], -scores[name]["bridge"]["x16"]))
    picks = []
    for name in options:
        box = scores[name]["nearest_west_box"]
        signature = (box["frame"], box["x16"], box["y"], box["raw"], box["vy"], box["top_depth"])
        if signature not in {row[0] for row in picks}:
            picks.append((signature, name))
        if len(picks) == 2:
            break
    changed = {}
    for _, name in picks:
        for start, (direction, count) in product(range(6973, 6978), ((L, 1), (L, 2), (0, 1))):
            pads = dict(schedule[name])
            for f in range(start, start + count):
                assert pads[f] & (R | L) == R
                pads[f] = (pads[f] & ~(R | L)) | direction
            changed[f"{name}-trim{direction}-{start}-{count}"] = pads
    assert len(changed) <= 30
    return changed, [name for _, name in picks]


def pin(label, name, native, retained="lift-release-carry.fm2"):
    movie = lift.movie_for(label, name)
    first, last = min(native), max(native)
    for suffix, driver in (("", "minimal"), ("-retry", "offscreen")):
        folder = OUT / f"fceux-{name}{suffix}"
        validation = folder / "validation.json"
        if not folder.exists():
            subprocess.run([sys.executable, "-B", str(lift.helper.VERIFY), "--movie", str(movie), "--out", str(folder),
                            "--start", str(first), "--end", str(last)], cwd=ROOT,
                           env=dict(os.environ, QT_QPA_PLATFORM=driver, SDL_VIDEODRIVER="dummy"), check=False,
                           stdout=sys.stderr)
        if validation.exists() and lift.helper.load(validation)["status"] == "complete":
            break
    else:
        raise RuntimeError(f"No completed FCEUX replay for {name}")
    observed, sha = stairs.pinned(folder, movie, first, last)
    assert observed == native
    proof = dict(movie_sha256=lift.helper.digest(movie), trace_sha256=sha, matching_samples=len(native))
    if retained:
        keep = HERE / "candidates" / retained
        keep.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, keep)
        proof["movie"] = keep.relative_to(HERE).as_posix()
    return proof


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    lift.OUT, lift.LAST = OUT, LAST
    (stock, fast, early), sources = controls()
    plans = restarts()
    initial, checked = compare("release", plans, stock, 16_000)
    assert all(initial["control-e441"][f] == value for f, value in fast.items())
    assert initial["control-e452"] == early
    scores = {name: score(trace) for name, trace in initial.items()}
    control = scores["control-e441"]
    trims, trim_roots = trim(plans, scores, control)
    finish, next_proof = compare("trim", trims, stock, 10_500) if trims else ({}, None)
    recovered = {name: score(trace) for name, trace in finish.items()}
    lift.helper.report(OUT / "all-results.json", dict(release=scores, trim=recovered))
    cases = {name: row for name, row in (scores | recovered).items() if not name.startswith("control-")}
    live = {name: row for name, row in cases.items() if row["first_shore"] and row["end"]["live"] and row["end"]["raw"] == 40}
    faster = {name: row for name, row in live.items() if row["end"]["gap"] >= 131
              and row["shore_checkpoint"]["x16"] > control["shore_checkpoint"]["x16"]
              and row["end"]["x16"] > control["end"]["x16"]}
    pace = {name: row for name, row in live.items() if row["end"]["gap"] >= 132
            and row["shore_checkpoint"]["x16"] >= 17066}
    eligible = faster | pace
    winner = max(eligible, key=lambda name: (name in pace, eligible[name]["end"]["x16"]), default=None)
    proof = pin("release" if winner in initial else "trim", winner, (initial | finish)[winner]) if winner else None
    best_shore = max(live, key=lambda name: (live[name]["shore_checkpoint"]["x16"], live[name]["end"]["gap"]), default=None)
    best_bridge = max(cases, key=lambda name: (cases[name]["bridge"]["live"], cases[name]["bridge"]["x16"]))
    output = dict(sources=sources, controls={name: row for name, row in scores.items() if name.startswith("control-")},
                  release=dict(checked, initial_trials=len(plans) - 4), trim=next_proof, trim_roots=trim_roots,
                  trim_trials=len(trims), live_capped_shore=len(live), faster_shore=len(faster), new_pace=len(pace),
                  best_shore=dict(case=best_shore, **live[best_shore]) if best_shore else None,
                  best_bridge=dict(case=best_bridge, **cases[best_bridge]),
                  closest_trim_roots={name: scores[name] for name in trim_roots}, pinned=proof)
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
