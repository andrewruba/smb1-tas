#!/usr/bin/env python3
"""Measure Mario's first running-cache wall support in the 8-4 pipe room."""

from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E102"
MOVIE = ROOT / "experiments/E017-acceleration-physics/wall/candidates/pipe-one-sixteenth-short.fm2"
MOVIE_SHA256 = "0d24eade017b1957a273c94f8c0c7e20fd8ccb439f06d2421016364c114d325a"
BRANCH, END = 16134, 16165
NEUTRAL, RIGHT, LEFT = "........", "R.......", ".L......"
PLAY = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3}
ACTIVE = {**PLAY, "0x000e": 8, "0x00b5": 1, "0x006d": 9, "0x0750": 101, "0x0751": 12}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encode(pads):
    for mask, group in groupby(pads, key=pads.__getitem__):
        frames = list(group)
        yield dict(frame=frames[0], length=len(frames), buttons=mask)


def plan():
    trials = []
    for hold, coast, brake, length in product(range(23, 30), range(16144, 16148),
                                              range(16154, 16161), range(1, 5)):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), NEUTRAL)
        for frame in range(BRANCH + 1, coast):
            pads[frame] = RIGHT
        for frame in range(brake, brake + length):
            pads[frame] = LEFT
        for frame in range(BRANCH + 1, BRANCH + 1 + hold):
            pads[frame] = pads[frame][:-1] + "A"
        trials.append(dict(id=f"h{hold}-c{coast}-b{brake}l{length}", edits=list(encode(pads))))
    support = {**ACTIVE, "0x00ce": 96, "0x001d": 0, "0x0086": {"min": 115, "max": 119}}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id="support", kind="diagnostic", start_frame=16160, end_frame=END, when=support),
                    dict(id="late_running_support", kind="diagnostic", start_frame=16164, end_frame=16164,
                         when={**support, "0x0700": {"min": 28, "max": 40}})],
        trace_windows=[dict(start_frame=16160, end_frame=END)],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def run(name, movie, config):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.json"
    path.write_text(json.dumps(config, indent=2) + "\n")
    subprocess.run([
        sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
        "--config", str(path), "--out", str(OUT / f"{name}-001"), "--timeout", "240",
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    assert digest(MOVIE) == MOVIE_SHA256
    run("support-checked", MOVIE, plan())
