#!/usr/bin/env python3
"""Try grounded Down inputs before a fresh 1-1 flagpole jump."""
import argparse
from hashlib import sha256
from itertools import product

from scout import ONE_ONE, OUT, ROOT, RIGHT, NONE, config, event, movie_masks, run


END = 1296
SEEDS = {
    "fast-floor": (1278, range(1281, 1286), OUT / "stair-001/candidates/combined-force-j0h0-r6.fm2",
                   "3531851b874b74ef64b1efa6d342f8f774e26e6d953f55eac0297eb3d1307f95"),
    "early-floor": (1284, range(1285, 1288),
                    ROOT / "local/experiments/E080/stair-phase-001/candidates/stair2-j1232-h1.fm2",
                    "aaabb66534759da4e9c3d6f74b638d55c674c70ddd20242f7ac46420bfa0be75"),
    "stock-floor": (1285, range(1286, 1289),
                    ROOT / "experiments/E047-flag-moving-direction/candidates/phase-six-grab-right.fm2",
                    "ca4132c42fbb83e5ea327ee9d523e0ba6cb10bdc4deb2648b0ec44c9e88e3a54"),
}
PRESSES = {"d": "..D.....", "dr": "R.D.....", "dl": ".LD.....", "dlr": "RLD....."}
TAKEOFFS = {"a": ".......A", "r": "R......A", "l": ".L.....A", "lr": "RL.....A"}


def plan(branch, pulses, parent):
    trials = []
    for frame, (kind, down), wait, (direction, jump), hold, restart in product(
            pulses, PRESSES.items(), (1, 2), TAKEOFFS.items(), (1, 2), (2, 3)):
        launch = frame + wait
        pads = dict.fromkeys(range(branch + 1, END + 1), NONE)
        for index in range(branch + 1, frame):
            pads[index] = parent[index - 1][:-1] + "."
        pads[frame] = down
        pads[launch] = jump
        if hold == 2:
            pads[launch + 1] = TAKEOFFS["a"]
        for index in range(launch + restart, END + 1):
            pads[index] = RIGHT
        edits = [dict(frame=index, length=1, buttons=mask) for index, mask in pads.items()
                 if mask != parent[index - 1]]
        trials.append(dict(id=f"f{frame}-{kind}-w{wait}-{direction}h{hold}-r{restart}", edits=edits))
    assert len(trials) == len(pulses) * 128
    grounded = {**ONE_ONE, "0x000e": 8, "0x001d": 0, "0x00ce": 176, "0x006d": 12,
                "0x0700": {"min": 0, "max": 27}}
    milestones = [
        dict(event("grounded_down", pulses[0], pulses[-1], {"0x06fc": {"min": 4, "max": 7}}),
             previous=grounded),
        event("direct_flag", 1286, END, {**ONE_ONE, "0x000e": 5, "0x001d": 3}),
    ]
    return config(branch, END, trials, milestones, ((pulses[0], END),))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    args = parser.parse_args()
    branch, pulses, parent, digest = SEEDS[args.seed]
    assert sha256(parent.read_bytes()).hexdigest() == digest
    run(f"ground-{args.seed}", parent, plan(branch, pulses, movie_masks(parent)))
