#!/usr/bin/env python3
"""Test grounded starts in the stock NES World 4-2 warp room."""

import argparse
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E123"
MOVIE = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
MOVIE_SHA = "2410d4d8c12f2730db20185fd8515c009a3a54cf50688eaa1eb595ee221c5668"
BRANCH, END = 7236, 7302
LRB, RB, RBA = "RL....B.", "R.....B.", "R.....BA"
BRAKES = {"left": ".L......", "left-b": ".L....B."}
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 1, "0x000e": 8,
        "0x0750": 47, "0x0751": 0}


def warmup(style, length):
    start = {"both": length, "paired": 0, "late": length - 6}[style]
    return [RB if i >= start and i % 2 else LRB for i in range(length)]


def spans(pads, *, start=BRANCH + 1):
    edits = []
    for buttons, group in groupby(enumerate(pads, start=start), key=lambda row: row[1]):
        frames = [frame for frame, _ in group]
        edits.append(dict(frame=frames[0], length=len(frames), buttons=buttons))
    return edits


def config():
    distinct = {}
    for style, length, running, brake, hold in product(("both", "paired", "late"), range(12, 23), (1, 2),
                                                      BRAKES, (6, 9, 14)):
        pads = warmup(style, length) + [RB] * running + [BRAKES[brake]] + [RBA] * hold
        pads.extend([RB] * (END - BRANCH - len(pads)))
        key = f"{style}-{length:02d}-r{running}-{brake}-a{hold:02d}"
        distinct.setdefault(tuple(pads), key)
    trials = [dict(id=key, edits=spans(pads)) for pads, key in distinct.items()]
    assert len(trials) == 366
    gates = (("full-speed", 7251, 7290, {**ROOM, "0x0057": 40}),
             ("settled-floor", 7300, 7300, {**ROOM, "0x001d": 0, "0x00ce": 176, "0x0057": 40}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in gates], references={}, continuations=[],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in ((7236, 7239), (7253, 7270), (7295, END))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    with MOVIE.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == MOVIE_SHA
    job = config()
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "scout.json"
            path.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "scout.json"
    with path.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / "scout-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
