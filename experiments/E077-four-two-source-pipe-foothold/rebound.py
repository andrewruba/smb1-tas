#!/usr/bin/env python3
"""Generate source-pipe lower-lip rebounds for the three E071 approaches."""

from itertools import groupby, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E077/generated/rebound.json"
BRANCH, END = 7145, 7175
RUN, COAST, LEFT, BOTH = "R.....B.", "......B.", ".L....B.", "RL....B."
PREPARATIONS = {"coast": (COAST, COAST), "left": (LEFT, COAST),
                "both": (BOTH, COAST), "holdleft": (LEFT, LEFT)}
REBOUNDS = {"right": RUN, "both": BOTH, "left": LEFT}
TAILS = {"right": RUN, "coast": COAST}
PLAY = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
        "0x074e": 2, "0x00b5": 1, "0x006d": 5}
LIVE_WARP = {**PLAY, "0x0750": 47, "0x0751": 0}


def grouped(masks):
    edits = []
    frame = BRANCH + 1
    for buttons, group in groupby(masks):
        length = len(list(group))
        edits.append(dict(frame=frame, length=length, buttons=buttons))
        frame += length
    return edits


def config():
    trials = []
    for takeoff in range(BRANCH + 1, 7154):
        count = takeoff - BRANCH - 1
        names = ("coast",) if not count else tuple(PREPARATIONS)
        for prep, direction, hold, tail in product(names, REBOUNDS, (1, 4, 7), TAILS):
            first, rest = PREPARATIONS[prep]
            masks = ([first] + [rest] * (count - 1)) if count else []
            masks.extend([REBOUNDS[direction][:-1] + "A"] * hold)
            masks.extend([TAILS[tail]] * (END - BRANCH - len(masks)))
            name = f"j{takeoff}-{prep}-{direction}-h{hold}-{tail}"
            trials.append(dict(id=name, edits=grouped(masks)))
    assert len(trials) == 522
    events = [
        dict(id="rebound", kind="diagnostic", start_frame=7146, end_frame=7156,
             when={**LIVE_WARP, "0x001d": 1, "0x009f": {"min": 250, "max": 255}},
             previous={"0x001d": 0}),
        dict(id="inside_body", kind="diagnostic", start_frame=7146, end_frame=END,
             when={**LIVE_WARP, "0x0086": {"min": 60, "max": 75}, "0x00ce": 144, "0x001d": 0}),
        dict(id="correct_mouth", kind="diagnostic", start_frame=7146, end_frame=END,
             when={**LIVE_WARP, "0x0086": {"min": 68, "max": 76}, "0x00ce": 128, "0x001d": 0,
                   "0x071a": 4, "0x071c": {"min": 175, "max": 192}}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=BRANCH + 1, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in events],
                                   max_snapshots=(len(trials) + 1) * 20))


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("x") as output:
        output.write(json.dumps(config(), indent=2) + "\n")
    print("522 trials per source-pipe seed")
