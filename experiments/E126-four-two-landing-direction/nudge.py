#!/usr/bin/env python3
"""Test the last inward correction on the stock NES World 4-2 clip."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E126"
E122 = HERE.parent / "E122-four-two-facing-clip-exit"
sys.path.insert(0, str(E122))
from scout import B, LB, LRB, RB, ROOM, digest, spans  # noqa: E402


BRANCH, END = 6793, 6819
SEEDS = {
    "leading": "223b363be4c55106710ffeec2bab45afff6a33024615ebb2511b9e475b00011a",
    "phase3": "342e374c143dfa8c57dd7c23220b49261f54c5f84de87c5a64f53d03964cd50c",
    "wider": "04c0675cf256eea27f2bae0f416cf8427ef5d6005ffbdfe5186c6653a8d103bd",
}
PREP = {"n": B, "l": LB, "r": RB, "x": LRB}
DEPARTURES = {
    "early-neutral": ("......BA",),
    "early-right": ("R.....BA",),
    "early-coast": ("......BA", B),
    "facing": (LRB, "......BA"),
    "facing-coast": (LRB, "......BA", B),
    "facing-hold": (LRB, "......BA", "R.....BA"),
}


def config():
    trials = []
    for inputs, departure in product(product(PREP, repeat=3), DEPARTURES):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RB)
        pads.update(enumerate((PREP[key] for key in inputs), BRANCH + 1))
        pads.update(enumerate(DEPARTURES[departure], 6797))
        trials.append(dict(id=f"{''.join(inputs)}-{departure}", edits=spans(pads)))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials}) == 384
    poses = (("deep-floor", 6794, 6798, {**ROOM, "0x001d": 0, "0x00ce": 128}),
             ("camera-hold", 6807, 6818, {**ROOM, "0x0785": 1}),
             ("upper-floor", 6809, END, {**ROOM, "0x001d": 0, "0x00ce": 112,
                                         "0x0057": {"min": 20, "max": 40}}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in poses], references={}, continuations=[],
                trace_windows=[dict(start_frame=BRANCH, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    movie = E122 / "candidates" / f"{args.seed}-approach.fm2"
    assert digest(movie) == SEEDS[args.seed]
    job = config()
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie)]
    if args.check:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nudge.json"
            path.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{args.seed}.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / f"{args.seed}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
