#!/usr/bin/env python3
"""Screen running jumps onto the stock NES 1-1 coin shelf."""

import argparse
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "E103-one-one-bonus-shelf"))
from scout import BRANCH, LEFT, PLAY, RIGHT, RUN, config, edits, milestone, check  # noqa: E402
import scout as harness  # noqa: E402

harness.OUT = harness.ROOT / "local/experiments/E158"

END = 724


def build():
    schedules = {}
    for left, boost, jump, hold in product(range(3, 15), (659, 669, 677, 683, 687, 690),
                                           (690, 691), (1, 2, 3, 4, 6, 9)):
        pads = {}
        for frame in range(BRANCH + 1, END + 1):
            if frame < BRANCH + 1 + left:
                pad = LEFT
            else:
                pad = RUN if frame >= boost else RIGHT
            if jump <= frame < jump + hold:
                pad = pad[:-1] + "A"
            pads[frame] = pad
        schedules.setdefault(tuple(pads.values()), (f"l{left}-b{boost}-a{jump}h{hold}", list(edits(pads))))
    trials = [dict(id=name, edits=changes) for name, changes in schedules.values()]
    assert len(trials) == 840
    return config(BRANCH, END, trials, [
        milestone("first-shelf", 690, END, {**PLAY, "0x001d": 0, "0x00ce": 128,
                  "0x0086": {"min": 52, "max": 172}}),
        milestone("running-shelf", 690, END, {**PLAY, "0x001d": 0, "0x00ce": 128,
                  "0x0086": {"min": 52, "max": 172}, "0x0057": {"min": 25, "max": 40}}),
    ], ((689, 693), (701, 717)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    job = build()
    if parser.parse_args().check:
        check(job)
    else:
        harness.run("scout", job)
