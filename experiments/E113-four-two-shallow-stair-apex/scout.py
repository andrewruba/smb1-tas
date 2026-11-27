#!/usr/bin/env python3
"""Replay shallow staircase hops with recorded NES controller inputs."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E113"
MOVIE = ROOT / "experiments/E101-four-two-lower-stair-hop/candidates/lower-step.fm2"
MOVIE_HASH = "f41f8917417f3651737a3d95828093b3cce4f7a996c7897861b730f5927ca4e2"
BRANCH, END = 7539, 7563
NEUTRAL, RIGHT, LEFT, RUN_BOTH = "........", "R.......", ".L......", "RL....B."
ROOM = {
    "0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
    "0x074e": 1, "0x0750": 47, "0x0751": 0, "0x00b5": 1,
}


def trial(jump, hold, left, correction, tap):
    pads = dict.fromkeys(range(BRANCH + 1, END + 1), NEUTRAL)
    pads.update({7540: RUN_BOTH, 7541: jump, 7542: RIGHT})
    pads.update(dict.fromkeys(range(7543, 7543 + left), LEFT))
    pads.update(dict.fromkeys(range(7543 + left, correction), RIGHT))
    pads.update(dict.fromkeys(range(correction, correction + tap), LEFT))
    for frame in range(7541, 7541 + hold):
        pads[frame] = pads[frame][:-1] + "A"
    edits = []
    for buttons, group in groupby(pads, key=pads.__getitem__):
        frames = list(group)
        edits.append(dict(frame=frames[0], length=len(frames), buttons=buttons))
    direction = "left" if jump == LEFT else "neutral"
    return dict(id=f"a{hold}-{direction}-l{left}-turn{correction}-h{tap}", edits=edits)


def config():
    trials = [trial(*choices) for choices in product(
        (LEFT, NEUTRAL), range(1, 3), range(5), range(7554, 7558), range(1, 3)
    )]
    assert len(trials) == len({json.dumps(test["edits"]) for test in trials}) == 160
    profiles = {
        "shallow_apex": {**ROOM, "0x00ce": {"min": 37, "max": 39}},
        "inward_contact": {**ROOM, "0x00ce": {"min": 37, "max": 47}, "0x0045": 2,
                           "0x0057": 0, "0x0490": 253, "0x0785": 16},
        "step_support": {**ROOM, "0x006d": 2, "0x0086": {"min": 240, "max": 255},
                         "0x00ce": 48, "0x001d": 0},
        "inside": {**ROOM, "0x006d": 3, "0x0086": {"min": 16, "max": 70},
                   "0x00ce": {"min": 64, "max": 176}},
    }
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id=name, kind="diagnostic", start_frame=BRANCH + 1,
                         end_frame=END, when=when) for name, when in profiles.items()],
        references={}, continuations=[],
        trace_windows=[dict(start_frame=BRANCH + 1, end_frame=END)],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_HASH
    job = config()
    print(len(job["trials"]), job["limits"], flush=True)
    if args.check:
        return
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = OUT / "scout.json"
    with cfg.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(cfg), "--out", str(OUT / "scout-001"),
                    "--timeout", "120"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
