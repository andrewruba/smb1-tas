#!/usr/bin/env python3
"""Define the ordinary full-speed first-pipe passage after the upper gap."""
import argparse
from itertools import product
import json

from pilot import ROOT
from upper import RUN, JUMP

OUT = ROOT / "local/experiments/E071/generated/first-pipe.json"
BRANCH, END = 7045, 7099
ACTIVE = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2,
          "0x0750": 47, "0x0751": 0, "0x000e": 8, "0x00b5": 1}


def config():
    trials = []
    for takeoff, hold in product(range(7054, 7066), (20, 22, 24, 26, 28)):
        trials.append(dict(id=f"j{takeoff}-h{hold}", edits=[
            dict(frame=BRANCH + 1, length=takeoff - BRANCH - 1, buttons=RUN),
            dict(frame=takeoff, length=hold, buttons=JUMP),
            dict(frame=takeoff + hold, length=END - takeoff - hold + 1, buttons=RUN),
        ]))
    events = [
        dict(id="first_pipe_clear", kind="diagnostic", start_frame=7068, end_frame=7092,
             when={**ACTIVE, "0x006d": 4, "0x0086": {"min": 144, "max": 164},
                   "0x00ce": {"min": 0, "max": 127}, "0x0057": 40}),
        dict(id="raised_blocks_ground", kind="diagnostic", start_frame=7078, end_frame=END,
             when={**ACTIVE, "0x006d": 4, "0x0086": {"min": 168, "max": 199},
                   "0x00ce": 112, "0x001d": 0, "0x0057": 40}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=7084, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=False,
                                   milestones=[event["id"] for event in events],
                                   max_snapshots=(len(trials) + 1) * 10))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = json.dumps(config(), indent=2) + "\n"
    if args.check:
        assert OUT.read_text() == content
    else:
        OUT.parent.mkdir(exist_ok=True, parents=True)
        with OUT.open("x") as stream:
            stream.write(content)
    print("60 fixed first-pipe leap histories")
