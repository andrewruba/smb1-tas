#!/usr/bin/env python3
"""Measure correct pipe entries and the first playable 4-1 frame."""
import argparse
from hashlib import sha256
from itertools import product
import json
import subprocess
import sys

from rebound import BOTH, OUT, RIGHT, ROOT, encode
from turn import LEFT_RUN


BRANCH, END = 3737, 4010
MOVIE = OUT / "turn-late-001" / "candidates" / "jump3709-both-h5-d0.fm2"
MOVIE_SHA256 = "49b904dc33d7d57897e9eb4f3f34d38baa397b6d796b7a5b1659325e82c741c2"
DOWN = "..D....."
PIPE = {"0x075f": 3, "0x075c": 0, "0x0770": 1, "0x0772": 3,
        "0x000e": 3, "0x06d6": 4}
READY = {"0x075f": 3, "0x075c": 0, "0x0770": 1, "0x0772": 3,
         "0x000e": 8, "0x074e": 1, "0x0750": 194, "0x0751": 6, "0x006d": 0}


def plan():
    trials = []
    for jump, hold, (prep, mask), down in product(
            range(3738, 3746), (1, 2, 4, 6, 8),
            (("l", LEFT_RUN), ("r", RIGHT), ("lr", BOTH)), range(3758, 3779, 4)):
        if jump == BRANCH + 1 and mask != LEFT_RUN:
            continue
        pads = {frame: LEFT_RUN if frame < down else DOWN for frame in range(BRANCH + 1, 3788)}
        if jump > BRANCH + 1:
            pads[jump - 1] = mask
        for frame in range(jump, jump + hold):
            pads[frame] = LEFT_RUN[:-1] + "A"
        trials.append(dict(id=f"j{jump}h{hold}-{prep}-d{down}", edits=list(encode(pads))))
    assert len(trials) == 660
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[
            dict(id="pipe4", kind="diagnostic", start_frame=BRANCH + 1, end_frame=3787, when=PIPE),
            dict(id="ready4", kind="section", start_frame=3950, end_frame=END, when=READY),
        ],
        trace_windows=[dict(start_frame=3758, end_frame=3758)],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_SHA256
    config = OUT / "generated" / "entry.json"
    expected = json.dumps(plan(), indent=2) + "\n"
    if args.run:
        assert config.read_text() == expected
        subprocess.run([
            sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
            "--config", str(config), "--out", str(OUT / "entry-001"), "--timeout", "240",
        ], cwd=ROOT, check=True)
    else:
        with config.open("x") as stream:
            stream.write(expected)


if __name__ == "__main__":
    main()
