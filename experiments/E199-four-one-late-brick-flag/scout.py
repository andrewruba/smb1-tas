#!/usr/bin/env python3
"""Check stock NES 4-1 controller inputs at the late coin brick."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E199"
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_SHA256 = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
BRANCH, END = 5350, 5440
RB, RBA, L = "R.....B.", "R.....BA", ".L......"
AREA = {"0x075f": 3, "0x075c": 0, "0x0770": 1, "0x0772": 3, "0x074e": 1,
        "0x0750": 194, "0x0751": 6, "0x00b5": 1, "0x0754": 1}


def event(name, first, last, when):
    return dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)


def trial(name, pads, original):
    edited = [frame for frame in sorted(pads) if pads[frame] != original[frame - 1]]
    changes = []
    for _, group in groupby(enumerate(edited), key=lambda entry: (entry[1] - entry[0], pads[entry[1]])):
        frames = [frame for _, frame in group]
        changes.append(dict(frame=frames[0], length=len(frames), buttons=pads[frames[0]]))
    return dict(id=name, edits=changes)


def config(original):
    jumps = [(0, 0), *product(range(5351, 5367), (*range(1, 9), 10, 12))]
    trials = []
    for (launch, hold), prep in product(jumps, ("right", "left")):
        if prep == "left" and launch == 5351:
            continue
        pads = dict.fromkeys(range(5351, 5421), RB)
        if prep == "left":
            pads[5351] = L
        for frame in range(launch, launch + hold):
            pads[frame] = RBA
        trials.append(trial(f"jump{launch}-hold{hold}-{prep}", pads, original))

    active = {**AREA, "0x000e": 8}
    brick = {**active, "0x001d": 0, "0x00ce": 112, "0x006d": 13,
             "0x0086": {"min": 180, "max": 204}}
    floor = {**active, "0x001d": 0, "0x00ce": 176, "0x006d": 14,
             "0x0086": {"min": 0, "max": 10}}
    flag = {**AREA, "0x000e": 5, "0x001d": 3}
    milestones = [event("brick", 5378, 5410, brick), event("flag-floor", 5410, 5432, floor),
                  event("running-flag-floor", 5410, 5432, {**floor, "0x0700": {"min": 25, "max": 40}}),
                  event("direct-flag", 5410, END, flag),
                  event("low-direct-flag", 5410, END, {**flag, "0x070f": {"min": 165, "max": 167}})]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=5416, end_frame=5426)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_SHA256
    original = [line.split("|")[2] for line in MOVIE.read_text().splitlines() if line.startswith("|")]
    job = config(original)
    assert len(job["trials"]) == 312
    assert len({json.dumps(entry["edits"]) for entry in job["trials"]}) == len(job["trials"])
    if args.check:
        sys.path.insert(0, str(ROOT / "scripts"))
        from try_inputs_v2 import h, validate_config
        validate_config(job, h.read_movie(MOVIE)[3])
        print(job["limits"])
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "scout.json"
    with path.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "scout-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
