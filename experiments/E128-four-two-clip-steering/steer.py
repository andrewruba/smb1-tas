#!/usr/bin/env python3
"""Screen stock NES controller steering before the deep 4-2 clip."""

import argparse
from hashlib import file_digest
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E128"
MOVIE = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates/wider-approach.fm2"
MOVIE_SHA = "04c0675cf256eea27f2bae0f416cf8427ef5d6005ffbdfe5186c6653a8d103bd"
BRANCH, END, BATCH = 6782, 6814, 512
DIRECTIONS = {"n": "..", "l": ".L", "r": "R.", "x": "RL"}
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2, "0x000e": 8,
        "0x00b5": 1}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def config(group):
    baseline = [row.split("|")[2] for row in MOVIE.read_text().splitlines() if row.startswith("|")]
    ranks = list(product(DIRECTIONS, repeat=6))[group * BATCH:(group + 1) * BATCH]
    trials = [dict(id="steer-" + "".join(rank), edits=[dict(frame=f, length=1,
                   buttons=DIRECTIONS[key] + baseline[f - 1][2:])
                   for f, key in enumerate(rank, BRANCH + 1)]) for rank in ranks]
    assert len(trials) == BATCH
    events = (("side-stop", 6786, 6791, {**ROOM, "0x0057": 0, "0x0785": 16}),
              ("clip-floor", 6794, 6798, {**ROOM, "0x001d": 0, "0x00ce": 128}),
              ("upper-floor", 6812, END, {**ROOM, "0x001d": 0, "0x00ce": 112,
                                          "0x0057": {"min": 20, "max": 40}}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in events], references={}, continuations=[],
                trace_windows=[dict(start_frame=lo, end_frame=hi)
                               for lo, hi in ((6788, 6791), (6795, 6798), (6812, END))],
                limits=dict(max_episodes=BATCH + 1, max_emulated_frames=BRANCH + (BATCH + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", type=int, choices=range(8))
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"steer-{args.group}.json"
    with path.open("x") as stream:
        json.dump(config(args.group), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE), "--config", str(path),
                    "--out", str(OUT / f"steer-{args.group}-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
