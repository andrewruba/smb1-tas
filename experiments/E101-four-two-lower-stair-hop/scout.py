#!/usr/bin/env python3
"""Measure Mario's earlier running support on the lower 4-2 staircase."""

from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E101"
MOVIE = ROOT / "experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2"
MOVIE_SHA256 = "d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d"
BRANCH, END = 7525, 7549
RUN = "R.....B."
ACTIVE = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 1,
          "0x0750": 47, "0x0751": 0, "0x000e": 8, "0x00b5": 1}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def edits_for(pads):
    for mask, group in groupby(pads, key=pads.__getitem__):
        frames = list(group)
        yield dict(frame=frames[0], length=len(frames), buttons=mask)


def plan():
    trials = []
    jumps = {"rb": "R.....BA", "r": "R......A", "n": ".......A"}
    for launch, hold, (mode, mask) in product(range(7526, 7530), range(1, 13), jumps.items()):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RUN)
        for frame in range(launch, launch + hold):
            pads[frame] = mask
        trials.append(dict(id=f"j{launch}h{hold}-{mode}", edits=list(edits_for(pads))))
    step = {**ACTIVE, "0x001d": 0, "0x00ce": 64, "0x006d": 2,
            "0x0086": {"min": 220, "max": 235}}
    conditions = {"lower_step": step, "running_lower_step": {**step, "0x0057": 40}}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id=name, kind="diagnostic", start_frame=7534, end_frame=END, when=when)
                    for name, when in conditions.items()],
        trace_windows=[dict(start_frame=7536, end_frame=END)],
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
    run("scout", MOVIE, plan())
