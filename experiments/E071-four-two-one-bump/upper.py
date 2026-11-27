#!/usr/bin/env python3
"""Define the fixed top-of-block departure over the 4-2 gap."""
import argparse
from itertools import product
import json

from pilot import ROOT

OUT = ROOT / "local/experiments/E071/generated/over-block.json"
BRANCH, END = 6936, 7045
RUN, JUMP = "R.....B.", "R.....BA"
FIRST = list(product(range(6937, 6941), (10, 12, 14, 16, 18, 20, 23, 28)))


def policy(takeoff, hold, second=None, second_hold=None):
    name = f"j{takeoff}-h{hold}"
    jumps = [range(takeoff, takeoff + hold)]
    if second is not None:
        name += f"-next{second}-hold{second_hold}"
        jumps.append(range(second, second + second_hold))
    edits = []
    for frame in range(BRANCH + 1, END + 1):
        buttons = JUMP if any(frame in window for window in jumps) else RUN
        if not edits or edits[-1]["buttons"] != buttons:
            edits.append(dict(frame=frame, length=1, buttons=buttons))
        else:
            edits[-1]["length"] += 1
    return dict(id=name, edits=edits)


def config():
    trials = [policy(takeoff, hold) for takeoff, hold in FIRST]
    trials.extend(policy(takeoff, hold, second, second_hold)
                  for (takeoff, hold), second, second_hold in
                  product(FIRST, range(6964, 6977, 2), (9, 18, 28))
                  if second > takeoff + hold)
    assert len(trials) == 680
    active = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2,
              "0x0750": 47, "0x0751": 0, "0x000e": 8, "0x00b5": 1}
    events = [
        dict(id="clear_west_edge", kind="diagnostic", start_frame=6949, end_frame=6957,
             when={**active, "0x006d": 3, "0x0086": {"min": 83, "max": 95},
                   "0x00ce": {"min": 0, "max": 119}, "0x0057": 40}),
        dict(id="top_of_coin_blocks", kind="diagnostic", start_frame=6959, end_frame=6977,
             when={**active, "0x006d": 3, "0x0086": {"min": 84, "max": 140},
                   "0x00ce": 112, "0x001d": 0, "0x0057": 40}),
        dict(id="jump_off_coin_blocks", kind="diagnostic", start_frame=6964, end_frame=6977,
             when={**active, "0x001d": 1, "0x00ce": 107, "0x0057": 40},
             previous={"0x001d": 0, "0x00ce": 112, "0x006d": 3,
                       "0x0086": {"min": 84, "max": 140}}),
        dict(id="far_floor", kind="diagnostic", start_frame=7003, end_frame=END,
             when={**active, "0x006d": 4, "0x0086": {"min": 0, "max": 95}, "0x001d": 0, "0x00ce": 176}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=6951, end_frame=6954),
                               dict(start_frame=6997, end_frame=7012),
                               dict(start_frame=7042, end_frame=7045)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[m["id"] for m in events],
                                   max_snapshots=(len(trials) + 1) * 25))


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
    print("680 fixed over-block histories")
