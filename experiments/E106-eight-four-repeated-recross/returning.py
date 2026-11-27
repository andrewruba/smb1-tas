#!/usr/bin/env python3
"""Check original-controller returns from three verified double scrolls."""
import argparse
import csv
from itertools import product
import json

from model import OUT, digest
from replay import BRANCH, LEFT, LEFT_JUMP, LOADED, ROOM, config, definition, edits, event, run


SEEDS = {
    "early": ("m01-cross", 16536, 3438.625),
    "west": ("m02-after", 16537, 3433.3125),
    "third": ("m23-third", 16536, 3440.5),
}
PREFIX_END, END = 16532, 16750
MILESTONES_SHA = "6a044f3bdea66ca9411471bf7d294fd26ed3c9ec4fdd346e9fb0e27069fc3e37"


def build():
    source = OUT / "replay-001"
    path = source / "milestones.csv"
    assert digest(path) == MILESTONES_SHA
    with path.open(newline="") as stream:
        floors = {row["episode_id"]: row for row in csv.DictReader(stream)
                  if row["milestone_id"] == "running_floor"}
    known = {row["id"]: row["edits"] for row in definition()["trials"]}
    trials = []
    for label, (seed, floor, x) in SEEDS.items():
        row = floors[seed]
        assert int(row["frame"]) == floor
        assert int(row["x_page"]) * 256 + int(row["x"]) + int(row["x_sub"]) / 256 == x
        prefix = {frame: edit["buttons"] for edit in known[seed]
                  for frame in range(edit["frame"], edit["frame"] + edit["length"])
                  if frame <= PREFIX_END}
        for launch, hold, prep, down in product(range(16533, 16540), range(4, 9),
                                                 (False, True), (16548, 16550, 16552)):
            pads = {**prefix, **dict.fromkeys(range(PREFIX_END + 1, 16561), LEFT)}
            for frame in range(launch, launch + hold):
                pads[frame] = LEFT_JUMP
            if prep:
                if launch == PREFIX_END + 1:
                    pads[launch] = ".L.....A"
                else:
                    pads[launch - 1] = "R.....B."
            for frame in range(down, 16561):
                pads[frame] = "..D....."
            trials.append(dict(id=f"{label}-j{launch}-h{hold}-p{int(prep)}-d{down}",
                               edits=list(edits(pads))))
    assert len(trials) == 630
    castle = {key: value for key, value in LOADED.items() if key != "0x000e"}
    return config(END, trials, [
        event("water_loaded", 16508, 16529, LOADED),
        event("pipe", 16543, 16561, {**castle, "0x000e": 3}),
        event("water_ready", 16690, END, {**ROOM, "0x074e": 0, "0x0750": 2, "0x0751": 0,
                                     "0x006d": 0}, "section"),
    ], ((16514, 16517), (16530, 16541), (16546, 16554)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    run("returns", build(), parser.parse_args().check)
