#!/usr/bin/env python3
"""Combine Mario's two roof approach phases with controller-driven pipe turns."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys

from release import MASKS, PLAY, RIGHT_B, ROOT


OUT = ROOT / "local/experiments/E097"
BRANCH, END = 3659, 3740
SEEDS = {
    "roof": ("roof-approach.fm2", "2acebe171d2f52350b2ab857db8619c7d0778ff62a47c2035f8be1dde63ae546"),
    "straight": ("straight-release.fm2", "45589b0f2cd307c042a691081048770a522d4cdd65831097c7d4690da8d8acdb"),
}


def plan(right_hold):
    trials = []
    combinations = product(range(3661, 3665), (1, 2, 3), range(3699, 3709), (0, 1, 3, 5, 7))
    for launch, launch_hold, turn, turn_hold in combinations:
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), MASKS["n"])
        for frame in range(BRANCH + 1, launch):
            pads[frame] = RIGHT_B
        for frame in range(launch, launch + launch_hold):
            pads[frame] = "R......A"
        pads[launch + launch_hold] = MASKS["r"]
        pads[turn - right_hold - 2] = RIGHT_B
        for frame in range(turn - right_hold - 1, turn - 1):
            pads[frame] = MASKS["r"]
        pads[turn - 1] = MASKS["lr"]
        for frame in range(turn, END + 1):
            pads[frame] = ".L.....A" if frame < turn + turn_hold else MASKS["l"]
        edits = []
        for mask, group in groupby(pads, key=pads.__getitem__):
            frames = list(group)
            edits.append(dict(frame=frames[0], length=len(frames), buttons=mask))
        label = f"j{launch}h{launch_hold}-t{turn}r{right_hold}h{turn_hold}"
        trials.append(dict(id=label, edits=edits))

    warp = {**PLAY, "0x006d": 11, "0x06d6": 4, "0x071a": 11, "0x071c": 0}
    landing = {**warp, "0x001d": 0, "0x00ce": 128, "0x0057": {"min": 216, "max": 255}}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[
            dict(id="warp4", kind="diagnostic", start_frame=3694, end_frame=END, when=warp),
            dict(id="left_landing", kind="diagnostic", start_frame=3708, end_frame=END, when=landing),
            dict(id="running_return", kind="diagnostic", start_frame=3708, end_frame=END,
                 when={**landing, "0x0057": {"min": 216, "max": 232}}),
        ],
        trace_windows=[dict(start_frame=start, end_frame=end)
                       for start, end in ((3697, 3707), (3713, 3713), (3724, END))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", choices=SEEDS, required=True)
    parser.add_argument("--right-hold", type=int, choices=(0, 2), required=True)
    args = parser.parse_args()
    filename, digest = SEEDS[args.seed]
    movie = Path(__file__).with_name("candidates") / filename
    assert sha256(movie.read_bytes()).hexdigest() == digest
    OUT.mkdir(parents=True, exist_ok=True)
    label = f"turn-{args.seed}-r{args.right_hold}"
    config = OUT / f"{label}.json"
    config.write_text(json.dumps(plan(args.right_hold), indent=2) + "\n")
    subprocess.run([
        sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
        "--config", str(config), "--out", str(OUT / f"{label}-001"), "--timeout", "240",
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
