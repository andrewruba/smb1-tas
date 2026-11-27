#!/usr/bin/env python3
"""Construct the fixed outbound pipe-landing histories."""
import argparse
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "local/experiments/E066/generated/landing.json"
BRANCH = 16449
END = 16498
RIGHT_RUN = "R.....B."
COAST = "......B."


def segment(first, last, buttons):
    return {"frame": first, "length": last - first + 1, "buttons": buttons}


def config():
    trials = []
    for jump, hold, steer in product(range(16450, 16463), range(5, 16), ("run", "coast")):
        edits = []
        if jump > BRANCH + 1:
            edits.append(segment(BRANCH + 1, jump - 1, RIGHT_RUN))
        pad = RIGHT_RUN if steer == "run" else COAST
        edits.append(segment(jump, jump + hold - 1, pad[:-1] + "A"))
        edits.append(segment(jump + hold, END, pad))
        trials.append({"id": f"{steer}-j{jump}-h{hold}", "edits": edits})
    supported = {
        "0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
        "0x074e": 3, "0x000e": 8, "0x001d": 0, "0x00b5": 1, "0x00ce": 80,
        "0x006d": 13,
    }
    marks = []
    for name, left in (("outbound_top", 52), ("outbound_far_lip", 80)):
        marks.append({
            "id": name, "kind": "diagnostic", "start_frame": 16470, "end_frame": 16494,
            "when": {**supported, "0x0086": {"min": left, "max": 92}},
        })
    return {
        "schema_version": 3, "branch_frame": BRANCH, "end_frame": END, "trials": trials,
        "milestones": marks, "references": {}, "continuations": [],
        "trace_windows": [{"start_frame": 16468, "end_frame": 16498}],
        "watches": {"pipe_plant_id": "0x0018", "pipe_plant_y": "0x00d1"},
        "limits": {
            "max_episodes": len(trials)+1,
            "max_emulated_frames": BRANCH+(len(trials)+2)*(END-BRANCH),
        },
        "event_context": {
            "before_frames": 2, "after_frames": 2, "first_failure": False,
            "milestones": [entry["id"] for entry in marks], "max_snapshots": (len(trials)+1)*10,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    job = config()
    text = json.dumps(job, indent=2) + "\n"
    if args.check:
        assert OUTPUT.read_text() == text
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        with OUTPUT.open("x") as stream:
            stream.write(text)
    print(f"{len(job['trials'])} fixed changed histories")


if __name__ == "__main__":
    main()
