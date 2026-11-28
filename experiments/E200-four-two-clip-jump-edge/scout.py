#!/usr/bin/env python3
"""Generate fixed first-jump steering schedules at the 4-2 clip."""

import argparse
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E200"
PARENTS = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates"
SEEDS = {
    "wider": "04c0675cf256eea27f2bae0f416cf8427ef5d6005ffbdfe5186c6653a8d103bd",
    "phase3": "342e374c143dfa8c57dd7c23220b49261f54c5f84de87c5a64f53d03964cd50c",
}
START, END = 6796, 6820
LAUNCHES = range(6797, 6800)
DIRECTIONS = ("......B.", ".L....B.", "R.....B.", "RL....B.")
RIGHT = DIRECTIONS[2]
UPPER_SUPPORT = dict(id="upper-support", kind="diagnostic", start_frame=6806, end_frame=END,
                     when={"0x075f": 3, "0x075c": 1, "0x000e": 8, "0x001d": 0, "0x00ce": 112})


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def edits(pads):
    frame = START + 1
    for buttons, sequence in groupby(pads):
        length = sum(1 for _ in sequence)
        yield dict(frame=frame, length=length, buttons=buttons)
        frame += length


def config(launch):
    width = launch - START + 1
    trials = []
    for indices, hold in product(product(range(len(DIRECTIONS)), repeat=width), (1, 2, 3)):
        beginning = tuple(DIRECTIONS[index] for index in indices)
        segments = beginning + (RIGHT,) * (END - START - width)
        pads = [mask[:7] + "A" if launch <= frame < launch + hold else mask
                for frame, mask in enumerate(segments, START + 1)]
        name = "".join(str(index) for index in indices)
        trials.append(dict(id=f"input-{name}-a{hold}", edits=list(edits(pads))))
    assert len(trials) == 3 * (4 ** width)
    return dict(schema_version=2, branch_frame=START, end_frame=END, trials=trials, references={},
                continuations=[], milestones=[UPPER_SUPPORT],
                trace_windows=[dict(start_frame=START, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=START + (len(trials) + 2) * (END - START)))


def execute(seed, launch, check):
    parent = PARENTS / f"{seed}-approach.fm2"
    assert digest(parent) == SEEDS[seed]
    label = f"{seed}-{launch}"
    path = OUT / f"{label}.json"
    path.write_text(json.dumps(config(launch), indent=2) + "\n")
    mode = ["--check"] if check else ["--out", str(OUT / f"{label}-001")]
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(parent),
                    "--config", str(path), *mode], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="action", required=True)
    subcommands.add_parser("check")
    run = subcommands.add_parser("run")
    run.add_argument("seed", choices=SEEDS)
    run.add_argument("launch", type=int, choices=LAUNCHES)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.action == "check":
        for seed, launch in product(SEEDS, LAUNCHES):
            execute(seed, launch, True)
    else:
        execute(args.seed, args.launch, False)


if __name__ == "__main__":
    main()
