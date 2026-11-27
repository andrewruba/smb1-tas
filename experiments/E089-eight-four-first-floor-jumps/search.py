#!/usr/bin/env python3
"""Check Mario's first two jumps from the earliest second-room floor."""
import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E089"
PARENT = ROOT / "experiments/E088-second-room-startup-force/candidates/early-full-speed-floor.fm2"
PARENT_SHA256 = "063b90c61139958567b0a82cde878e46a807b6cb3f788028156dbdb0e23ebdd7"
BRANCH, END = 16012, 16072
RUN, JUMP = "R.....B.", "R.....BA"
PLAY = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3,
        "0x000e": 8, "0x00b5": 1}
GROUND = {**PLAY, "0x001d": 0, "0x006d": 8, "0x0057": {"min": 38, "max": 40}}


def press(frame, length, buttons):
    return dict(frame=frame, length=length, buttons=buttons)


def event(name, start, end, when, kind="diagnostic"):
    return dict(id=name, kind=kind, start_frame=start, end_frame=end, when=when)


def config(branch, end, trials, milestones, windows):
    return dict(
        schema_version=2, branch_frame=branch, end_frame=end, trials=trials,
        milestones=milestones, references={}, continuations=[],
        trace_windows=[dict(start_frame=first, end_frame=last) for first, last in windows],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=branch + (len(trials) + 2) * (end - branch)),
    )


def plan():
    preparations = [(16013, "immediate", None), (16014, "run", RUN),
                    (16014, "left", ".L....B."), (16014, "b", "......B.")]
    trials = []
    for (jump, label, prep), hold in product(preparations, range(1, 33)):
        edits = [press(16013, 1, prep)] if prep is not None else []
        edits += [press(jump, hold, JUMP), press(jump + hold, END - jump - hold + 1, RUN)]
        trials.append(dict(id=f"j{jump}-{label}-h{hold}", edits=edits))
    pipe = {**GROUND, "0x00ce": 144}
    milestones = [
        event("plant_pipe", 16032, 16054, {**pipe, "0x0086": {"min": 52, "max": 92}}),
        event("east_pipe", 16042, 16054, {**pipe, "0x0086": {"min": 80, "max": 92}}),
        event("after_plant_floor", 16043, END, {**GROUND, "0x00ce": 176,
                                              "0x0086": {"min": 96, "max": 152}}),
    ]
    return config(BRANCH, END, trials, milestones, ((16013, 16015), (16032, END)))


def run(batch, movie, job):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{batch}.json"
    with path.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(path), "--out", str(OUT / f"{batch}-001"),
                    "--timeout", "240"], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert sha256(PARENT.read_bytes()).hexdigest() == PARENT_SHA256
    job = plan()
    assert len(job["trials"]) == 128
    if args.check:
        print(job["limits"])
    else:
        run("first-jumps", PARENT, job)


if __name__ == "__main__":
    main()
