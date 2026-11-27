#!/usr/bin/env python3
"""Test short jumps near the east end of the 4-2 warp-room roof."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E094"
PARENT = ROOT / "experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2"
PARENT_SHA = "d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d"
START, END = 7616, 7670
RUN, LEFT, NONE = "R.....B.", ".L....B.", "........"
PREPARATIONS = {"run": RUN, "left": LEFT, "both": "RL......"}
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
        "0x074e": 1, "0x0750": 47, "0x0751": 0, "0x06d6": 6, "0x006d": 3,
        "0x00b5": 1}


def configuration(prep):
    trials = []
    for takeoff, hold, delay in product(range(7618, 7629), range(1, 4), range(17)):
        pads = dict.fromkeys(range(START + 1, takeoff), RUN)
        pads[takeoff - 1] = PREPARATIONS[prep]
        for frame in range(takeoff, END + 1):
            direction = LEFT if frame >= takeoff + delay else NONE
            pads[frame] = direction[:-1] + ("A" if frame < takeoff + hold else ".")
        edits = []
        for mask, group in groupby(pads, key=pads.__getitem__):
            frames = list(group)
            edits.append(dict(frame=frames[0], length=len(frames), buttons=mask))
        trials.append(dict(id=f"j{takeoff}-h{hold}-b{delay}", edits=edits))
    assert len(trials) == len({json.dumps(row["edits"]) for row in trials}) == 561
    diagnostics = {
        "under_left": {"0x001d": {"min": 1, "max": 2}, "0x00ce": {"min": 56, "max": 63},
                       "0x0086": {"min": 145, "max": 199}, "0x0057": {"min": 216, "max": 255}},
        "right_pipe": {"0x001d": 0, "0x00ce": 128, "0x0086": {"min": 148, "max": 191}},
        "lower": {"0x001d": 0, "0x00ce": {"min": 144, "max": 192}},
    }
    events = [dict(id=name, kind="diagnostic", start_frame=7630, end_frame=END,
                   when={**ROOM, **predicate}) for name, predicate in diagnostics.items()]
    return dict(schema_version=2, branch_frame=START, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=7635, end_frame=7647)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=START + (len(trials) + 2) * (END - START)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prep", choices=PREPARATIONS, nargs="?")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert sha256(PARENT.read_bytes()).hexdigest() == PARENT_SHA
    if not args.check and args.prep is None:
        parser.error("Choose the last grounded input for this gameplay batch")
    for prep in (args.prep,) if args.prep else PREPARATIONS:
        job = configuration(prep)
        print(prep, job["limits"], flush=True)
        if args.check:
            continue
        OUT.mkdir(parents=True, exist_ok=True)
        output = OUT / f"late-{prep}.json"
        with output.open("x") as stream:
            stream.write(json.dumps(job, indent=2) + "\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT),
                        "--config", str(output), "--out", str(OUT / f"late-{prep}-001")],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
