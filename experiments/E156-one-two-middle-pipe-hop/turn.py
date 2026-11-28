#!/usr/bin/env python3
"""Try the westward hop from 1-2's camera-close middle pipe."""

import argparse
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E156"
CANDIDATES = ROOT / "experiments/E098-one-two-grounded-warp/candidates"
SEEDS = {
    "first": ("grounded-return.fm2", "3034ad7643d010ec768be46c59576c0323f6d01933e718a8e94603b9d5e4280b", 3705, 3708),
    "later": ("grounded-warp.fm2", "0d8c0756a764db1ae662aa108b95c98ad4e9ee94af702c8564df7c877aa25bcc", 3709, 3710),
}
END = 3745
RIGHT, LEFT, BOTH = "R.....B.", ".L....B.", "RL......"
PREP = ((RIGHT,), (LEFT,), (BOTH,), (BOTH, BOTH), (LEFT, BOTH), (BOTH, LEFT))
ROOM = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
        "0x006d": 11, "0x00b5": 1, "0x074e": 2}


def edits(pads, branch):
    start = branch + 1
    for buttons, block in groupby(pads):
        length = sum(1 for _ in block)
        yield dict(frame=start, length=length, buttons=buttons)
        start += length


def event(name, first, when):
    return dict(id=name, kind="diagnostic", start_frame=first, end_frame=END, when={**ROOM, **when})


def config(branch, start):
    trials = []
    for prep_start, (index, prep), hold in product(range(start, 3717), enumerate(PREP), (0, 1, 2, 3, 4, 5, 6, 8)):
        launch = prep_start + len(prep)
        pads = [RIGHT] * (prep_start - branch - 1) + list(prep)
        pads.extend(LEFT[:-1] + "A" if frame < launch + hold else LEFT for frame in range(launch, END + 1))
        trials.append(dict(id=f"t{prep_start}-p{index}-a{hold}", edits=list(edits(pads, branch))))
    assert len(trials) == (432 if branch == 3705 else 336)
    warp = {"0x06d6": 4, "0x071a": 11, "0x071c": 0}
    running_return = {**warp, "0x001d": 0, "0x00ce": 128, "0x0057": {"min": 216, "max": 255},
                      "0x0086": {"min": 92, "max": 124}}
    first = max(3709, branch + 1)
    events = [event("warp4", first, warp), event("west-support", first, running_return),
              event("west-running", first, {**running_return, "0x0057": {"min": 216, "max": 232}})]
    return dict(schema_version=2, branch_frame=branch, end_frame=END, trials=trials, milestones=events,
                references={}, continuations=[],
                trace_windows=[dict(start_frame=branch, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (END - branch)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    seed = parser.parse_args().seed
    name, digest, branch, start = SEEDS[seed]
    movie = CANDIDATES / name
    with movie.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == digest
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{seed}.json"
    with path.open("x") as stream:
        json.dump(config(branch, start), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(path), "--out", str(OUT / f"{seed}-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
