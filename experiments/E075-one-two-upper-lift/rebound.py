#!/usr/bin/env python3
"""Test one rebound from the high-approach 1-2 seam near jump apex."""

import json
from itertools import groupby, product

from approach import OUT, RUN
from seam import BRANCH, END
from low import config as low_config


OUTPUT = OUT.with_name("rebound.json")
JUMPS = ((3544, 22), (3545, 21), (3546, 20), (3547, 19), (3547, 20), (3548, 19),
         (3548, 20), (3549, 19), (3549, 20), (3550, 20), (3551, 21), (3552, 20))


def config():
    trials = []
    for (takeoff, hold), rebound, delay in product(JUMPS, range(3577, 3583), (3, 4, 5)):
        inputs = dict.fromkeys(range(BRANCH + 1, END + 1), RUN)
        for frame in range(3563, 3566):
            inputs[frame] = ".L....B."
        for frame in range(takeoff, takeoff + hold):
            inputs[frame] = inputs[frame][:-1] + "A"
        inputs[3572] = "RL......"
        for frame in range(3573, rebound + delay):
            inputs[frame] = "........"
        inputs[rebound] = ".......A"
        for frame in range(rebound + delay, rebound + delay + 4):
            inputs[frame] = "RL......"
        edits = []
        frame = BRANCH + 1
        for mask, group in groupby(inputs.values()):
            count = len(list(group))
            edits.append(dict(frame=frame, length=count, buttons=mask))
            frame += count
        name = f"one-{takeoff}-{hold:02d}-{rebound}-{delay}"
        trials.append(dict(id=name, edits=edits))
    assert len(trials) == 216
    milestones = low_config()["milestones"]
    for event in milestones:
        event["end_frame"] = END
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=3569, end_frame=3594),
                               dict(start_frame=END, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in milestones],
                                   max_snapshots=(len(trials) + 1) * 20))


if __name__ == "__main__":
    with OUTPUT.open("x") as output:
        output.write(json.dumps(config(), indent=2) + "\n")
    print("216 changed histories")
