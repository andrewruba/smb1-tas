#!/usr/bin/env python3
"""Compare a grounded skid and launch during the stock 4-2 wall recovery."""

import argparse
from collections import Counter
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E297"
PREVIOUS = ROOT / "experiments/E294-four-two-low-force-wall-recovery"
PARENT = PREVIOUS / "candidates/recovery.fm2"
ARCHIVE = ROOT / "local/experiments/E294/direct-recovery"
MOVIE_HASH = "2274bd42b248c6123acbb255386f6420be4c1ba78b4849fa54ea30ea0b4145fa"
TRACE_HASH = "6509bf06dd9d3f513b3ee51e48c9ed808060a1c1a9aef928bae1315a81c98ff5"
FIRST, END = 6796, 6843
N, L, R, LR, B = "........", ".L....B.", "R.....B.", "RL....B.", "......B."
TARGET_X, TARGET_OFFSET = 9026, 132
WITNESS = HERE / "candidates/refreshed-camera.fm2"
sys.path.insert(0, str(PREVIOUS))
import recover as previous

bound, digest, load = previous.bound, previous.digest, previous.load


def pinned():
    movie, trace = ARCHIVE / "validation.json", ARCHIVE / "trace.csv"
    receipt = load(movie)
    assert receipt["status"] == "complete"
    assert receipt["hashes"]["movie"] == digest(PARENT) == MOVIE_HASH
    assert receipt["trace_sha256"] == digest(trace) == TRACE_HASH
    assert receipt["hashes"]["rom"] == previous.TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == previous.TOOLCHAIN["fceux"]["binary_sha256"]
    data = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in bound.rows(trace)
            if FIRST <= int(row["frame"]) <= END}
    assert list(data) == list(range(FIRST, END + 1))
    assert all(len(ram) == 2048 for ram in data.values())
    start = previous.point(FIRST, data[FIRST])
    assert (start["x"], start["y"], start["camera"], start["speed"], start["cache"], start["force"],
            start["facing"], start["moving"], start["side_timer"], start["state"]) == (
                478.4375, 128, 361, 1, 1, 184, 2, 1, 15, 0)
    original = previous.archive()
    fast = [(frame, bound.camera(data[frame]), bound.position(data[frame]) / 16) for frame in (6810, 6811, 6812)]
    assert fast == [(6810, 361, 490.125), (6811, 362, 491.625), (6812, 364, 493.125)]
    assert all(bound.camera(original[frame]) == 361 for frame in (6810, 6811, 6812, 6813))
    return data, dict(fast_camera_steps=fast, stock_last_hold=6813, stock_camera=361)


def config():
    schedules = {}

    def add(name, preparation, launch, direction, hold):
        inputs = {**dict.fromkeys(range(FIRST + 1, END + 1), R), **preparation}
        inputs.update(dict.fromkeys(range(launch, launch + hold), R[:-1] + "A"))
        inputs[launch] = direction + "....BA"
        schedules.setdefault(tuple(inputs.items()), name)

    for reset, (pi, pre), (si, skid), hold, (mi, direction) in product(
            range(6797, 6801), enumerate((R, LR)), enumerate((B, L)), (1, 2, 3),
            enumerate(previous.HORIZONTAL)):
        before = {**dict.fromkeys(range(FIRST + 1, reset), pre), reset: skid}
        add(f"reset{reset}-p{pi}-s{si}-next-a{hold}-m{mi}", before, reset + 1, direction, hold)
        for gi, wait in enumerate((N, LR)):
            add(f"reset{reset}-p{pi}-s{si}-g{gi}-a{hold}-m{mi}", {**before, reset + 1: wait},
                reset + 2, direction, hold)
    for launch, (pi, pre), hold, (mi, direction) in product(
            range(6799, 6803), enumerate((R, LR)), (1, 2, 3), enumerate(previous.HORIZONTAL)):
        add(f"steady{launch}-p{pi}-a{hold}-m{mi}", dict.fromkeys(range(FIRST + 1, launch), pre),
            launch, direction, hold)
    trials = [dict(id=name, edits=previous.edits(dict(pads))) for pads, name in schedules.items()]
    assert len(trials) <= 816
    return previous.config(FIRST, trials, [(FIRST, 6824), (END, END)], 46_000)


def shelf_key(frame, ram):
    return frame, bound.position(ram), bound.camera(ram), bound.movement(ram), ram[0x785]


def supports_possible(key):
    frame, x, camera, state, timer = key
    last_held = x + bound.relaxed_motion(state[0], max(0, timer - 1))
    ceiling = x + bound.relaxed_motion(state[0], END - frame)
    return last_held // 16 - camera, ceiling


def collect():
    archive, camera_steps = pinned()
    samples, receipt = previous.native("reset", PARENT, config())
    baseline = samples.pop("baseline")
    assert all(archive[frame] == ram for frame, ram in baseline.items())
    stats = Counter()
    shelves, refresh_frames, outcomes = {}, Counter(), []
    for name, frames in samples.items():
        refreshes = [frame for frame, ram in frames.items()
                     if frame > FIRST and ram[0x785] == 16 and ram[0x490] & 2 == 0]
        if refreshes:
            stats["refresh"] += 1
            refresh_frames[refreshes[-1]] += 1
        landing = next((frame for frame, ram in frames.items()
                        if frame > FIRST and frame < 6825 and
                        tuple(ram[i] for i in (0x0E, 0x1D, 0xCE, 0x490, 0x704)) == (8, 0, 112, 255, 0)), None)
        if landing is None:
            continue
        stats["landed"] += 1
        key = shelf_key(landing, frames[landing])
        seen = shelves.get(key)
        if seen is None or (bool(refreshes), name) > (seen[1], seen[0]):
            shelves[key] = name, bool(refreshes)
        outcomes.append((name, landing, refreshes, previous.point(END, frames[END])))
    projection, total = [], 0
    for key, (name, refreshed) in shelves.items():
        offset, ceiling = supports_possible(key)
        if offset < TARGET_OFFSET or ceiling < TARGET_X:
            continue
        frame, x, camera, state, timer = key
        lead, count = bound.search(frame, x, state, 2_000_000 - total)
        total += count
        projection.append(dict(trial=name, frame=frame, x=x / 16, camera=camera, raw=state[0],
                               force=state[1], timer=timer, refreshed=refreshed,
                               possible_x=lead / 16, potential_offset=offset))
    held_shelves = [key for key, (_, refreshed) in shelves.items()
                    if refreshed and supports_possible(key)[0] >= TARGET_OFFSET]
    if held_shelves:
        preferred = min(held_shelves, key=lambda key: (-supports_possible(key)[1], key[0],
                                                       -supports_possible(key)[0], shelves[key][0]))
    else:
        preferred = min(shelves, key=lambda key: (-supports_possible(key)[0], -supports_possible(key)[1],
                                                  key[0], shelves[key][0]))
    projected = max(projection, key=lambda row: row["possible_x"], default=None)
    winner = projected["trial"] if projected and projected["refreshed"] else shelves[preferred][0]
    name, frame, refreshed, end = next(item for item in outcomes if item[0] == winner)
    first_scroll = next((f for f, ram in samples[name].items() if f < END and bound.camera(ram) > 361), None)
    actual = {}
    for metric, eligible in (
        ("forward", outcomes),
        ("held", [item for item in outcomes if item[3]["separation"] >= TARGET_OFFSET]),
    ):
        best = max(eligible, key=lambda item: (item[3]["x"], item[3]["separation"], item[0]), default=None)
        if best is not None:
            actual[metric] = dict(trial=best[0], x=best[3]["x"], separation=best[3]["separation"])
    results = dict(trials=len(samples), trace_sha256=receipt["outputs_sha256"]["trace.csv"],
                   controls=len(baseline), camera_steps=camera_steps, renewed=stats["refresh"],
                   last_refresh_histogram=dict(sorted(refresh_frames.items())), live_shelf=stats["landed"],
                   distinct_shelves=len(shelves), capped_moves=total, projected=projection,
                   actual_6843=actual,
                   strongest=dict(trial=name, refreshes=refreshed, last_held=first_scroll - 1 if first_scroll else None,
                                  shelf=previous.point(frame, samples[name][frame]), end=end),
                   qualifiers=[name for name, _, _, point in outcomes
                               if point["x"] >= TARGET_X / 16 and point["separation"] >= TARGET_OFFSET])
    return name, samples[name], results, receipt


def witness(name, expected, receipt, play):
    movie = previous.movie_path(receipt, "reset", name)
    folder = OUT / "confirmed"
    if play:
        subprocess.run([sys.executable, "-B", str(previous.VERIFY), "--movie", str(movie), "--out", str(folder),
                        "--start", str(FIRST), "--end", str(END)], cwd=ROOT, check=True, stdout=sys.stderr,
                       env=dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy"))
        WITNESS.parent.mkdir(exist_ok=True)
        WITNESS.write_bytes(movie.read_bytes())
    report = load(folder / "validation.json")
    trace = folder / "trace.csv"
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == digest(movie) == digest(WITNESS)
    assert report["hashes"]["emulator"] == previous.TOOLCHAIN["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == previous.TOOLCHAIN["baseline"]["rom_file_sha256"]
    observed = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in bound.rows(trace)}
    assert all(observed[frame] == ram for frame, ram in expected.items())
    return dict(movie_sha256=digest(WITNESS), trace_sha256=digest(trace), matched_samples=len(expected))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "run", "analyze", "verify", "report"))
    args = parser.parse_args()
    if args.stage in ("check", "run"):
        pinned()
        previous.OUT = OUT
        previous.run("reset" if args.stage == "run" else "check", PARENT, config(), check=args.stage == "check")
    else:
        previous.OUT = OUT
        name, expected, results, receipt = collect()
        if args.stage != "analyze":
            results["pinned"] = witness(name, expected, receipt, args.stage == "verify")
        print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
