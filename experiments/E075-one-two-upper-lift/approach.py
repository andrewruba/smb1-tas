#!/usr/bin/env python3
"""Generate the bounded 1-2 high-brick approach."""

import json
from itertools import product
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E075/generated/approach.json"
BRANCH, END = 3371, 3470
RUN, JUMP = "R.....B.", "R.....BA"
PLAY = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x000e": 8, "0x00b5": 1, "0x074e": 2}


def config():
    stair = product(range(3372, 3381), (20, 24, 28, 32, 36, 40, 48, 56))
    lift = product(range(3406, 3409), range(16, 49, 2))
    trials = []
    for takeoff, hold in (*stair, *lift):
        trials.append(dict(id=f"jump-{takeoff}-{hold:02d}", edits=[
            dict(frame=takeoff, length=hold, buttons=JUMP),
            dict(frame=takeoff + hold, length=END - takeoff - hold + 1, buttons=RUN),
        ]))
    assert len(trials) == 123
    milestones = [
        dict(id="brick_support", kind="diagnostic", start_frame=3418, end_frame=END,
             when={**PLAY, "0x006d": 9, "0x0086": {"min": 4, "max": 103},
                   "0x00ce": 96, "0x001d": 0, "0x009f": 0}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=3418, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=["brick_support"], max_snapshots=1240))


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("x") as output:
        output.write(json.dumps(config(), indent=2) + "\n")
    print("123 changed histories")
