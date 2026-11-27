#!/usr/bin/env python3
"""Check the 8-4 raised-pipe return from two measured decorative-pipe poses."""
import argparse
from hashlib import sha256
from itertools import groupby, product

from search import HERE, JUMP, OUT, PLAY, RUN, config, event, press, run


BRANCH, END = 16113, 16420
SEEDS = {
    "220": (HERE / "candidates/early-decorative-pipe.fm2",
            "72b82100a617ff47fbb88e7deace75d254373901acf82af101407704596a75b3"),
    "248": (OUT / "transfer-later-left-001/candidates/j16050h29-coast.fm2",
            "3d86dcd38a86608f2223a51168d1ac0c29a00d9bd5dfa7e19717c555f66990f7"),
}
FIRST_PRESSES = {"a": ".......A", "r": JUMP, "l": ".L....BA", "lr": "RL....BA"}
DOWN = {"d": "..D.....", "rd": "R.D...B."}
CASTLE = {**PLAY, "0x0750": 101, "0x0751": 12}


def plan(takeoff=16116):
    trials = []
    approach_holds = range(29, 33) if takeoff == 16115 else range(26, 33)
    restarts = range(1, 6) if takeoff == 16115 else range(1, 4)
    for first_hold, launch, wall_hold, restart, down in product(
            approach_holds, FIRST_PRESSES, (2, 3, 5, 6), restarts, DOWN):
        pads = dict.fromkeys(range(16114, 16186), "........")
        pads[16114] = pads[16115] = ".L....B."
        for frame in range(takeoff, 16164):
            pads[frame] = JUMP if frame < takeoff + first_hold else RUN
        pads[16164] = FIRST_PRESSES[launch]
        for frame in range(16164 + restart, 16183):
            pads[frame] = "RL......" if 16175 <= frame <= 16179 else RUN
        for frame in range(16165, 16164 + wall_hold):
            pads[frame] = pads[frame][:-1] + "A"
        pads[16183] = DOWN[down]
        pads[16184] = pads[16185] = DOWN["d"]
        edits = []
        for mask, group in groupby(pads, key=pads.__getitem__):
            frames = list(group)
            edits.append(press(frames[0], len(frames), mask))
        trials.append(dict(id=f"h{first_hold}-wall{launch}{wall_hold}-r{restart}-{down}", edits=edits))
    assert len(trials) == (640 if takeoff == 16115 else 672)
    preparation = (event("prepared_run", 16114, 16114, {**PLAY, "0x001d": 0, "0x00ce": 128,
                                                        "0x0057": 40, "0x0033": 2, "0x006d": 8})
                   if takeoff == 16115 else
                   event("last_support", 16115, 16115, {**PLAY, "0x001d": 0, "0x00ce": 128,
                                                        "0x006d": 8, "0x0086": 252}))
    return config(BRANCH, END, trials, [preparation,
        event("wall_support", 16161, 16164, {**CASTLE, "0x001d": 0,
                                              "0x00ce": {"min": 80, "max": 96}, "0x006d": 9,
                                              "0x0086": {"min": 113, "max": 121}}),
        event("raised_pipe", 16164, 16185, {**CASTLE, "0x000e": 3, "0x00ce": 64, "0x006d": 9,
                                            "0x0086": {"min": 132, "max": 140}}),
        event("fish_room", 16320, END, {**CASTLE, "0x006d": 12}, "section"),
    ], ((16114, 16117), (16162, 16169), (16181, 16185)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("force", choices=SEEDS)
    parser.add_argument("--takeoff", type=int, choices=(16115, 16116), default=16116)
    args = parser.parse_args()
    movie, digest = SEEDS[args.force]
    assert sha256(movie.read_bytes()).hexdigest() == digest
    batch = "early-takeoff" if args.takeoff == 16115 else "late-pipe"
    run(f"{batch}-{args.force}", movie, plan(args.takeoff))


if __name__ == "__main__":
    main()
