#!/usr/bin/env python3
"""Measure Mario's airborne Down input from each delayed first wall support."""

import argparse
from csv import DictReader
from itertools import product

from support import ACTIVE, BRANCH, MOVIE, MOVIE_SHA256, NEUTRAL, OUT, PLAY, RIGHT, digest, encode, plan, run


END = 16420
TRACE_SHA256 = "8c624120fd27531d5bf7f26bf08dbc13ca619d7e7ea347b1ea7b9ee6a5ac1912"
MILESTONES_SHA256 = "a00f73971de8272757f490080202f5c6db696f5b6adad4c8382d53a7264be47f"
RUN = "R.....B."
BOTH = "RL......"
DOWN = "..D....."
RUN_DOWN = "R.D...B."


def seed_trials():
    archive = OUT / "support-checked-001"
    trace, milestones = archive / "trace.csv", archive / "milestones.csv"
    assert digest(trace) == TRACE_SHA256 and digest(milestones) == MILESTONES_SHA256
    with trace.open() as stream:
        airborne = {r["episode_id"] for r in DictReader(stream)
                    if r["frame"] == "16163" and bytes.fromhex(r["ram_hex"])[0x1d] != 0}
    members = {}
    keys = "x_page x x_sub speed force cached_speed facing moving collision side_timer".split()
    with milestones.open() as stream:
        for row in DictReader(stream):
            if row["milestone_id"] == "late_running_support" and row["episode_id"] in airborne:
                value = tuple(int(row[key]) for key in keys)
                members.setdefault(value, row["episode_id"])
    prefixes = {trial["id"]: trial["edits"] for trial in plan()["trials"]}
    assert len(members) == 24
    return [(identifier, prefixes[identifier]) for _, identifier in sorted(members.items())]


def build(part):
    trials = []
    seeds = seed_trials()[8*part:8*(part+1)]
    first_masks = {"n": NEUTRAL, "r": RIGHT, "l": ".L......", "lr": BOTH}
    for (seed, edits), (label, initial), hold, recover, (entry, pulse) in product(
            seeds, first_masks.items(), (4, 5, 6), range(16166, 16170), (("d", DOWN), ("rbd", RUN_DOWN))):
        pads = dict.fromkeys(range(BRANCH + 1, 16186), NEUTRAL)
        for edit in edits:
            for frame in range(edit["frame"], min(edit["frame"]+edit["length"], 16165)):
                pads[frame] = edit["buttons"]
        for frame in range(recover, 16175):
            pads[frame] = RIGHT
        for frame in range(16175, 16180):
            pads[frame] = BOTH
        for frame in range(16180, 16183):
            pads[frame] = RUN
        pads[16165] = initial
        for frame in range(16165, 16165+hold):
            pads[frame] = pads[frame][:-1] + "A"
        pads[16183] = pulse
        pads[16184] = pads[16185] = DOWN
        name = f"{seed}-{label}a{hold}-r{recover}-{entry}"
        trials.append(dict(id=name, edits=list(encode(pads))))

    pipe = {**ACTIVE, "0x000e": 3, "0x00ce": 64, "0x0086": {"min": 132, "max": 140}}
    fish = {**PLAY, "0x000e": 8, "0x0750": 101, "0x0751": 12, "0x006d": 12}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id="pipe", kind="diagnostic", start_frame=16182, end_frame=16190, when=pipe),
                    dict(id="fish", kind="section", start_frame=16340, end_frame=END, when=fish)],
        trace_windows=[dict(start_frame=first, end_frame=last) for first,last in ((16163,16170),(16180,16185))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials)+1, max_emulated_frames=BRANCH+(len(trials)+2)*(END-BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", type=int, choices=(0,1,2))
    part = parser.parse_args().part
    assert digest(MOVIE) == MOVIE_SHA256
    run(f"landing-{part}", MOVIE, build(part))


if __name__ == "__main__":
    main()
