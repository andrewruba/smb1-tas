#!/usr/bin/env python3
"""Vary conserved running force and the 4-2 roof run-off."""

import argparse
from hashlib import sha256
from itertools import product
import json
import subprocess
import sys

from late_hop import END, NONE, OUT, PARENT, PARENT_SHA, ROOM, ROOT, RUN


START = 7598
COAST, LEFT, BOTH = "......B.", ".L......", "RL......"
GROUPS = {"early": range(7621, 7625), "late": range(7625, 7629)}


def capped_phases(stop):
    states = {72: ()}
    for frame in range(START + 1, stop):
        following = {}
        for force, coasts in states.items():
            following.setdefault((force + 228) % 256, coasts)
            if force >= 208:
                following.setdefault(force - 208, (*coasts, frame))
        states = following
    return sorted(states.items())


def configuration(brakes):
    trials, seen = [], set()
    for brake in brakes:
        for (force, coasts), wait, pulse in product(capped_phases(brake), range(5, 11), (0, 7631, 7633, 7635)):
            pads = {frame: COAST if frame in coasts else RUN for frame in range(START + 1, brake)}
            pads[brake] = BOTH
            pads.update(dict.fromkeys(range(brake + 1, brake + wait), NONE))
            pads.update(dict.fromkeys(range(brake + wait, END + 1), LEFT))
            if pulse:
                pads[pulse] = BOTH
            schedule = tuple(sorted(pads.items()))
            if schedule in seen:
                continue
            seen.add(schedule)
            trials.append(dict(id=f'f{force}-b{brake}-w{wait}-p{pulse}', edits=[
                dict(frame=frame, length=1, buttons=pad) for frame, pad in schedule
            ]))
    ground = {**ROOM, "0x001d": 0}
    return dict(schema_version=2, branch_frame=START, end_frame=END, trials=trials,
                milestones=[
                    dict(id="left_clearance", kind="diagnostic", start_frame=7630, end_frame=END,
                         when={**ROOM, "0x00ce": {"min": 56, "max": 63},
                               "0x0086": {"min": 145, "max": 191}, "0x0057": {"min": 216, "max": 255}}),
                    dict(id="right_pipe", kind="diagnostic", start_frame=7638, end_frame=END,
                         when={**ground, "0x00ce": 128, "0x0086": {"min": 148, "max": 191}}),
                    dict(id="lower", kind="diagnostic", start_frame=7638, end_frame=END,
                         when={**ground, "0x00ce": {"min": 144, "max": 192}}),
                ], references={}, continuations=[], trace_windows=[
                    dict(start_frame=7620, end_frame=7627),
                    dict(start_frame=7631, end_frame=7647),
                ], limits=dict(max_episodes=len(trials) + 1,
                               max_emulated_frames=START + (len(trials) + 2) * (END - START)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=GROUPS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert sha256(PARENT.read_bytes()).hexdigest() == PARENT_SHA
    job = configuration(GROUPS[args.group])
    print(args.group, job["limits"], flush=True)
    if not args.check:
        OUT.mkdir(parents=True, exist_ok=True)
        output = OUT / f"no-hop-{args.group}.json"
        with output.open("x") as stream:
            stream.write(json.dumps(job, indent=2) + "\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT),
                        "--config", str(output), "--out", str(OUT / f"no-hop-{args.group}-001")],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
