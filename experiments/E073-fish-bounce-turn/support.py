#!/usr/bin/env python3
"""Approach the water-pipe lip while preserving the favorable nearby fish."""
import argparse
from itertools import product
import json

from spawn import ACTIVE, ROOT, RUN

OUT = ROOT / "local/experiments/E073/generated/fish-support.json"
BRANCH, END = 16435, 16491
BOTH, JUMP = "RL....B.", "R.....BA"
FISH_ROOM = {**ACTIVE, "0x0751": 1}


def grouped(inputs):
    edits = []
    for frame, buttons in inputs.items():
        if not edits or edits[-1]["buttons"] != buttons:
            edits.append(dict(frame=frame, length=1, buttons=buttons))
        else:
            edits[-1]["length"] += 1
    return edits


def config():
    pulses = [(16436, 1), (16436, 2), (16437, 1)]
    trials = []
    for (brake, duration), takeoff, hold in product(
            pulses, range(16453, 16468), (4, 6, 8, 10, 12, 14, 16)):
        inputs = dict.fromkeys(range(BRANCH + 1, END + 1), RUN)
        for frame in range(brake, brake + duration):
            inputs[frame] = BOTH
        for frame in range(takeoff, takeoff + hold):
            inputs[frame] = JUMP
        trials.append(dict(id=f"b{brake}-p{duration}-j{takeoff}-h{hold}", edits=grouped(inputs)))
    assert len(trials) == 315
    events = [
        dict(id="nearby_fish_birth", kind="diagnostic", start_frame=16436, end_frame=16440,
             when={**FISH_ROOM, "0x000f": 1, "0x0016": 20, "0x0058": 12,
                   "0x00a0": 251, "0x00b6": 1, "0x00cf": 248},
             previous={"0x000f": 0}),
        dict(id="outward_pipe_support", kind="diagnostic", start_frame=16469, end_frame=16490,
             when={**FISH_ROOM, "0x006d": 13, "0x0086": {"min": 52, "max": 92},
                   "0x00ce": 80, "0x001d": 0, "0x0057": 40}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=16472, end_frame=16490)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in events],
                                   max_snapshots=(len(trials) + 1) * 15))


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
    print("315 fixed nearby-fish pipe approaches")
