#!/usr/bin/env python3
"""Measure the pipe return from three observed Cheep Cheep bounces."""
import argparse
from itertools import product
import json

from contact import LEFT, ROOT, RUN, TURNING, grouped

OUT = ROOT / "local/experiments/E073/generated/fish-return.json"
BRANCH, END = 16504, 16755
MUTATION_END = 16562
COAST, DOWN = "......B.", "..D...B."


def config():
    trials = []
    jumps = [(None, 0)] + list(product((16530, 16531, 16532, 16533, 16534, 16536), (5, 8)))
    for (label, outgoing), brake, (return_jump, hold), down in product(
            (("run", RUN), ("coast", COAST)), range(16505, 16515), jumps, (None, 16548)):
        if down is not None and return_jump is not None and return_jump + hold > down:
            continue
        inputs = dict.fromkeys(range(BRANCH + 1, MUTATION_END + 1), LEFT)
        for frame in range(BRANCH + 1, brake):
            inputs[frame] = outgoing
        if return_jump is not None:
            inputs[return_jump - 1] = RUN
            for frame in range(return_jump, return_jump + hold):
                inputs[frame] = LEFT[:-1] + "A"
        if down is not None:
            for frame in range(down, MUTATION_END + 1):
                inputs[frame] = DOWN
        trials.append(dict(id=f"{label}-l{brake}-j{return_jump or 0}-h{hold}-d{down or 0}",
                           edits=grouped(inputs)))
    assert len(trials) == 520

    path = {**TURNING, "0x0750": 2, "0x0751": 0}
    events = [
        dict(id="loaded_leftward", kind="diagnostic", start_frame=16509, end_frame=16537,
             when={**path, "0x0057": {"min": 216, "max": 255}}),
        dict(id="landing_window", kind="diagnostic", start_frame=16534, end_frame=16562,
             when={**path, "0x006d": 13, "0x0086": {"min": 68, "max": 76},
                   "0x00ce": 80, "0x001d": 0}),
        dict(id="water_pipe", kind="diagnostic", start_frame=16534, end_frame=16562,
             when={**path, "0x000e": 3, "0x006d": 13, "0x0086": {"min": 68, "max": 76},
                   "0x00ce": 80}),
        dict(id="correct_water", kind="section", start_frame=16685, end_frame=END,
             when={**path, "0x074e": 0}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=16543, end_frame=16550)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in events],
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
    print("520 fixed post-bounce returns per branch movie")
