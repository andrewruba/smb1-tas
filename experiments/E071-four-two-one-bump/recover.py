#!/usr/bin/env python3
"""Test a different first-bump contact height and recovery in 4-2."""
import argparse
from itertools import product
import json

from pipes import ACTIVE, JUMP, ROOT, RUN
from tall import LEFT

OUT = ROOT / "local/experiments/E071/generated/first-bump-recovery.json"
BRANCH, END = 6771, 6836
COAST_JUMP = "......BA"


def policy(takeoff, coast, release, prep, rehop):
    inputs = {frame: RUN for frame in range(BRANCH + 1, END + 1)}
    for frame in range(takeoff - prep, takeoff):
        inputs[frame] = LEFT
    for frame in range(takeoff, takeoff + coast):
        inputs[frame] = COAST_JUMP
    for frame in range(takeoff + coast, release):
        inputs[frame] = JUMP
    if rehop:
        inputs[6803] = LEFT
        for frame in range(6804, 6807):
            inputs[frame] = JUMP

    edits = []
    for frame, buttons in inputs.items():
        if not edits or edits[-1]["buttons"] != buttons:
            edits.append(dict(frame=frame, length=1, buttons=buttons))
        else:
            edits[-1]["length"] += 1
    return dict(id=f"j{takeoff}-c{coast}-r{release}-l{prep}-next{int(rehop)}", edits=edits)


def config():
    combinations = product(range(6773, 6776), (0, 2, 4, 6), range(6788, 6794), (1, 2), (False, True))
    trials = [policy(*parameters) for parameters in combinations if parameters[0] - parameters[3] > BRANCH]
    assert len(trials) == 240
    events = [
        dict(id="wall_contact", kind="diagnostic", start_frame=6780, end_frame=6790,
             when={**ACTIVE, "0x006d": 1, "0x0086": {"min": 203, "max": 225},
                   "0x0057": 0, "0x0785": 16}),
        dict(id="initial_running_recovery", kind="diagnostic", start_frame=6791, end_frame=6830,
             when={**ACTIVE, "0x0057": 40}),
        dict(id="raised_floor_approach", kind="diagnostic", start_frame=6825, end_frame=END,
             when={**ACTIVE, "0x006d": 2, "0x0086": {"min": 32, "max": 64},
                   "0x00ce": 112, "0x001d": 0, "0x0057": 40}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=6783, end_frame=6813)],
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
    print("240 fixed first-bump histories")
