#!/usr/bin/env python3
"""Test the earlier one-frame skid and a bounded family of pipe returns."""
import argparse
from itertools import product
import json
from pathlib import Path

from generate import B, GENERATED, L, LR, RA, config, mask_edits

HERE = Path(__file__).resolve().parent
PARENT = HERE / "candidates/o4-setup0-turn3-r.fm2"


def skid_trials():
    rows = [line.split("|")[2] for line in PARENT.read_text().splitlines() if line.startswith("|")]
    assert [rows[f-1] for f in range(16489, 16493)] == [L, B, "R.....B.", B]
    coast = rows[16469:16488] + [B]
    assert all(mask in (B, "......BA") for mask in coast)
    common = mask_edits(["R"+mask[1:] for mask in coast] + [B]*3, 16470)
    trials = []
    for skip, prep, second, hold, down in product(
        (None, 16528, 16529, 16530), (False, True),
        range(16533, 16538), (5, 7, 9, 11, 13), range(16546, 16551)
    ):
        if second + hold > down or (skip is not None and skip+1 >= second-int(prep)):
            continue
        commands = [L] * (16560-16511+1)
        commands[0] = LR
        commands[1] = RA
        if skip is not None:
            for frame in (skip, skip+1):
                commands[frame-16511] = B
        if prep:
            commands[second-1-16511] = "R......."
        for frame in range(second, second+hold):
            commands[frame-16511] = ".L....BA"
        for frame in range(down, 16561):
            commands[frame-16511] = "..D....."
        trials.append(dict(id=f"c{skip or 0}-p{int(prep)}-j{second}-h{hold}-d{down}",
                           edits=common+mask_edits(commands, 16511)))
    return trials


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    trials = skid_trials()
    job = config(trials, 16469)
    carrying = dict(job["milestones"][1])
    carrying["when"] = {**carrying["when"], "0x0703":40}
    carrying["id"] = "running_recross"
    job["milestones"].append(carrying)
    job["event_context"]["milestones"].append(carrying["id"])
    job["event_context"]["max_snapshots"] = (len(trials)+1)*35
    job["trace_windows"] = [dict(start_frame=16508, end_frame=16515),
                             dict(start_frame=16534, end_frame=16550)]
    output = GENERATED / "skid-prefix.json"
    desired = json.dumps(job, indent=2)+"\n"
    if args.check:
        assert output.read_text() == desired
    else:
        with output.open("x") as stream:
            stream.write(desired)
    print(f"{len(trials)} changed histories")


if __name__ == "__main__":
    main()
