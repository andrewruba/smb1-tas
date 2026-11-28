#!/usr/bin/env python3
"""Vary actor timing before the decorative pipe in stock NES 8-4."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "experiments/E152-eight-four-direct-high-pipe"
sys.path.insert(0, str(PARENT))
from transfer import B, LB, RB, digest, edits, event  # noqa: E402


OUT = ROOT / "local/experiments/E153"
MOVIE = PARENT / "candidates/plant-bounce.fm2"
MOVIE_SHA256 = "387175d698902c8baeb6da8aa6f8f43a254b56344445573c49de1a8827928afc"
BRANCH, END = 15984, 16044
WINDOWS = {
    "first": (range(16000, 16007), (1, 2), range(16008, 16014)),
    "second": (range(16019, 16028), (1, 2, 3), range(16031, 16037)),
}


def config(target):
    trials = []
    starts, lengths, restarts = WINDOWS[target]
    for first, length, restart, hold in product(starts, lengths, restarts, (20, 21, 22)):
        if first + length > restart:
            continue
        pads = []
        for frame in range(BRANCH + 1, END + 1):
            if first <= frame < first + length:
                buttons = LB
            elif first + length <= frame < restart:
                buttons = B
            else:
                buttons = RB
            if frame <= BRANCH + hold:
                buttons = buttons[:-1] + "A"
            pads.append(buttons)
        trials.append(dict(id=f"l{first}-n{length}-r{restart}-a{hold}", edits=edits(pads, BRANCH)))
    first_load = event("first-load", 16006, 16018, {"0x000f": 1, "0x0016": 14})
    first_load["previous"] = {"0x000f": 0}
    plant_out = event("plant-erasure", 16027, 16038, {"0x0010": 0})
    plant_out["previous"] = {"0x0010": 1, "0x0017": 13}
    second_load = event("second-load", 16028, 16043, {"0x0010": 1, "0x0017": 14})
    second_load["previous"] = {"0x0010": 0}
    support = event("west-support", 16034, 16043,
                    {"0x006d": 8, "0x0086": {"min": 52, "max": 68}, "0x001d": 0,
                     "0x00ce": 144, "0x0057": {"min": 25, "max": 40}})
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[first_load, plant_out, second_load, support], references={}, continuations=[],
                trace_windows=[dict(start_frame=first, end_frame=last) for first, last in
                               ((16006, 16012), (16029, 16040))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=WINDOWS)
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{args.target}.json"
    with path.open("x") as stream:
        json.dump(config(args.target), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / f"{args.target}-001"), "--timeout", "200"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
