#!/usr/bin/env python3
"""Test whether the short NES 4-2 jump can miss the first ledge snap."""

import argparse
from itertools import product
from pathlib import Path

from ledge import B, LB, OUT, RB, SCOUT_END, digest, edits, event, execute, h, job, validate_config


HERE = Path(__file__).resolve().parent
PARENT = HERE / "candidates" / "western-first-pipe.fm2"
PARENT_SHA = "c7226325a7fe283943f206a56889e1205e5d3d84b5f59cd1603b37128ffaab2d"
BRANCH = 7079


def comparison():
    trials = []
    for start, length, coast in product(range(7080, 7088), (1, 2), (0, 2, 4, 7)):
        pads = dict.fromkeys(range(BRANCH + 1, SCOUT_END + 1), RB)
        pads.update(dict.fromkeys(range(start, start + length), LB))
        pads.update(dict.fromkeys(range(start + length, start + length + coast), B))
        trials.append(dict(id=f"l{start}x{length}-c{coast}", edits=edits(pads.values(), BRANCH)))

    correction = {"0x006d": 4, "0x0086": {"min": 179, "max": 184}, "0x0057": 0, "0x0785": 16}
    events = [event("early-foot", 7089, 7091, {**correction, "0x00ce": {"min": 117, "max": 119}}),
              event("later-correction", 7090, 7096, {**correction, "0x00ce": {"min": 120, "max": 127}}),
              event("live-end", SCOUT_END, SCOUT_END, {})]
    return job(BRANCH, SCOUT_END, trials, events, BRANCH)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate without playing the movies.")
    args = parser.parse_args()
    assert digest(PARENT) == PARENT_SHA
    config = comparison()
    if args.check:
        _, _, _, inputs = h.read_movie(PARENT)
        print(validate_config(config, inputs)["bounds"])
        return
    OUT.mkdir(parents=True, exist_ok=True)
    execute("edge", PARENT, config)


if __name__ == "__main__":
    main()
