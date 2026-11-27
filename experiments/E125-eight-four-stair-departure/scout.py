#!/usr/bin/env python3
"""Test intervening first jump timings on the stock NES 8-4 stairs."""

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
OUT = ROOT / "local/experiments/E125"
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
BRANCH, END = 15223, 15275
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x000e": 8,
        "0x074e": 3, "0x00b5": 1, "0x006d": 0}
RB, LB, LRB, B = "R.....B.", ".L....B.", "RL....B.", "......B."
PREP = {"plain": RB, "left": LB, "both": LRB, "coast": B}
PULSES = {"steady": (0, RB), "coast4": (4, B), "coast8": (8, B), "left6": (6, LB), "left10": (10, LB)}
STARTS = {"early": range(15226, 15233), "late": range(15233, 15240)}


def config(family):
    trials = []
    for launch, prep, hold, pulse in product(STARTS[family], PREP, (1, 2, 3), PULSES):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RB)
        pads[BRANCH + 1] = "RL......"
        pads[launch - 1] = PREP[prep]
        for frame in range(launch, launch + hold):
            pads[frame] = "R.....BA"
        offset, mask = PULSES[pulse]
        if offset:
            pads[launch + offset] = mask
        edits = []
        for buttons, group in groupby(pads, key=pads.__getitem__):
            frames = list(group)
            edits.append(dict(frame=frames[0], length=len(frames), buttons=buttons))
        trials.append(dict(id=f"j{launch}-{prep}-a{hold}-{pulse}", edits=edits))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials}) == 420
    gates = (("middle-floor", 15239, END, {**ROOM, "0x001d": 0, "0x00ce": 96}),
             ("lower-floor", 15239, END, {**ROOM, "0x001d": 0, "0x00ce": 112}),
             ("running-cap", 15244, END, {**ROOM, "0x0057": 40}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in gates], references={}, continuations=[],
                trace_windows=[dict(start_frame=BRANCH, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", choices=STARTS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    with MOVIE.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == MOVIE_SHA
    job = config(args.family)
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    if args.check:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scout.json"
            path.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{args.family}.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / f"{args.family}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
