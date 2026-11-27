#!/usr/bin/env python3
"""Compose one-bump 4-2 histories from the archived Maru route."""
import argparse
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E071/generated/under-block.json"
DONOR = ROOT / "local/reference/maru-rtarules-e063-neutral-p2.fm2"
BRANCH, DONOR_END, END = 6584, 6938, 7045
RUN, JUMP = "R.....B.", "R.....BA"


def input_rows():
    return [line.split("|")[2] for line in DONOR.read_text().splitlines()
            if line.startswith("|")]


def compress(masks):
    edits = []
    for frame, mask in enumerate(masks, BRANCH + 1):
        if not edits or mask != edits[-1]["buttons"]:
            edits.append(dict(frame=frame, length=1, buttons=mask))
        else:
            edits[-1]["length"] += 1
    return edits


def build():
    donor = input_rows()
    prefix = donor[BRANCH:DONOR_END]
    trials = [dict(id="transfer-two-bump-control", edits=compress(donor[BRANCH:END])),
              dict(id="under-block-no-jump",
                   edits=compress(prefix + [RUN] * (END - DONOR_END)))]
    for launch, hold in product(range(6968, 6980), (10, 13, 16, 19, 22, 25, 28, 32)):
        tail = [JUMP if launch <= frame < launch + hold else RUN
                for frame in range(DONOR_END + 1, END + 1)]
        trials.append(dict(id=f"under-block-j{launch}-h{hold}", edits=compress(prefix + tail)))
    assert len(trials) == 98
    main = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2,
            "0x0750": 47, "0x0751": 0, "0x000e": 8, "0x00b5": 1}
    ground = {**main, "0x001d": 0, "0x00ce": 176}
    events = [
        dict(id="under_block", kind="diagnostic", start_frame=6944, end_frame=6976,
             when={**ground, "0x006d": 3, "0x0086": {"min": 108, "max": 124}, "0x0057": 40}),
        dict(id="pit_lip_jump", kind="diagnostic", start_frame=6968, end_frame=6979,
             when={**main, "0x006d": 3, "0x001d": 1, "0x00ce": {"min": 171, "max": 172}},
             previous=ground),
        dict(id="far_floor_left", kind="diagnostic", start_frame=7003, end_frame=END,
             when={**ground, "0x006d": 3, "0x0086": {"min": 228, "max": 255}}),
        dict(id="far_floor_right", kind="diagnostic", start_frame=7003, end_frame=END,
             when={**ground, "0x006d": 4, "0x0086": {"min": 0, "max": 95}}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=6928, end_frame=6945),
                               dict(start_frame=6996, end_frame=END)],
                limits=dict(max_episodes=len(trials)+1,
                            max_emulated_frames=BRANCH+(len(trials)+2)*(END-BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[e["id"] for e in events],
                                   max_snapshots=(len(trials)+1)*25))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    payload = json.dumps(build(), indent=2) + "\n"
    if args.check:
        assert OUT.read_text() == payload
    else:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        with OUT.open("x") as stream:
            stream.write(payload)
    print("98 fixed histories")
