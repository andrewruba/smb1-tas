#!/usr/bin/env python3
"""Pair the approach force classes with different grounded skid inputs."""
from hashlib import sha256
from itertools import product
import json

from pilot import OUT, PARENT, PARENT_HASH, approach, configuration, edits


PREPARATION = {"left": ".L......", "left-b": ".L....B.",
               "both-b": "RL....B.", "b": "......B."}


def main():
    assert sha256(PARENT.read_bytes()).hexdigest() == PARENT_HASH
    stock = [line.split("|")[2] for line in PARENT.read_text().splitlines() if line.startswith("|")]
    assert stock[16501] == "RL......"
    trials = []
    for steps, turn, prep in product(range(32), ("early", "stock", "late"), PREPARATION):
        pads = approach(stock, steps, turn)
        pads[16502] = PREPARATION[prep]
        trials.append(dict(id=f"phase-{steps:02}-{turn}-{prep}-down", edits=edits(pads)))
    assert len(trials) == 384
    config = configuration(trials)
    config["trace_windows"].insert(2, dict(start_frame=16500, end_frame=16505))
    with OUT.with_name("skid.json").open("x") as stream:
        stream.write(json.dumps(config, indent=2) + "\n")
    print(config["limits"])


if __name__ == "__main__":
    main()
