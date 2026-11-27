#!/usr/bin/env python3
"""Test a lower approach to the 8-3 flag before the fireworks clock digit."""
import argparse
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E074/generated/lower-route.json"
BRANCH, END = 14414, 15300
EDIT_END = 14498
RUN, LEFT, BOTH = "R.....B.", ".L....B.", "RL....B."
NORMAL = {"0x075f": 7, "0x075c": 2, "0x0770": 1, "0x0772": 3, "0x074e": 1}
PLAY = {**NORMAL, "0x000e": 8, "0x00b5": 1}


def grouped(inputs):
    edits = []
    for frame, buttons in inputs.items():
        if not edits or edits[-1]["buttons"] != buttons:
            edits.append(dict(frame=frame, length=1, buttons=buttons))
        else:
            edits[-1]["length"] += 1
    return edits


def config():
    trials = [
        dict(id="lower-straight", edits=[dict(frame=BRANCH + 1, length=EDIT_END - BRANCH, buttons=RUN)])
    ]
    brakes = [("run", None, 0)]
    for frame, duration, label in product(range(14484, 14488), (1, 2), ("left", "both")):
        brakes.append((label, frame, duration))
    for takeoff, hold, (brake, start, duration) in product(range(14483, 14490),
                                                          (1, 2, 4, 8), brakes):
        inputs = dict.fromkeys(range(BRANCH + 1, EDIT_END + 1), RUN)
        if start is not None:
            for frame in range(start, start + duration):
                inputs[frame] = LEFT if brake == "left" else BOTH
        for frame in range(takeoff, takeoff + hold):
            inputs[frame] = inputs[frame][:-1] + "A"
        name = f"j{takeoff}-h{hold}-{brake}"
        if start is not None:
            name += f"{start}-hold{duration}"
        trials.append(dict(id=name, edits=grouped(inputs)))
    assert len(trials) == 477
    events = [
        dict(id="lower_floor", kind="diagnostic", start_frame=14448, end_frame=14483,
             when={**PLAY, "0x006d": 13, "0x0086": {"min": 4, "max": 100},
                   "0x00ce": 176, "0x001d": 0, "0x0057": 40}),
        dict(id="flag_contact", kind="diagnostic", start_frame=14484, end_frame=14510,
             when={**NORMAL, "0x000e": {"min": 4, "max": 5}, "0x001d": 3},
             previous={"0x000e": 8}),
        dict(id="clip_clock244", kind="diagnostic", start_frame=14484, end_frame=14511,
             when={**NORMAL, "0x000e": 5, "0x001d": 3, "0x00ce": {"min": 162, "max": 176},
                   "0x07f8": 2, "0x07f9": 4, "0x07fa": 4}),
        dict(id="star_timer_set", kind="diagnostic", start_frame=14800, end_frame=15010,
             when={**NORMAL, "0x000e": 5, "0x0746": 4},
             previous={"0x0746": 3}),
        dict(id="correct_8_4", kind="section", start_frame=15170, end_frame=END,
             when={"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
                   "0x000e": 8, "0x074e": 3, "0x006d": 0}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=14485, end_frame=14493)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in events],
                                   max_snapshots=(len(trials) + 1) * 30))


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
    print("477 fixed lower-route histories")
