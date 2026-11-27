#!/usr/bin/env python3
"""Try grounded and airborne turnarounds from the measured right-pipe contacts."""
import argparse
from hashlib import sha256
from itertools import product
import json
import subprocess
import sys

from rebound import BOTH, LEFT, NEUTRAL, OUT, PLAY, ROOT, RUN, encode


END = 3740
LEFT_RUN = ".L....B."
SEEDS = {
    "early": (3698, "j3662h1", "2c45304c2d0df2866a51186c7c77f0fe1421855f69e842c79416f18153de971d"),
    "middle": (3700, "j3662h2", "773180495065305a6e79ab6e2e4e9d9bc69a83a88d39fc91569ab5303608b8d5"),
    "late": (3702, "j3664h2-l3660l3", "7725c00c89b027af1f7d24e1af73e926a8d0d7848d5a33a26ceaf837e0ffdda8"),
    "early-face-left": (3698, "j3662h1-l3661l1", "d5c13e4a932e9a5cc50529b73faec0c52b90e8a5a88f458576e4f756d5f979d6"),
    "middle-face-left": (3700, "j3662h2-l3661l1", "4fd27f79032038e784e79c45b25acf2fe7ec24aa592bc449b9e98ebb1fdce238"),
}
PREP = {"run": RUN, "left": LEFT, "both": BOTH, "neutral": NEUTRAL}


def trials_at(branch):
    trials = []
    for action in range(branch + 1, branch + 12):
        for prep, mask in PREP.items():
            if prep != "run" and action == branch + 1:
                continue
            pads = {frame: RUN if frame < action else LEFT_RUN
                    for frame in range(branch + 1, END + 1)}
            if action > branch + 1:
                pads[action - 1] = mask
            trials.append(dict(id=f"ground{action}-{prep}", edits=list(encode(pads))))
        for prep, hold, delay in product(("run", "left", "both"), (1, 3, 5), (0, 2, 4, 6)):
            if prep != "run" and action == branch + 1:
                continue
            pads = dict.fromkeys(range(branch + 1, END + 1), RUN)
            if action > branch + 1:
                pads[action - 1] = PREP[prep]
            for frame in range(action, END + 1):
                mask = LEFT_RUN if frame >= action + delay else NEUTRAL
                pads[frame] = mask[:-1] + "A" if frame < action + hold else mask
            trials.append(dict(id=f"jump{action}-{prep}-h{hold}-d{delay}", edits=list(encode(pads))))
    assert len(trials) == 413
    return trials


def plan(branch):
    trials = trials_at(branch)
    warp = {**PLAY, "0x006d": 11, "0x06d6": 4, "0x071a": 11, "0x071c": 0}
    return_pose = {**warp, "0x0086": {"min": 72, "max": 135}, "0x001d": 0,
                   "0x00ce": 128, "0x0057": {"min": 216, "max": 232}}
    return dict(
        schema_version=2, branch_frame=branch, end_frame=END, trials=trials,
        milestones=[
            dict(id="warp4", kind="diagnostic", start_frame=branch + 1,
                 end_frame=END, when=warp),
            dict(id="grounded_left", kind="diagnostic", start_frame=branch + 1,
                 end_frame=END, when=return_pose),
        ],
        trace_windows=[dict(start_frame=first, end_frame=last)
                       for first, last in ((branch + 1, branch + 3), (3715, 3723), (3726, END))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=branch + (len(trials) + 2) * (END - branch)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", choices=SEEDS)
    args = parser.parse_args()
    for seed, (branch, movie_id, digest) in SEEDS.items():
        movie = OUT / "roof-001" / "candidates" / f"{movie_id}.fm2"
        assert sha256(movie.read_bytes()).hexdigest() == digest
        config = OUT / "generated" / f"turn-{seed}.json"
        expected = json.dumps(plan(branch), indent=2) + "\n"
        if args.run == seed:
            assert config.read_text() == expected
            subprocess.run([
                sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                "--config", str(config), "--out", str(OUT / f"turn-{seed}-001"), "--timeout", "240",
            ], cwd=ROOT, check=True)
        elif args.run is None:
            if config.exists():
                assert config.read_text() == expected
            else:
                with config.open("x") as stream:
                    stream.write(expected)


if __name__ == "__main__":
    main()
