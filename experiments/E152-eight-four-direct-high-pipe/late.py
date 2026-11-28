#!/usr/bin/env python3
"""Test the last takeoff and shorter direct jumps in stock 8-4 room two."""

from itertools import product
import json
import subprocess
import sys

from transfer import B, BRANCH, END, LB, MOVIE, MOVIE_SHA256, OUT, RB, ROOT, digest, edits, event


def trial(name, jump, hold, preparation):
    pads = [RB] * (END - BRANCH)
    for frame, buttons in preparation.items():
        pads[frame - BRANCH - 1] = buttons
    for frame in range(jump, jump + hold):
        pads[frame - BRANCH - 1] = RB[:-1] + "A"
    return dict(id=name, edits=edits(pads, BRANCH))


def config():
    trials = []
    for first, length, jump, hold, (name, mask) in product(
            range(15975, 15987), (1, 2, 3), (15988, 15989), (30, 32, 34), (("b", B), ("left", LB))):
        if first + length > jump:
            continue
        preparation = dict.fromkeys(range(first, first + length), mask)
        trials.append(trial(f"late-{name}{first}n{length}-j{jump}-a{hold}", jump, hold, preparation))
    for jump, hold, prep in product(range(15985, 15989), range(16, 26), enumerate((RB, LB, B))):
        index, mask = prep
        trials.append(trial(f"short-j{jump}-a{hold}-p{index}", jump, hold, {jump - 1: mask}))
    plant = {"0x006d": 8, "0x001d": 0, "0x00ce": 144}
    events = [
        event("late-running-takeoff", 15988, 15989,
              {"0x001d": 1, "0x00ce": 123, "0x0057": {"min": 25, "max": 40}}),
        event("plant-pipe-support", 16031, END, {**plant, "0x0086": {"min": 52, "max": 92}}),
        event("east-plant-support", 16039, END,
              {**plant, "0x0086": {"min": 80, "max": 92}, "0x0057": {"min": 25, "max": 40}}),
        event("survived", END, END, {"0x006d": 8}),
    ]
    windows = ((15985, 15992), (16033, 16053))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    path = OUT / "late.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "late-001"), "--timeout", "200"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
