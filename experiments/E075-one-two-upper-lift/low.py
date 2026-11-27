#!/usr/bin/env python3
"""Generate direct one-jump exit approaches after the upper-platform run-off."""

import json
from itertools import product

from approach import JUMP, OUT, PLAY, RUN


BRANCH, END = 3540, 3596
OUTPUT = OUT.with_name("low.json")


def config():
    trials = []
    for takeoff, hold in product(range(3541, 3559), range(1, 29)):
        trials.append(dict(id=f"low-{takeoff}-{hold:02d}", edits=[
            dict(frame=takeoff, length=hold, buttons=JUMP),
            dict(frame=takeoff + hold, length=END - takeoff - hold + 1, buttons=RUN),
        ]))
    assert len(trials) == 504
    chamber = {**PLAY, "0x006d": 10, "0x0086": {"min": 108, "max": 150}}
    milestones = [
        dict(id="collision", kind="diagnostic", start_frame=3556, end_frame=END,
             when={**chamber, "0x0785": 16, "0x0057": 0}),
        dict(id="seam_support", kind="diagnostic", start_frame=3556, end_frame=END,
             when={**chamber, "0x00ce": 64, "0x001d": 0, "0x009f": 0}),
        dict(id="exit_crossing", kind="diagnostic", start_frame=3556, end_frame=END,
             when={**PLAY, "0x006d": 10, "0x0086": {"min": 128, "max": 255}}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=3567, end_frame=3596)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in milestones],
                                   max_snapshots=(len(trials) + 1) * 20))


if __name__ == "__main__":
    with OUTPUT.open("x") as output:
        output.write(json.dumps(config(), indent=2) + "\n")
    print("504 changed histories")
