#!/usr/bin/env python3
"""Use grounded facing preparation before the far-lip ceiling approach."""
import argparse
from itertools import product
import json

from ceiling import BRANCH, END, config as previous_config
from contact import BOTH, LEFT, ROOT, RUN, grouped

OUT = ROOT / "local/experiments/E073/generated/fish-ceiling-prep.json"


def config():
    trials = []
    for hold, start, span, (label, brake) in product(
            (6, 7, 8, 10, 14), range(16493, 16497), (5, 7, 9, 11),
            (("left", LEFT), ("both", BOTH))):
        inputs = dict.fromkeys(range(BRANCH + 1, END + 1), RUN)
        inputs[16491] = LEFT
        for frame in range(start, start + span):
            inputs[frame] = brake
        for frame in range(16492, 16492 + hold):
            inputs[frame] = inputs[frame][:-1] + "A"
        trials.append(dict(id=f"j16492-h{hold}-{label}{start}-brake{span}",
                           edits=grouped(inputs)))
    assert len(trials) == 160
    original = previous_config()
    original.update(trials=trials, limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))
    original["event_context"]["max_snapshots"] = (len(trials) + 1) * 20
    return original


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
    print("160 fixed facing-prepared contact histories")
