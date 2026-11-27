#!/usr/bin/env python3
"""Measure Mario's upper 1-2 wall support and cached running speed."""

from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E100"
MOVIE = ROOT / "experiments/E075-one-two-upper-lift/candidates/upper-runoff.fm2"
MOVIE_SHA256 = "192d67f357bf1c7dc3c4a5b63210027400e56e9409fe20a7a6675a6ec00cfc55"
BRANCH, END = 3540, 3580
PLAY = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x000e": 8, "0x00b5": 1, "0x006d": 10}
RUN = "R.....B."


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def edits_for(pads):
    for mask, group in groupby(pads, key=pads.__getitem__):
        frames = list(group)
        yield dict(frame=frames[0], length=len(frames), buttons=mask)


def plan():
    trials = []
    brakes = [(0, 0), *product(range(3562, 3567), (3, 4))]
    for jump, hold, (brake, length) in product(range(3542, 3551), range(23, 30), brakes):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RUN)
        for frame in range(brake, brake + length):
            pads[frame] = ".L....B."
        for frame in range(jump, jump + hold):
            pads[frame] = pads[frame][:-1] + "A"
        trials.append(dict(id=f"j{jump}h{hold}-b{brake}h{length}", edits=list(edits_for(pads))))
    support = {**PLAY, "0x0086": {"min": 116, "max": 138}, "0x001d": 0}
    upper = {**support, "0x00ce": 48}
    milestones = {"upper": upper, "running_upper": {**upper, "0x0700": {"min": 28, "max": 40}},
                  "inside": {**support, "0x00ce": 32}}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id=key, kind="diagnostic", start_frame=3568, end_frame=END, when=value)
                    for key, value in milestones.items()],
        trace_windows=[dict(start_frame=3568, end_frame=END)],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def run(name, movie, config):
    OUT.mkdir(parents=True, exist_ok=True)
    config_path = OUT / f"{name}.json"
    config_path.write_text(json.dumps(config, indent=2) + "\n")
    subprocess.run([
        sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
        "--config", str(config_path), "--out", str(OUT / f"{name}-001"), "--timeout", "240",
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    assert digest(MOVIE) == MOVIE_SHA256
    run("support", MOVIE, plan())
