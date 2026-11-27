#!/usr/bin/env python3
"""Replay composed 1-1 surface and flag approaches in the stock NES game."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E116"
MOVIE = ROOT / "experiments/E047-flag-moving-direction/candidates/phase-six-grab-right.fm2"
MOVIE_HASH = "ca4132c42fbb83e5ea327ee9d523e0ba6cb10bdc4deb2648b0ec44c9e88e3a54"
BRANCH, END = 1048, 1295
NEUTRAL, RIGHT, LEFT, BOTH = "........", "R.......", ".L......", "RL......"
SURFACE = {
    "stock": {},
    "quarter": {1066: RIGHT, 1070: NEUTRAL},
    "combined": {1066: RIGHT, 1070: NEUTRAL, 1078: RIGHT},
    "combined-force": {1066: RIGHT, 1070: NEUTRAL, 1078: RIGHT, 1082: RIGHT, 1083: RIGHT},
}
APPROACH = {
    "keep": {},
    "right1280": {1280: RIGHT},
    "right1281": {1281: RIGHT},
    "right-both": {1280: RIGHT, 1281: RIGHT},
    "left1281": {1281: LEFT},
}
AREA = {
    "0x075f": 0, "0x075c": 0, "0x0770": 1, "0x0772": 3, "0x074e": 1,
    "0x0750": 194, "0x0751": 0, "0x00b5": 1,
}


def trial(name, original, launch, hold, phase, landing, jump):
    pads = {**SURFACE[name], 1214: original[1214][:-1] + "."}
    for frame in range(1229, 1236):
        pads[frame] = original[frame][:-1] + ("A" if launch <= frame < launch + hold else ".")
    pads.update(APPROACH[phase])
    pads.update({1283: BOTH, 1284: landing, 1285: jump[:-1] + "A",
                 1286: NEUTRAL, 1287: RIGHT})
    changes = [frame for frame in sorted(pads) if pads[frame] != original[frame]]
    edits = []
    for _, group in groupby(enumerate(changes), key=lambda e: (e[1] - e[0], pads[e[1]])):
        frames = [frame for _, frame in group]
        edits.append(dict(frame=frames[0], length=len(frames), buttons=pads[frames[0]]))
    contact = {LEFT: "left", RIGHT: "right", NEUTRAL: "coast"}[landing]
    takeoff = "left" if jump == LEFT else "neutral"
    return dict(id=f"j{launch}-h{hold}-{phase}-{contact}-{takeoff}", edits=edits)


def config(name):
    with MOVIE.open() as stream:
        original = {frame: line.split("|")[2] for frame, line in
                    enumerate((line for line in stream if line.startswith("|")), start=1)}
    trials = [trial(name, original, *choices) for choices in product(
        range(1229, 1233), range(1, 4), APPROACH, (NEUTRAL, LEFT, RIGHT), (NEUTRAL, LEFT)
    )]
    assert len(trials) == len({json.dumps(entry["edits"]) for entry in trials}) == 360
    floor = {**AREA, "0x000e": 8, "0x001d": 0, "0x00ce": 176, "0x006d": 12,
             "0x0086": {"min": 75, "max": 94}}
    grab = {**AREA, "0x001d": 3, "0x000e": {"min": 4, "max": 5}}
    immediate = {**grab, "0x000e": 5, "0x00ce": {"min": 165, "max": 167},
                 "0x0045": 1}
    profiles = (("floor", 1279, 1284, floor), ("flag", 1279, END, grab),
                ("immediate_tail", 1279, END, immediate))
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id=label, kind="diagnostic", start_frame=start,
                         end_frame=end, when=when) for label, start, end, when in profiles],
        references={}, continuations=[],
        trace_windows=[dict(start_frame=1279, end_frame=END)],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("surface", choices=SURFACE)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_HASH
    job = config(args.surface)
    print(args.surface, len(job["trials"]), job["limits"], flush=True)
    if args.check:
        return
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = OUT / f"{args.surface}.json"
    with cfg.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(cfg), "--out", str(OUT / f"{args.surface}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
