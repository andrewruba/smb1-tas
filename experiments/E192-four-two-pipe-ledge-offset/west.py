#!/usr/bin/env python3
"""Vary the first pipe landing before the stock NES 4-2 ledge jump."""

import argparse
from itertools import product

from ledge import (BRANCH, LB, LR, MOVIE, OUT, RB, SCOUT_END, SEEDS, edits, event,
                   execute, h, job, recover, recovery, source, validate_config)


WEST_BRANCH = 7055
FIRST_SUPPORT = "first-pipe-support"


def comparison():
    trials = []
    for turn, start, length, hold in product((LB, LR), range(7056, 7062), range(5, 10), (1, 2)):
        pads = dict.fromkeys(range(WEST_BRANCH + 1, SCOUT_END + 1), RB)
        pads.update(dict.fromkeys(range(start, start + length), turn))
        for frame in range(BRANCH + 1, BRANCH + hold + 1):
            pads[frame] = "R.....BA"
        label = f"t{int(turn == LR)}-{start}x{length}-a{hold}"
        trials.append(dict(id=label, edits=edits(pads.values(), WEST_BRANCH)))

    first = {"0x006d": 4, "0x0086": {"min": 128, "max": 156}, "0x00ce": 128, "0x001d": 0}
    low = {"0x006d": 4, "0x0086": {"min": 180, "max": 200}, "0x00ce": {"min": 117, "max": 127},
           "0x009f": {"min": 0, "max": 127}}
    events = [event(FIRST_SUPPORT, BRANCH, BRANCH, first), event("low-pose", 7078, SCOUT_END, low),
              event("low-ledge", 7078, SCOUT_END, {**low, "0x0057": 0, "0x0785": 16}),
              event("live-end", SCOUT_END, SCOUT_END, {})]
    return job(WEST_BRANCH, SCOUT_END, trials, events, BRANCH)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "scout", "recover"))
    parser.add_argument("--seed", choices=SEEDS)
    args = parser.parse_args()
    if args.stage == "check":
        _, _, _, inputs = h.read_movie(MOVIE)
        for seed in SEEDS:
            assert source(seed)
        for config in (comparison(), recovery(7078)):
            print(validate_config(config, inputs)["bounds"])
    elif args.stage == "scout":
        if args.seed is None:
            parser.error("scout requires --seed")
        OUT.mkdir(parents=True, exist_ok=True)
        movie = OUT / f"west-{args.seed}-parent.fm2"
        with movie.open("xb") as stream:
            stream.write(source(args.seed))
        execute(f"west-{args.seed}", movie, comparison())
    else:
        recover("west", FIRST_SUPPORT)


if __name__ == "__main__":
    main()
