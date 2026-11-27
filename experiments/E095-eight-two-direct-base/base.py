#!/usr/bin/env python3
"""Test the 8-2 lower flagpole contact from the direct staircase route."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E095"
PARENT = ROOT / "local/experiments/E016/pace-phase-002/candidates/phase-p1-j12308-h4-straight.fm2"
PARENT_SHA = "4e66f72839644889e6c13a2e66e63005258f346f535c9870547b06167f6e1ff1"
START, END = 12309, 12378
GROUPS = {"low": range(26), "high": range(26, 52)}
PADS = {"neutral": "........", "left": ".L......", "right": "R.......", "both": "RL......"}
ROOM = {"0x075f": 7, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 1,
        "0x006d": 13, "0x00b5": 1}
NORMAL = {**ROOM, "0x000e": 8}


def configuration(parent, group):
    trials = []
    for coast, first, floor, jump in product(
        GROUPS[group], ("neutral", "left", "both"), ("neutral", "right", "both"), PADS
    ):
        pads = {frame: "." + parent[frame - 1][1:] for frame in range(12310, 12310 + coast)}
        pads.update(dict.fromkeys(range(12363, END + 1), PADS["neutral"]))
        pads[12363] = PADS[first]
        pads[12365] = PADS[floor]
        pads[12366] = PADS[jump][:-1] + "A"
        edits = [dict(frame=frame, length=1, buttons=pad) for frame, pad in sorted(pads.items())
                 if parent[frame - 1] != pad]
        trials.append(dict(id=f"c{coast}-{first}-{floor}-{jump}", edits=edits))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials}) == 936
    events = {
        "base_floor": {**NORMAL, "0x001d": 0, "0x00ce": 176, "0x0086": {"min": 118, "max": 121}},
        "high_cache_floor": {**NORMAL, "0x001d": 0, "0x00ce": 176,
                             "0x0086": {"min": 118, "max": 121}, "0x0700": {"min": 25, "max": 40}},
        "flag": {**ROOM, "0x000e": {"min": 4, "max": 5}, "0x001d": 3},
        "low_flag": {**ROOM, "0x000e": 5, "0x001d": 3, "0x00ce": {"min": 162, "max": 167}},
        "conversion": {**ROOM, "0x000e": 5, "0x0746": 2},
    }
    return dict(schema_version=2, branch_frame=START, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind="diagnostic", start_frame=12362, end_frame=END,
                                 when=conditions) for name, conditions in events.items()],
                trace_windows=[dict(start_frame=12361, end_frame=12369)],
                references={}, continuations=[], limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=START + (len(trials) + 2) * (END - START)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=GROUPS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raw = PARENT.read_bytes()
    assert sha256(raw).hexdigest() == PARENT_SHA
    pads = [line.split("|")[2] for line in raw.decode().splitlines() if line.startswith("|")]
    job = configuration(pads, args.group)
    print(args.group, job["limits"], flush=True)
    if not args.check:
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / f"base-{args.group}.json"
        with path.open("x") as output:
            output.write(json.dumps(job, indent=2) + "\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT),
                        "--config", str(path), "--out", str(OUT / f"base-{args.group}-001")],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
