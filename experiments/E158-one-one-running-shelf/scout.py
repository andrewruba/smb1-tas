#!/usr/bin/env python3
"""Screen running jumps onto the stock NES 1-1 coin shelf."""

import argparse
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "E103-one-one-bonus-shelf"))
import scout as harness  # noqa: E402

harness.OUT = harness.ROOT / "local/experiments/E158"

END = 724


GROUND = 690
PREPARATIONS = ("run", "both-first", "both-last", "both-alternating", "left-last")


def preparation(frame, jump, name):
    if name == "left-last" and frame == jump - 1:
        return harness.LEFT
    if (name == "both-first" and frame == GROUND
            or name == "both-last" and frame == jump - 1
            or name == "both-alternating" and (frame - GROUND) % 2 == 0):
        return "RL....B."
    return harness.RUN


def build():
    trials = []
    for left, prep, jump, hold in product(range(7), PREPARATIONS, range(692, 696), (6, 7, 8, 9, 10, 12)):
        pads = {}
        for frame in range(harness.BRANCH + 1, END + 1):
            if frame < GROUND:
                pad = harness.LEFT if frame < harness.BRANCH + 1 + left else harness.RIGHT
            elif frame < jump:
                pad = preparation(frame, jump, prep)
            elif frame < jump + hold:
                pad = "R.....BA"
            else:
                pad = harness.RUN
            pads[frame] = pad
        trials.append(dict(id=f"l{left}-{prep}-a{jump}h{hold}", edits=list(harness.edits(pads))))
    unique = {tuple((edit["frame"], edit["length"], edit["buttons"]) for edit in trial["edits"]): trial
              for trial in reversed(trials)}
    trials = list(reversed(unique.values()))
    assert len(trials) == 798
    shelf = {**harness.PLAY, "0x001d": 0, "0x00ce": 128, "0x0086": {"min": 52, "max": 172}}
    return harness.config(harness.BRANCH, END, trials, [
        harness.milestone("first-shelf", GROUND, END, shelf),
        harness.milestone("running-shelf", GROUND, END, {**shelf, "0x0057": {"min": 25, "max": 40}}),
    ], ((689, 695), (699, END)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    job = build()
    if parser.parse_args().check:
        harness.check(job)
    else:
        harness.run("scout", job)
