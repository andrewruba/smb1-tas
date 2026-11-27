#!/usr/bin/env python3
"""Generate the high-brick jump to the upper member of the 1-2 lift pair."""

import json
from itertools import product

from approach import JUMP, OUT, PLAY, RUN


BRANCH, END = 3440, 3510
OUTPUT = OUT.with_name("transfer.json")


def config():
    trials = []
    for takeoff, hold in product(range(3441, 3468), range(12, 35)):
        trials.append(dict(id=f"jump-{takeoff}-{hold:02d}", edits=[
            dict(frame=takeoff, length=hold, buttons=JUMP),
            dict(frame=takeoff + hold, length=END - takeoff - hold + 1, buttons=RUN),
        ]))
    assert len(trials) == 621
    milestones = [
        dict(id="upper_support", kind="diagnostic", start_frame=3475, end_frame=END,
             when={**PLAY, "0x006d": 9, "0x0086": {"min": 154, "max": 214},
                   "0x00ce": {"min": 0, "max": 63}, "0x001d": 0, "0x009f": 0,
                   "0x0010": 1, "0x0017": 38, "0x03a3": 0}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=3480, end_frame=3505)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=["upper_support"], max_snapshots=6220))


if __name__ == "__main__":
    with OUTPUT.open("x") as output:
        output.write(json.dumps(config(), indent=2) + "\n")
    print("621 changed histories")
