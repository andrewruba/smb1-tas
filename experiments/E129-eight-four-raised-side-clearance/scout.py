#!/usr/bin/env python3
"""Vary the four controller updates across the raised pipe's rising side probe."""

import argparse
from hashlib import file_digest
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E129"
SEEDS = {
    "e017": ("experiments/E017-acceleration-physics/wall/candidates/pipe-one-sixteenth-short.fm2",
             "0d24eade017b1957a273c94f8c0c7e20fd8ccb439f06d2421016364c114d325a"),
    "e088": ("local/experiments/E088/wall-e044-001/candidates/j16134p64h25-b16157-near.fm2",
             "0326aac52084e5eaf67aa02d6844f2d1b6f922d76beed482999cc2bbca1e7d88"),
}
BRANCH, END = 16163, 16185
FIRST_A, PULSE = 16164, 16183
HOLDS = range(1, 7)
DIRECTIONS = {"n": "..", "l": ".L", "r": "R.", "x": "RL"}
DOWN = "..D....."
DOWN_PULSES = {"down": DOWN, "run-down": "R.D...B."}
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3,
        "0x006d": 9, "0x00b5": 1, "0x0750": 101, "0x0751": 12}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def seed_file(seed):
    rel, sha = SEEDS[seed]
    path = ROOT / rel
    assert digest(path) == sha
    return path


def config(seed, hold):
    movie = seed_file(seed)
    parent = [row.split("|")[2] for row in movie.read_text().splitlines() if row.startswith("|")]
    trials = []
    for directions, (name, buttons) in product(product(DIRECTIONS, repeat=4), DOWN_PULSES.items()):
        pads = dict(enumerate(parent[BRANCH:END], start=BRANCH + 1))
        for frame, direction in zip(range(16167, 16171), directions):
            pads[frame] = DIRECTIONS[direction] + pads[frame][2:]
        for frame in range(FIRST_A, 16171):
            pads[frame] = pads[frame][:-1] + ("A" if frame < FIRST_A + hold else ".")
        pads.update({PULSE: buttons, PULSE + 1: DOWN, PULSE + 2: DOWN})
        edits = [dict(frame=frame, length=1, buttons=mask) for frame, mask in pads.items()
                 if mask != parent[frame - 1]]
        if edits:
            trials.append(dict(id="".join(directions) + "-" + name, edits=edits))
    playable = {**ROOM, "0x000e": 8}
    events = (("clear-side", 16168, 16171, {**playable, "0x00ce": {"min": 50, "max": 71}, "0x0490": 255}),
              ("pipe-top", 16172, PULSE, {**playable, "0x00ce": 64, "0x001d": 0}),
              ("pipe-latch", PULSE, END, {**ROOM, "0x000e": 3}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                references={}, continuations=[],
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in events],
                trace_windows=[dict(start_frame=lo, end_frame=hi)
                               for lo, hi in ((BRANCH, BRANCH), (16167, 16178), (16182, END))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    parser.add_argument("hold", type=int, choices=HOLDS)
    args = parser.parse_args()
    label = f"{args.seed}-hold{args.hold}"
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{label}.json"
    with path.open("x") as stream:
        json.dump(config(args.seed, args.hold), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(seed_file(args.seed)),
                    "--config", str(path), "--out", str(OUT / f"{label}-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
