#!/usr/bin/env python3
"""Test new first-jump phases with the stock ledge input preserved."""
from hashlib import sha256
from itertools import product
import json

from generate import BOTH, IDLE, LEFT, OUT, PARENT, PARENT_SHA256, RIGHT, RUN
from generate import BRANCH, LAST_EDIT, configuration, hop_family, jump


def new_phases():
    for first, launch, hold, pulse, second in product(
            (BOTH, RIGHT, RUN), (16355, 16357, 16358, 16359), (1, 2, 3),
            (IDLE, RIGHT), range(16377, 16382)):
        pads = dict.fromkeys(range(BRANCH + 1, LAST_EDIT + 1), RIGHT)
        pads[BRANCH + 1] = BOTH
        pads[launch] = first[:-1] + "A"
        for frame in range(launch + 1, launch + hold):
            pads[frame] = RIGHT[:-1] + "A"
        pads[16371] = pulse
        pads[second - 2] = RUN
        pads[second - 1] = LEFT
        jump(pads, second, 30, RIGHT)
        yield (f"phase-{first}-j{launch}-h{hold}-p{pulse}-s{second}", pads)


def preserved_ledge(family, stock):
    for name, pads in family:
        pads[LAST_EDIT] = stock
        yield name, pads


def main():
    assert sha256(PARENT.read_bytes()).hexdigest() == PARENT_SHA256
    masks = [line.split("|")[2] for line in PARENT.read_text().splitlines() if line.startswith("|")]
    assert masks[LAST_EDIT - 1] == RUN
    parent = tuple(masks[BRANCH:LAST_EDIT])
    for name, family in (("preserved", hop_family()), ("new", new_phases())):
        config = configuration(preserved_ledge(family, RUN), parent)
        with (OUT / f"phase-{name}.json").open("x") as stream:
            stream.write(json.dumps(config, indent=2) + "\n")
        print(name, len(config["trials"]), config["limits"]["max_emulated_frames"])


if __name__ == "__main__":
    main()
