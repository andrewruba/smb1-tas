#!/usr/bin/env python3
"""Try running, jumping and braking from four observed 1-1 coin-shelf landings."""
import argparse
import csv
from hashlib import sha256
from itertools import product

from scout import BRANCH, LEFT, NEUTRAL, OUT, PLAY, ROOM, RUN, check, config, edits, milestone, plan, run


END = 780
SCOUT = OUT / "scout-001" / "milestones.csv"
SCOUT_SHA256 = "d23f5d930b33f423d0a4e7db39e599fe0a767b51e46a0b95436ce7190b06f3fa"
SEEDS = {
    "early": ("l4-c0-a690h9-run", 706, 57, 192, 24, 32, 1),
    "force": ("l3-c664-a690h10-run", 707, 61, 96, 24, 80, 1),
    "facing-left": ("l5-c0-a691h10-left", 707, 57, 16, 24, 112, 2),
    "facing-both": ("l5-c0-a691h10-both", 707, 57, 176, 24, 160, 3),
}
MIDDLE = [(0, 0, False), *product((3, 4), (1, 2), (False, True))]
FINAL = [(0, 0), *product(range(732, 736), (1, 2))]
BRAKES = {
    "none": (),
    "original": (*range(752, 763), 764),
    "short": range(756, 764),
}


def produce():
    assert sha256(SCOUT.read_bytes()).hexdigest() == SCOUT_SHA256
    with SCOUT.open(newline="") as stream:
        observed = {row["episode_id"]: row for row in csv.DictReader(stream)}
    trials = {row["id"]: row for row in plan()["trials"]}
    for label, (seed, branch, *expected) in SEEDS.items():
        row = observed[seed]
        assert row["milestone_id"] == "first_shelf"
        assert [int(row[k]) for k in ("frame", "x", "x_sub", "speed", "force", "facing")] == [branch, *expected]
        prefix = {
            frame: edit["buttons"]
            for edit in trials[seed]["edits"]
            for frame in range(edit["frame"], edit["frame"] + edit["length"])
            if frame <= branch
        }
        for (offset, middle_hold, turn), (final, final_hold), (brake, brake_frames) in product(
            MIDDLE, FINAL, BRAKES.items(),
        ):
            pads = {**prefix, **dict.fromkeys(range(branch + 1, 751), RUN),
                    **dict.fromkeys(range(751, END + 1), NEUTRAL)}
            if offset:
                jump = branch + offset
                if turn:
                    pads[jump - 1] = LEFT
                for frame in range(jump, jump + middle_hold):
                    pads[frame] = "R.....BA"
            for frame in range(final, final + final_hold):
                pads[frame] = "R.....BA"
            for frame in brake_frames:
                pads[frame] = LEFT
            name = f"{label}-m{offset}h{middle_hold}l{int(turn)}-f{final}h{final_hold}-{brake}"
            yield dict(id=name, edits=list(edits(pads)))


def build():
    trial_rows = list(produce())
    assert len(trial_rows) == 972
    return config(BRANCH, END, trial_rows, [
        milestone("first_shelf", 690, 723, {**PLAY, "0x001d": 0, "0x00ce": 128,
                                              "0x0086": {"min": 52, "max": 172}}),
        milestone("clear_753", 753, 753, {**PLAY, "0x001d": {"min": 1, "max": 2},
                                            "0x00ce": {"min": 128, "max": 132},
                                            "0x0086": {"min": 173, "max": 210}}),
        milestone("floor_by_765", 751, 765, {**PLAY, "0x001d": 0, "0x00ce": 176,
                                                "0x0086": {"min": 170, "max": 210}}),
        milestone("exit", 751, END, {**ROOM, "0x000e": 2, "0x00ce": 176}, "section"),
    ], ((706, 707), (752, 755), (764, 767)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    job = build()
    if parser.parse_args().check:
        check(job)
    else:
        run("continuation", job)
