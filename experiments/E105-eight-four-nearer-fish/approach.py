#!/usr/bin/env python3
"""Try approaching the new flying Cheep Cheep at four observed spawn positions."""
import argparse
import csv
from hashlib import file_digest
from itertools import product

from fish import BRANCH, LEFT, OUT, ROOM, RUN, edits, event, job, run, scout


PREFIX_END, LAST = 16456, 16525
SEEDS = {
    3369: "both-16426-h11-p2",
    3370: "both-16424-h7-p2",
    3371: "both-16424-h6-p4",
    3372: "both-16421-h7-p2",
}
BIRTH_SHA256 = "2d50170bca330762bd63a87ffee2f33f9dc85e640b18e9b221cb4ca4c03157b3"


def build():
    path = OUT / "scout-001/milestones.csv"
    with path.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == BIRTH_SHA256
    with path.open(newline="") as stream:
        births = {r["episode_id"]: r for r in csv.DictReader(stream) if r["milestone_id"] == "birth_slot_0"}
    scout_trials = {row["id"]: row["edits"] for row in scout()["trials"]}
    trials = []
    for fish_x, seed in SEEDS.items():
        row = births[seed]
        birth = bytes.fromhex(row["ram_hex"])
        assert int(row["frame"]) == 16442 and birth[0x58] == 16
        assert birth[0x6e] * 256 + birth[0x87] == fish_x
        prefix = {frame: edit["buttons"] for edit in scout_trials[seed]
                  for frame in range(edit["frame"], edit["frame"] + edit["length"])
                  if frame <= PREFIX_END}
        for launch, hold, turn in product(range(16458, 16477), (6, 8, 10, 12, 15, 19), (False, True)):
            pads = {**prefix, **dict.fromkeys(range(PREFIX_END + 1, LAST + 1), RUN)}
            if turn:
                pads[launch - 1] = LEFT
            for frame in range(launch, launch + hold):
                pads[frame] = "R.....BA"
            identifier = f"x{fish_x}-j{launch}-h{hold}-p{int(turn)}"
            trials.append(dict(id=identifier, edits=list(edits(pads))))
    assert len(trials) == 912
    milestones = [
        event("near_birth", 16442, 16442, {**ROOM, "0x000f": 1, "0x0016": 20,
                                          "0x0058": 16, "0x00cf": 248}),
        event("stomp", 16474, LAST, {**ROOM, "0x000f": 1, "0x0016": 20,
                                    "0x001e": 32, "0x009f": 253}),
        event("lip", 16468, 16510, {**ROOM, "0x001d": 0, "0x00ce": 80, "0x006d": 13,
                                   "0x0086": {"min": 52, "max": 92}}),
        event("water_loaded", 16498, LAST, {**ROOM, "0x0750": 2, "0x0751": 0}),
    ]
    return job(BRANCH, LAST, trials, milestones, ((16475, 16515), (16523, LAST)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    run("approach", build(), parser.parse_args().check)
