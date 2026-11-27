#!/usr/bin/env python3
"""Delay the first fish overlap until just after the ceiling contact."""
import argparse
from itertools import product
import json

from contact import BOTH, LEFT, ROOT, RUN, TURNING, grouped

OUT = ROOT / "local/experiments/E073/generated/fish-ceiling.json"
BRANCH, END = 16490, 16532


def config():
    trials = []
    for launch, hold, start, span, (label, brake) in product(
            (16491, 16492), (8, 12, 16), range(16493, 16497), (4, 6, 8, 10),
            (("left", LEFT), ("both", BOTH))):
        inputs = dict.fromkeys(range(BRANCH + 1, END + 1), RUN)
        for frame in range(start, start + span):
            inputs[frame] = brake
        for frame in range(launch, launch + hold):
            inputs[frame] = inputs[frame][:-1] + "A"
        trials.append(dict(
            id=f"j{launch}-h{hold}-{label}{start}-brake{span}", edits=grouped(inputs)))
    assert len(trials) == 192
    events = [
        dict(id="post_ceiling_descent", kind="diagnostic", start_frame=16500, end_frame=16508,
             when={**TURNING, "0x006d": 13, "0x0086": {"min": 105, "max": 139},
                   "0x00ce": {"min": 24, "max": 35}, "0x009f": {"min": 0, "max": 2}}),
        dict(id="fish_stomp", kind="diagnostic", start_frame=16500, end_frame=16513,
             when={**TURNING, "0x000f": 1, "0x0016": 20, "0x001e": 32, "0x009f": 253},
             previous={"0x000f": 1, "0x0016": 20, "0x001e": 0}),
        dict(id="water_destination", kind="diagnostic", start_frame=16504, end_frame=END,
             when={**TURNING, "0x0750": 2, "0x0751": 0}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=16497, end_frame=16515)],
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
    print("192 fixed post-ceiling contact histories")
