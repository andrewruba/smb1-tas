#!/usr/bin/env python3
"""Measure a full-speed leap over the tall 4-2 pipe from the new upper route."""
import argparse
from itertools import product
import json

from pipes import ACTIVE, JUMP, ROOT, RUN

OUT = ROOT / "local/experiments/E071/generated/tall-pipe.json"
BRANCH, END = 7093, 7152
LEFT = ".L....B."


def config():
    trials = []
    for takeoff, hold, prep in product(range(7095, 7103), (8, 10, 12, 14, 16, 18, 21, 24), (False, True)):
        start = takeoff - int(prep)
        changes = []
        if start > BRANCH + 1:
            changes.append(dict(frame=BRANCH + 1, length=start - BRANCH - 1, buttons=RUN))
        if prep:
            changes.append(dict(frame=start, length=1, buttons=LEFT))
        changes.extend([
            dict(frame=takeoff, length=hold, buttons=JUMP),
            dict(frame=takeoff + hold, length=END - takeoff - hold + 1, buttons=RUN),
        ])
        trials.append(dict(id=f"j{takeoff}-h{hold}-prep{int(prep)}", edits=changes))
    events = [
        dict(id="tall_pipe_ground", kind="diagnostic", start_frame=7113, end_frame=7131,
             when={**ACTIVE, "0x006d": 4, "0x0086": {"min": 224, "max": 255},
                   "0x00ce": 64, "0x001d": 0, "0x0057": 40}),
        dict(id="west_source_approach", kind="diagnostic", start_frame=7140, end_frame=END,
             when={**ACTIVE, "0x006d": 5, "0x0086": {"min": 48, "max": 59},
                   "0x00ce": {"min": 0, "max": 143}, "0x0057": 40}),
        dict(id="destination_advance", kind="diagnostic", start_frame=7141, end_frame=END,
             when={**ACTIVE, "0x0750": 66, "0x0751": 8}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=7114, end_frame=7129),
                               dict(start_frame=7137, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in events],
                                   max_snapshots=(len(trials) + 1) * 20))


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
    print("128 fixed tall-pipe leap histories")
