#!/usr/bin/env python3
"""Test an earlier 4-2 clip exit with different stock NES button masks."""

import argparse
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E122"
MOVIE = ROOT / "experiments/E121-four-two-opening-acceleration/candidates/earlier-clip-floor.fm2"
MOVIE_SHA = "dc5667f13f18da5fde78b7343f8b926324126cca06eba04f0979cbc6248dfdb9"
BRANCH, END = 6796, 6819
N, B, LB, RB, LRB = "........", "......B.", ".L....B.", "R.....B.", "RL....B."
PREPS = {"b": B, "neutral": N, "left": LB, "right": RB, "both": LRB}
LAUNCH = {"neutral": B, "left": LB, "right": RB, "both": LRB}
FAMILIES = {"early": (6797, 6798), "later": (6799,)}
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2, "0x000e": 8, "0x00b5": 1}
WITNESS = "j6798-both-a-neutral-h1-c0"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def spans(pads):
    edits = []
    for _, group in groupby(enumerate(sorted(pads)), key=lambda item: (item[1] - item[0], pads[item[1]])):
        frames = [f for _, f in group]
        edits.append(dict(frame=frames[0], length=len(frames), buttons=pads[frames[0]]))
    return edits


def config(family):
    trials = []
    for launch in FAMILIES[family]:
        pending = product(PREPS, repeat=launch - (BRANCH + 1))
        for prep, direction, hold, coast in product(pending, LAUNCH, range(1, 4), range(3)):
            pads = dict(enumerate((PREPS[name] for name in prep), BRANCH + 1))
            pads[launch] = LAUNCH[direction]
            pads.update(dict.fromkeys(range(launch + 1, launch + 1 + coast), B))
            pads.update(dict.fromkeys(range(launch + 1 + coast, END + 1), RB))
            for frame in range(launch, launch + hold):
                pads[frame] = pads[frame][:-1] + "A"
            prefix = "-".join(prep) or "direct"
            trials.append(dict(id=f"j{launch}-{prefix}-a-{direction}-h{hold}-c{coast}", edits=spans(pads)))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials}) == (216 if family == "early" else 900)
    events = (("held-camera", 6809, 6817,
               {**ROOM, "0x071a": 1, "0x071c": 105, "0x0785": {"min": 1, "max": 16},
                "0x006d": 1, "0x0086": {"min": 237, "max": 245}}),
              ("running-floor", 6811, END, {**ROOM, "0x001d": 0, "0x00ce": 112,
                                             "0x0057": {"min": 25, "max": 40}}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind="diagnostic", start_frame=lo, end_frame=hi, when=when)
                            for name, lo, hi, when in events], references={}, continuations=[],
                trace_windows=[dict(start_frame=BRANCH, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", choices=FAMILIES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA
    job = config(args.family)
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            cfg = Path(temp) / "scout.json"
            cfg.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(cfg), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = OUT / f"{args.family}.json"
    with cfg.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([*command, "--config", str(cfg), "--out", str(OUT / f"{args.family}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
