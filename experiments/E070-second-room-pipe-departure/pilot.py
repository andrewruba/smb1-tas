#!/usr/bin/env python3
"""Generate the fixed arrival-pipe departure and direct crossing histories."""
import argparse
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E070/generated/arrival-pipe.json"
BRANCH, EDIT_END, END = 15917, 15976, 16420
RUN, BOTH, LEFT, JUMP = "R.....B.", "RL....B.", ".L....B.", "R.....BA"
PATTERNS = {"run": None, "initial-both": None, "alternate-28": 15928,
            "alternate-30": 15930, "alternate-32": 15932}
LAUNCHES = range(15936, 15947)
HOLDS = (1, 5, 9, 13, 17, 23, 32)


def policy(name, launch=None, hold=None, prepare=False):
    pattern = PATTERNS[name]
    masks = {}
    for frame in range(BRANCH + 1, EDIT_END + 1):
        both = frame == BRANCH + 1 and name != "run"
        if pattern is not None and frame >= pattern:
            both = (frame - pattern) % 2 == 0
        masks[frame] = BOTH if both else RUN
    trial_id = name + "-walk"
    if launch is not None:
        trial_id = f"{name}-launch{launch}-hold{hold}-turn{int(prepare)}"
        if prepare:
            masks[launch - 1] = LEFT
        for frame in range(launch, EDIT_END + 1):
            masks[frame] = JUMP if frame < launch + hold else RUN
    edits = []
    for frame, buttons in masks.items():
        if not edits or edits[-1]["buttons"] != buttons:
            edits.append(dict(frame=frame, length=1, buttons=buttons))
        else:
            edits[-1]["length"] += 1
    return dict(id=trial_id, edits=edits)


def config():
    trials = [policy(name) for name in PATTERNS]
    trials.extend(policy(name, launch, hold, prepare)
                  for name, launch, hold, prepare in product(PATTERNS, LAUNCHES, HOLDS, (False, True)))
    assert len(trials) == 775
    castle = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3}
    live = {**castle, "0x000e": 8, "0x00b5": 1}
    milestones = [
        dict(id="low_floor", kind="diagnostic", start_frame=15926, end_frame=15976,
             when={**live, "0x006d": 7, "0x001d": 0, "0x00ce": 176}),
        dict(id="arrival_pipe_jump", kind="diagnostic", start_frame=15936, end_frame=15946,
             when={**live, "0x006d": 7, "0x001d": 1, "0x00ce": {"min": 139, "max": 140}},
             previous={"0x00ce": 144, "0x001d": 0}),
        dict(id="first_following_pipe", kind="diagnostic", start_frame=15955, end_frame=15985,
             when={**live, "0x006d": 7, "0x001d": 0, "0x00ce": 128,
                   "0x0086": {"min": 148, "max": 188}}),
        dict(id="raised_pipe_entry", kind="diagnostic", start_frame=16165, end_frame=16208,
             when={**castle, "0x000e": 3, "0x00ce": 64, "0x006d": 9,
                   "0x0750": 101, "0x0751": 12}),
        dict(id="fish_room_ready", kind="section", start_frame=16330, end_frame=END,
             when={**live, "0x006d": 12, "0x0750": 101, "0x0751": 12}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=15934, end_frame=15948),
                               dict(start_frame=15971, end_frame=15979)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[m["id"] for m in milestones],
                                   max_snapshots=(len(trials) + 1) * 30))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(config(), indent=2) + "\n"
    if args.check:
        assert OUT.read_text() == text
    else:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        with OUT.open("x") as stream:
            stream.write(text)
    print("775 fixed arrival-pipe policies")
