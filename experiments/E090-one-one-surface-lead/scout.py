#!/usr/bin/env python3
"""Test 1-1's surface acceleration and final stair jump with controller inputs."""
import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E090"
PARENT = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
BRANCH, END = 1048, 1293
RIGHT, NONE = "R.......", "........"
SHIFT_RIGHT = {1066: RIGHT, 1070: NONE}
SURFACE = {"stock": {}, "right": {1078: RIGHT}, "shift": SHIFT_RIGHT,
           "combined": {**SHIFT_RIGHT, 1078: RIGHT},
           "combined-force": {**SHIFT_RIGHT, 1078: RIGHT, 1082: RIGHT, 1083: RIGHT}}
ONE_ONE = {"0x075f": 0, "0x075c": 0, "0x0770": 1, "0x0772": 3, "0x074e": 1,
           "0x0750": 194, "0x0751": 0, "0x00b5": 1}


def event(name, start, end, when, kind="diagnostic"):
    return dict(id=name, kind=kind, start_frame=start, end_frame=end, when=when)


def config(branch, end, trials, events, windows=()):
    return dict(schema_version=2, branch_frame=branch, end_frame=end, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=first, end_frame=last) for first, last in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (end - branch)))


def movie_masks(movie):
    return [line.split("|")[2] for line in movie.read_text().splitlines() if line.startswith("|")]


def plan(parent):
    jumps = [(0, 0), *product(range(1230, 1236), range(1, 5))]
    trials = []
    for (surface, overrides), (start, hold), phase in product(SURFACE.items(), jumps, (0, 6)):
        pads = {**overrides, 1288: RIGHT}
        for frame in range(1230, 1240):
            old = parent[frame - 1]
            direction = "R" if 1234 <= frame < 1234 + phase else old[0]
            pads[frame] = direction + old[1:7] + ("A" if start <= frame < start + hold else ".")
        edits = [dict(frame=frame, length=1, buttons=mask) for frame, mask in sorted(pads.items())
                 if mask != parent[frame - 1]]
        trials.append(dict(id=f"{surface}-j{start}h{hold}-r{phase}", edits=edits))
    full_floor = {**ONE_ONE, "0x000e": 8, "0x001d": 0, "0x00ce": 176, "0x006d": 12,
                  "0x0086": {"min": 75, "max": 95}}
    events = [
        event("floor", 1276, END, full_floor),
        event("flag", 1270, END, {**ONE_ONE, "0x001d": 3, "0x000e": {"min": 4, "max": 5}}),
        event("direct_flag", 1270, END, {**ONE_ONE, "0x001d": 3, "0x000e": 5}),
    ]
    return config(BRANCH, END, trials, events, ((1069, 1073), (1081, 1082), (1175, 1177),
                                               (1230, 1233), (1278, 1293)))


def run(batch, movie, config):
    OUT.mkdir(parents=True, exist_ok=True)
    job = OUT / f"{batch}.json"
    with job.open("x") as stream:
        stream.write(json.dumps(config, indent=2) + "\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(job), "--out", str(OUT / f"{batch}-001"), "--timeout", "240"],
                   cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert sha256(PARENT.read_bytes()).hexdigest() == MOVIE_SHA
    job = plan(movie_masks(PARENT))
    assert len(job["trials"]) == 250
    assert all(row["edits"] for row in job["trials"])
    assert len({json.dumps(t["edits"]) for t in job["trials"]}) == 250
    if args.check:
        print(job["limits"])
    else:
        run("stair", PARENT, job)


if __name__ == "__main__":
    main()
