#!/usr/bin/env python3
"""Generate the bounded grounded re-cross and return family."""
import argparse
from itertools import product
import json

from generate import GENERATED, L, LR, R, config, mask_edits


def grounded_trials():
    trials = []
    for prep, pulse, jump, hold, down in product(
        (R, LR), (R, LR), (16527, 16529, 16531, 16533, 16535),
        (6, 10, 14), (16546, 16548, 16550, 16552, 16554)
    ):
        if jump + hold > down:
            continue
        commands = [L] * (16568-16513+1)
        for frame, buttons in [(16513, prep), (16514, pulse), (jump-1, "R.......")]:
            commands[frame-16513] = buttons
        for frame in range(jump, jump+hold):
            commands[frame-16513] = ".L....BA"
        for frame in range(down, 16569):
            commands[frame-16513] = "..D....."
        trial = f"p{prep[:2].replace('.', 'x')}-r{pulse[:2].replace('.', 'x')}-j{jump}-h{hold}-d{down}"
        trials.append(dict(id=trial, edits=mask_edits(commands, 16513)))
    return trials


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    trials = grounded_trials()
    job = config(trials, 16512)
    for milestone in job["milestones"]:
        milestone["start_frame"] = max(16513, milestone["start_frame"])
    copied = dict(job["milestones"][1])
    copied["when"] = {**copied["when"], "0x001d": 0, "0x00ce": 128, "0x00b5": 1}
    copied["id"] = "grounded_recross"
    job["milestones"].append(copied)
    job["event_context"]["milestones"].append(copied["id"])
    job["event_context"]["max_snapshots"] = (len(trials)+1)*35
    job["trace_windows"] = [dict(start_frame=16513, end_frame=16521),
                             dict(start_frame=16542, end_frame=16560)]
    output = GENERATED / "grounded.json"
    desired = json.dumps(job, indent=2)+"\n"
    if args.check:
        assert output.read_text() == desired
    else:
        with output.open("x") as stream:
            stream.write(desired)
    print(f"{len(trials)} changed histories")


if __name__ == "__main__":
    main()
