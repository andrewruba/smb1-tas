#!/usr/bin/env python3
"""Screen short hops from the stock NES 8-2 stair face."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E149-eight-two-inner-island-support"))
from island import digest, edits, event  # noqa: E402


OUT = ROOT / "local/experiments/E159"
MOVIE = ROOT / "experiments/E150-eight-two-upper-stair-entry/candidates/inward-foot.fm2"
SHA256 = "8a085b72ee00a6537d837c7c16173204e0f739c47784f01ed609895ef1dc620a"
BRANCH, END = 12360, 12400
NEUTRAL, RIGHT, LEFT = "........", "R.......", ".L......"


def trial(hold, pulse=0, length=0, brake=0):
    pads = []
    for frame in range(BRANCH + 1, END + 1):
        if frame == BRANCH + 1 or pulse + length <= frame < pulse + length + brake:
            mask = LEFT
        elif pulse <= frame < pulse + length:
            mask = RIGHT
        else:
            mask = NEUTRAL
        if frame <= BRANCH + hold:
            mask = mask[:-1] + "A"
        pads.append(mask)
    return dict(id=f"a{hold}-r{pulse}n{length}-l{brake}", edits=edits(pads, BRANCH))


def build():
    trials = [trial(hold) for hold in range(1, 11)]
    trials += [trial(hold, pulse, length, brake) for hold, pulse, length, brake in
               product(range(1, 11), range(12367, 12373), (1, 2, 3, 5, 8), (0, 2, 4))]
    assert len(trials) == 910
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[
                    event("inward-foot", BRANCH + 1, END,
                          {"0x00ce": {"min": 53, "max": 79}, "0x0086": {"min": 215, "max": 239},
                           "0x0057": 0, "0x0490": 253}),
                    event("left-probe-depth", BRANCH + 1, END,
                          {"0x00ce": {"min": 56, "max": 79}, "0x0086": {"min": 222, "max": 239}}),
                    event("inside-ground", BRANCH + 1, END,
                          {"0x00ce": 64, "0x001d": 0, "0x0086": {"min": 215, "max": 239}}),
                    event("top", BRANCH + 1, END, {"0x00ce": 48, "0x001d": 0}),
                ],
                trace_windows=[dict(start_frame=BRANCH, end_frame=END)],
                references={}, continuations=[],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    assert digest(MOVIE) == SHA256
    job = build()
    if parser.parse_args().check:
        print(f"{len(job['trials'])} changed schedules, {job['limits']}")
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / "hop.json"
        with path.open("x") as stream:
            json.dump(job, stream, indent=2)
            stream.write("\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                        "--config", str(path), "--out", str(OUT / "hop-001"), "--timeout", "210"],
                       cwd=ROOT, check=True)
