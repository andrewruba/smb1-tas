#!/usr/bin/env python3
"""Test earlier floor recovery after the existing fish-room turn jump."""
from hashlib import sha256
from itertools import product
import json

from pilot import LEFT, OUT, PARENT, PARENT_HASH, approach, configuration, edits


SEEDS = ((9, "stock"), (0, "late"), (4, "late"), (8, "late"), (27, "late"), (31, "late"))


def main():
    assert sha256(PARENT.read_bytes()).hexdigest() == PARENT_HASH
    stock = [line.split("|")[2] for line in PARENT.read_text().splitlines() if line.startswith("|")]
    trials = []
    for (steps, turn), first_hold, boost, launch in product(
            SEEDS, (1, 2, 3, 4), (None, 16524, 16526, 16528, 16530, 16532),
            (16532, 16533, 16534, 16535)):
        if boost is not None and boost > launch - 2:
            continue
        pads = approach(stock, steps, turn)
        for frame in range(16503 + first_hold, 16508):
            pads[frame] = LEFT
        for frame in range(16532, 16542):
            if stock[frame - 1] != LEFT:
                pads[frame] = LEFT
        if boost is not None:
            for frame in range(boost, launch - 1):
                pads[frame] = ".L....B."
        pads[launch - 1] = "R......."
        for frame in range(launch, launch + 6):
            pads[frame] = ".L.....A"
        # Some schedules reapply the inherited mask in the rewritten window.
        pads = {frame: pad for frame, pad in pads.items() if stock[frame - 1] != pad}
        trial_id = f"phase-{steps:02}-h{first_hold}-boost{boost or 0}-j{launch}"
        trials.append(dict(id=trial_id, edits=edits(pads)))
    assert len(trials) == 528
    config = configuration(trials)
    config["trace_windows"].insert(3, dict(start_frame=16523, end_frame=16535))
    with OUT.with_name("short-hop.json").open("x") as stream:
        stream.write(json.dumps(config, indent=2) + "\n")
    print(config["limits"])


if __name__ == "__main__":
    main()
