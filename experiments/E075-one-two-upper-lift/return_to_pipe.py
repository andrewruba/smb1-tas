#!/usr/bin/env python3
"""Measure ordinary drops off the far end of the 1-2 roof and left pipe approaches."""

import json
from itertools import product

from approach import OUT, PLAY, RUN


BRANCH, END = 3595, 3830
OUTPUT = OUT.with_name("return.json")


def config():
    trials = []
    for turn, (label, mask) in product(range(3694, 3705), (("left", ".L......"), ("run", ".L....B."))):
        edits = [dict(frame=BRANCH + 1, length=turn - BRANCH - 1, buttons=RUN),
                 dict(frame=turn, length=END - turn + 1, buttons=mask)]
        trials.append(dict(id=f"turn-{turn}-{label}", edits=edits))
    events = [
        dict(id="right_drop", kind="diagnostic", start_frame=3689, end_frame=END,
             when={**PLAY, "0x006d": 11, "0x0086": {"min": 173, "max": 255}, "0x001d": 2}),
        dict(id="world_four_pipe_mouth", kind="diagnostic", start_frame=3745, end_frame=END,
             when={**PLAY, "0x006d": 11, "0x0086": {"min": 36, "max": 44},
                   "0x00ce": 128, "0x001d": 0, "0x009f": 0, "0x06d6": 4}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=3694, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in events], max_snapshots=400))


if __name__ == "__main__":
    with OUTPUT.open("x") as output:
        output.write(json.dumps(config(), indent=2) + "\n")
    print("22 changed histories")
