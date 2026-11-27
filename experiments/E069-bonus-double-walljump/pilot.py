#!/usr/bin/env python3
"""Generate the fixed first-fall wall contact screen."""
import argparse
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "local/experiments/E069/generated/first-fall.json"
BRANCH, END = 655, 800
RIGHT, LEFT, NEUTRAL, RUN, JUMP = ("R.......", ".L......", "........", "R.....B.", "R.....BA")
LAUNCHES = (672, 674, 678, 682, 686, 689)


def add(edits, frame, last, buttons):
    if frame <= last:
        edits.append(dict(frame=frame, length=last - frame + 1, buttons=buttons))


def trial(right, neutral, launch=None, hold=None):
    last_right = BRANCH + right
    last_neutral = last_right + neutral
    edits = []
    add(edits, BRANCH + 1, last_right, RIGHT)
    add(edits, last_right + 1, last_neutral, NEUTRAL)
    add(edits, last_neutral + 1, END if launch is None else launch - 1, LEFT)
    name = f"right{right}-neutral{neutral}"
    if launch is not None:
        add(edits, launch, launch + hold - 1, JUMP)
        add(edits, launch + hold, END, RUN)
        name += f"-launch{launch}-hold{hold}"
    return dict(id=name, edits=edits)


def screening():
    prefixes = list(product(range(9), (0, 2, 4)))
    trials = [trial(right, neutral) for right, neutral in prefixes]
    trials.extend(trial(right, neutral, launch, hold)
                  for (right, neutral), launch, hold in product(prefixes, LAUNCHES, (3, 9, 18)))
    assert len(trials) == 513
    room = {"0x075f": 0, "0x075c": 0, "0x0770": 1, "0x0772": 3, "0x074e": 2,
            "0x0750": 165, "0x0751": 10, "0x006d": 0, "0x00b5": 1}
    normal_ground = {**room, "0x000e": 8, "0x001d": 0}
    milestones = [
        dict(id="descending_wall_support", kind="diagnostic", start_frame=660, end_frame=688,
             when={**normal_ground, "0x0086": {"min": 0, "max": 14},
                   "0x00ce": {"min": 64, "max": 160}}),
        dict(id="ledge_support", kind="diagnostic", start_frame=670, end_frame=756,
             when={**normal_ground, "0x0086": {"min": 52, "max": 172}, "0x00ce": 128}),
        dict(id="bottom_support", kind="diagnostic", start_frame=670, end_frame=756,
             when={**normal_ground, "0x00ce": 176}),
        dict(id="bonus_exit", kind="section", start_frame=725, end_frame=END,
             when={**room, "0x000e": 2, "0x00ce": 176}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=669, end_frame=688)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[m["id"] for m in milestones],
                                   max_snapshots=(len(trials) + 1) * 25))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = json.dumps(screening(), indent=2) + "\n"
    if args.check:
        assert OUT.read_text() == content
    else:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        with OUT.open("x") as stream:
            stream.write(content)
    print("513 first-fall wall-contact policies")
