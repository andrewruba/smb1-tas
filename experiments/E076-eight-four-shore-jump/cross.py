#!/usr/bin/env python3
"""Generate late running jumps across the first 8-4 lava gap."""

from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E076/generated/cross.json"
BRANCH, EDIT_END, END = 15624, 15714, 15980
RUN, JUMP = "R.....B.", "R.....BA"
CASTLE = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3, "0x00b5": 1}
PLAY = {**CASTLE, "0x000e": 8}


def config():
    trials = []
    for takeoff, hold in product(range(15643, 15651), range(20, 39)):
        trials.append(dict(id=f"shore-{takeoff}-{hold}", edits=[
            dict(frame=BRANCH + 1, length=takeoff - BRANCH - 1, buttons=RUN),
            dict(frame=takeoff, length=hold, buttons=JUMP),
            dict(frame=takeoff + hold, length=EDIT_END - takeoff - hold + 1, buttons=RUN),
        ]))
    assert len(trials) == 152
    events = [
        dict(id="platform_support", kind="diagnostic", start_frame=15645, end_frame=15713,
             when={**PLAY, "0x006d": 4, "0x00ce": 176, "0x001d": 0,
                   "0x0013": 1, "0x001a": 40, "0x03a6": 4}),
        dict(id="right_shore", kind="diagnostic", start_frame=15692, end_frame=15715,
             when={**PLAY, "0x006d": 4, "0x0086": {"min": 164, "max": 192},
                   "0x00ce": 128, "0x001d": 0}),
        dict(id="first_pipe", kind="diagnostic", start_frame=15735, end_frame=15815,
             when={**CASTLE, "0x000e": 3, "0x06de": 48, "0x0750": 229, "0x0751": 7}),
        dict(id="second_room", kind="section", start_frame=15880, end_frame=END,
             when={**PLAY, "0x006d": 7, "0x0750": 229, "0x0751": 7}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=15645, end_frame=15751)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in events],
                                   max_snapshots=(len(trials) + 1) * 25))


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("x") as output:
        output.write(json.dumps(config(), indent=2) + "\n")
    print("152 changed histories")
