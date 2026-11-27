#!/usr/bin/env python3
"""Try a re-cross with the running flag preserved through the initial jump."""
import argparse
from itertools import product
import json

from generate import B, GENERATED, L, LR, R, RA, config, mask_edits


def early_trials():
    trials = []
    for prep, first_hold, second, hold, down, coast in product(
        (R, LR), (1, 2), range(16531, 16538), (4, 6, 8, 10, 12), range(16545, 16550), (False, True)
    ):
        if second + hold > down or (coast and (second < 16535 or first_hold != 1)):
            continue
        commands = [L] * (16559-16512+1)
        commands[0] = prep
        commands[1:1+first_hold] = [RA] * first_hold
        if coast:
            for f in (16530, 16531):
                commands[f-16512] = B
        commands[second-1-16512] = "R......."
        for f in range(second, second+hold):
            commands[f-16512] = ".L....BA"
        for f in range(down, 16560):
            commands[f-16512] = "..D....."
        trial = f"p{'r' if prep == R else 'lr'}-a{first_hold}-j{second}-h{hold}-d{down}-c{int(coast)}"
        trials.append(dict(id=trial, edits=[dict(frame=16481, length=1, buttons=R)]
                           + mask_edits(commands, 16512)))
    return trials


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    trials = early_trials()
    job = config(trials, 16480)
    carrying = dict(job["milestones"][1])
    carrying["when"] = {**carrying["when"], "0x0703":40}
    carrying["id"] = "running_recross"
    job["milestones"].append(carrying)
    job["event_context"]["milestones"].append(carrying["id"])
    job["event_context"]["max_snapshots"] = (len(trials)+1)*35
    job["trace_windows"] = [dict(start_frame=16509, end_frame=16520)]
    output = GENERATED / "early-carry.json"
    desired = json.dumps(job, indent=2)+"\n"
    if args.check:
        assert output.read_text() == desired
    else:
        with output.open("x") as stream:
            stream.write(desired)
    print(f"{len(trials)} changed histories")


if __name__ == "__main__":
    main()
