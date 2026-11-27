#!/usr/bin/env python3
"""Test fresh controller jumps from the observed earlier footholds."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
import subprocess
import sys

from search import A, LEFT, RIGHT, ROOM, ROOT, RUN, OUT, button_text, read_movie


SEEDS = {
    "shallow": (16166, "j16132-a31-run-t16164-left",
                "edbebbc14834677361b930bbf99d676eef3601ba99bcb832a102a34b5eaae365"),
    "middle": (16167, "j16132-a32-run-t16164-left",
               "10c5ed698311edf9e19b5d73894184534245d8bb91b5957ed48e5569c3f43850"),
    "deep": (16168, "j16133-a32-run-t16164-left",
             "d3ebafc8da21e0e4f0c503d630c063e31eea495107e3ea0027658c5f9dfeb761"),
    "force": (16166, "j16132-a31-coast-t16164-left",
              "0b09cd6b0ec1f4652bd5d82d2e82df55463f8ab2d2fbeab19ef9445663578688"),
}
HORIZON, DEADLINE, DOWN = 16420, 16183, 32
LR = LEFT | RIGHT


def config(movie, branch):
    original = tuple(row[1] for row in read_movie(movie)[3][branch:16185])
    seen = {original}
    trials = []
    for (wait, prep), first, hold, restart, pipe in product(
            ((0, 0), (1, LEFT), (1, LR), (1, RIGHT)), (0, LEFT, RIGHT, LR),
            (3, 4, 5, 6), (1, 3, 5, 7), (DOWN, DOWN | RUN)):
        takeoff = branch + 1 + wait
        pads = dict.fromkeys(range(branch + 1, 16186), 0)
        for frame in range(branch + 1, takeoff):
            pads[frame] = prep
        pads[takeoff] = first
        for frame in range(takeoff + restart, DEADLINE):
            pads[frame] = RUN
        for frame in range(takeoff, takeoff + hold):
            pads[frame] |= A
        pads.update({DEADLINE: pipe, 16184: DOWN, 16185: DOWN})
        history = tuple(pads.values())
        if history in seen:
            continue
        seen.add(history)
        edits = []
        for mask, group in groupby(pads, key=pads.__getitem__):
            frames = list(group)
            edits.append(dict(frame=frames[0], length=len(frames), buttons=button_text(mask)))
        label = f"w{wait}-p{prep}-a{first}-h{hold}-r{restart}-d{pipe}"
        trials.append(dict(id=label, edits=edits))
    return dict(
        schema_version=2, branch_frame=branch, end_frame=HORIZON, trials=trials,
        milestones=[
            dict(id="pipe", kind="diagnostic", start_frame=branch + 1, end_frame=16190,
                 when={**ROOM, "0x000e": 3, "0x00ce": 64}),
            dict(id="fish_room", kind="section", start_frame=16340, end_frame=HORIZON,
                 when={**ROOM, "0x006d": 12}),
        ],
        references={}, continuations=[],
        trace_windows=[dict(start_frame=branch + 1, end_frame=16185)],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=branch + (len(trials) + 2) * (HORIZON - branch)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS, nargs="?")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.check and args.seed is None:
        parser.error("Choose a scout movie")
    for seed in (args.seed,) if args.seed else SEEDS:
        branch, label, digest = SEEDS[seed]
        movie = OUT / "scout-001" / "candidates" / f"{label}.fm2"
        assert sha256(movie.read_bytes()).hexdigest() == digest
        job = config(movie, branch)
        print(seed, len(job["trials"]), job["limits"], flush=True)
        if args.check:
            continue
        output = OUT / f"follow-{seed}.json"
        with output.open("x") as stream:
            stream.write(json.dumps(job, indent=2) + "\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                        "--config", str(output), "--out", str(OUT / f"follow-{seed}-001"),
                        "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
