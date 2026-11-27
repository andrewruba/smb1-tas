#!/usr/bin/env python3
"""Test the roof departure onto the right pipe from the retained E087 clip."""
import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

from rebound import LEFT, NEUTRAL, OUT, PLAY, RIGHT, ROOT, RUN, encode


BRANCH, END = 3653, 3703
MOVIE = Path(__file__).with_name("candidates") / "retimed-roof-approach.fm2"
MOVIE_SHA256 = "20fee6053c744710389e796b2cec5f6dafb2f091e010551e320ee1fde6a90220"


def plan():
    trials = []
    for jump, hold in product(range(3661, 3666), (1, 2, 3)):
        default = dict.fromkeys(range(BRANCH + 1, END + 1), NEUTRAL)
        for frame in range(BRANCH + 1, jump):
            default[frame] = RUN
        for frame in range(jump, jump + hold):
            default[frame] = "R......A"
        default[jump + hold] = RIGHT
        base_id = f"j{jump}h{hold}"
        trials.append(dict(id=base_id, edits=list(encode(default))))
        for start, length, (label, mask) in product(
                range(3658, 3663), (1, 2, 3), (("l", LEFT), ("n", NEUTRAL))):
            if start + length > jump:
                continue
            pads = default.copy()
            for frame in range(start, start + length):
                pads[frame] = mask
            trials.append(dict(id=f"{base_id}-{label}{start}l{length}", edits=list(encode(pads))))
    right_pipe = {**PLAY, "0x006d": 11, "0x0086": {"min": 100, "max": 143},
                  "0x00ce": 128, "0x001d": 0}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id="right_pipe", kind="diagnostic", start_frame=3693,
                         end_frame=END, when=right_pipe)],
        trace_windows=[dict(start_frame=first, end_frame=last)
                       for first, last in ((3659, 3667), (3693, END))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_SHA256
    config = OUT / "generated" / "roof.json"
    expected = json.dumps(plan(), indent=2) + "\n"
    if args.run:
        assert config.read_text() == expected
        subprocess.run([
            sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
            "--config", str(config), "--out", str(OUT / "roof-001"), "--timeout", "240",
        ], cwd=ROOT, check=True)
    else:
        with config.open("x") as stream:
            stream.write(expected)


if __name__ == "__main__":
    main()
