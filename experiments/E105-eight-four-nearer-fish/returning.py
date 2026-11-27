#!/usr/bin/env python3
"""Try the 8-4 water-pipe return after the earlier Cheep Cheep bounce."""
import argparse
import csv
from hashlib import file_digest
from itertools import product

from approach import build as approach
from fish import BRANCH, LEFT, OUT, ROOM, RUN, edits, event, job, run


CONTACT, LAST = 16494, 16745
SEEDS = {
    "high-left": ("x3372-j16470-h19-p1", 55, 2),
    "low-left": ("x3372-j16467-h19-p1", 61, 2),
    "high-right": ("x3372-j16470-h19-p0", 55, 1),
}
APPROACH_SHA256 = "6240a695c03e932f68fe6d39e2e20272bc2cd0eb225e20a4c60e9a9e3b224eb9"


def build():
    path = OUT / "approach-001/milestones.csv"
    with path.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == APPROACH_SHA256
    with path.open(newline="") as stream:
        records = {r["episode_id"]: r for r in csv.DictReader(stream) if r["milestone_id"] == "stomp"}
    source = {r["id"]: r["edits"] for r in approach()["trials"]}
    jumps = [(0, 0, False), *product(range(16530, 16536), (5, 7), (False, True))]
    trials = []
    for name, (seed, y, facing) in SEEDS.items():
        actual = records[seed]
        assert tuple(int(actual[k]) for k in ("frame", "y", "facing", "speed")) == (CONTACT, y, facing, 40)
        prefix = {frame: edit["buttons"] for edit in source[seed]
                  for frame in range(edit["frame"], edit["frame"] + edit["length"])
                  if frame <= CONTACT}
        for brake, (jump, hold, prep) in product(range(16501, 16513), jumps):
            pads = {**prefix, **dict.fromkeys(range(CONTACT + 1, brake), RUN),
                    **dict.fromkeys(range(brake, 16563), LEFT)}
            if prep:
                pads[jump - 1] = RUN
            for frame in range(jump, jump + hold):
                pads[frame] = ".L....BA"
            for frame in range(16548, 16563, 2):
                pads[frame] = "..D....."
            identifier = f"{name}-b{brake}-j{jump}h{hold}p{int(prep)}"
            trials.append(dict(id=identifier, edits=list(edits(pads))))
    assert len(trials) == 900
    castle = {k: v for k, v in ROOM.items() if k != "0x000e"}
    milestones = [
        event("stomp", CONTACT, CONTACT, {**ROOM, "0x000f": 1, "0x0016": 20,
                                         "0x001e": 32, "0x009f": 253}),
        event("water_loaded", 16500, 16562, {**ROOM, "0x0750": 2, "0x0751": 0}),
        event("running_left_floor", 16513, 16540, {**ROOM, "0x0750": 2, "0x0751": 0,
                                                 "0x0057": {"min": 216, "max": 231},
                                                 "0x00ce": 128, "0x001d": 0}),
        event("pipe", 16540, 16563, {**castle, "0x000e": 3, "0x0750": 2, "0x0751": 0}),
        event("water_ready", 16690, LAST, {**ROOM, "0x074e": 0, "0x0750": 2,
                                          "0x0751": 0}, "section"),
    ]
    return job(BRANCH, LAST, trials, milestones, ((16510, 16517), (16528, 16535), (16546, 16553)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    run("returns", build(), parser.parse_args().check)
