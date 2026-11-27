#!/usr/bin/env python3
"""Test early next-pipe departures and a single crossing of the lower Piranha."""
import argparse
from itertools import groupby, product
import json
import subprocess
import sys

from search import HERE, OUT, PARENT, PINS, PLAY, ROOT, milestone, sha


RUN = "R.....B."
JUMP = "R.....BA"
EARLY = HERE / "candidates/early-next-pipe-takeoff.fm2"
EARLY_SHA = "71f003ee94ee2e84b2fdafde9d17c977f282f258ef0ca1737dbfb9f7098092d7"
FLOOR = HERE / "candidates/early-full-speed-floor.fm2"
FLOOR_SHA = "063b90c61139958567b0a82cde878e46a807b6cb3f788028156dbdb0e23ebdd7"


def edit(branch, end, launches):
    pads = dict.fromkeys(range(branch + 1, end + 1), RUN)
    for launch, hold in launches:
        for frame in range(launch, min(launch + hold, end + 1)):
            pads[frame] = JUMP
    for mask, group in groupby(pads, key=pads.__getitem__):
        frames = list(group)
        yield dict(frame=frames[0], length=len(frames), buttons=mask)


def plan(branch, end, trials, milestones, windows):
    return dict(schema_version=2, branch_frame=branch, end_frame=end, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=first, end_frame=last) for first, last in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (end - branch)))


def early_plan():
    branch, end = 15971, 16035
    trials = [dict(id=f"j{jump}h{hold}", edits=list(edit(branch, end, ((jump, hold),))))
              for jump, hold in product(range(15972, 15979), range(1, 9))]
    floor = {**PLAY, "0x000e": 8, "0x001d": 0, "0x00b5": 1,
             "0x006d": 8, "0x00ce": 176, "0x0057": 40}
    return plan(branch, end, trials, [milestone("next_floor", 15995, end, floor)],
                ((15972, 15979), (16016, 16035)))


def plant_plan(branch, jumps, holds, followups):
    end = 16134
    trials = []
    for jump, hold, follow in product(jumps, holds, (0, *followups)):
        launches = [(jump, hold)]
        if follow:
            launches.append((follow, 32))
        trials.append(dict(id=f"j{jump}h{hold}-j{follow}", edits=list(edit(branch, end, launches))))
    live = {**PLAY, "0x000e": 8, "0x00b5": 1}
    ground = {**live, "0x001d": 0, "0x0057": 40}
    stage = [
        milestone("after_plant_floor", 16040, 16070, {**ground, "0x006d": 8, "0x00ce": 176,
                                                     "0x0086": {"min": 96, "max": 142}}),
        dict(milestone("ascending_stomp", 16064, 16088,
                       {**live, "0x000f": 1, "0x0016": 0, "0x009f": 252, "0x0709": 40}),
             previous={"0x0016": 14, "0x009f": {"min": 128, "max": 255}}),
        milestone("decorative_pipe", 16094, 16116, {**ground, "0x006d": 8, "0x00ce": 128,
                                                   "0x0086": {"min": 212, "max": 255}}),
        milestone("far_gap_floor", 16115, end, {**ground, "0x006d": 9, "0x00ce": 176,
                                                "0x0086": {"min": 32, "max": 46}}),
    ]
    return plan(branch, end, trials, stage, ((16060, 16072), (16097, 16104), (16131, 16134)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--early", action="store_true")
    mode.add_argument("--plant", action="store_true")
    mode.add_argument("--early-plant", action="store_true")
    args = parser.parse_args()
    assert sha(PARENT) == PINS[PARENT] and sha(EARLY) == EARLY_SHA
    if args.early:
        name, config, movie = "early-transfer", early_plan(), EARLY
        assert len(config["trials"]) == 56
    elif args.plant:
        name, movie = "plant-transfer", PARENT
        config = plant_plan(16025, range(16026, 16029), range(1, 17), range(16060, 16071))
        assert len(config["trials"]) == 576
    else:
        name, movie = "early-plant", FLOOR
        assert sha(movie) == FLOOR_SHA
        config = plant_plan(16014, range(16015, 16026), (1, 2, 3, 4, 5, 6, 8, 10, 12, 16),
                            range(16058, 16069, 2))
        assert len(config["trials"]) == 770
    assert len({json.dumps(trial["edits"]) for trial in config["trials"]}) == len(config["trials"])
    config_path = OUT / f"{name}.json"
    with config_path.open("x") as stream:
        stream.write(json.dumps(config, indent=2) + "\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(config_path), "--out", str(OUT / f"{name}-001"),
                    "--timeout", "240"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
