#!/usr/bin/env python3
"""Generate roof jumps and a low run-off from the 1-2 upper lift."""

import json
from itertools import product

from approach import JUMP, OUT, PLAY, RUN


BRANCH, END = 3486, 3595
OUTPUT = OUT.with_name("departure.json")


def config():
    trials = [dict(id="upper-runoff", edits=[
        dict(frame=BRANCH + 1, length=END - BRANCH, buttons=RUN),
    ])]
    for takeoff, hold in product(range(3487, 3509), (8, 12, 16, 20, 24, 28, 32)):
        edits = []
        if takeoff > BRANCH + 1:
            edits.append(dict(frame=BRANCH + 1, length=takeoff - BRANCH - 1, buttons=RUN))
        edits.extend([
            dict(frame=takeoff, length=hold, buttons=JUMP),
            dict(frame=takeoff + hold, length=END - takeoff - hold + 1, buttons=RUN),
        ])
        trials.append(dict(id=f"roof-{takeoff}-{hold:02d}", edits=edits))
    assert len(trials) == 155
    grounded = {**PLAY, "0x001d": 0, "0x009f": 0, "0x006d": 10}
    milestones = [
        dict(id="roof_support", kind="diagnostic", start_frame=3518, end_frame=END,
             when={**grounded, "0x00ce": 0}),
        dict(id="cross_exit", kind="diagnostic", start_frame=3560, end_frame=END,
             when={**PLAY, "0x006d": 10, "0x0086": {"min": 128, "max": 255}}),
        dict(id="lower_floor", kind="diagnostic", start_frame=3518, end_frame=END,
             when={**grounded, "0x00ce": 128, "0x0086": {"min": 0, "max": 95}}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=3520, end_frame=3549),
                               dict(start_frame=3570, end_frame=3595)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in milestones],
                                   max_snapshots=(len(trials) + 1) * 20))


if __name__ == "__main__":
    with OUTPUT.open("x") as output:
        output.write(json.dumps(config(), indent=2) + "\n")
    print("155 changed histories")
