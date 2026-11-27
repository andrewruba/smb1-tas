#!/usr/bin/env python3
"""Construct the fixed high departure and ceiling-contact test."""
import argparse
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRANCH, END = 16427, 16552
OUT = ROOT / "local/experiments/E067/generated/approach.json"
R = "R.....B."
L = ".L....B."


def compose(commands):
    begin = BRANCH+1
    edits = []
    for frame in range(begin+1, END+1):
        if commands[frame] != commands[begin]:
            edits.append({"frame": begin, "length": frame-begin, "buttons": commands[begin]})
            begin = frame
    edits.append({"frame": begin, "length": END-begin+1, "buttons": commands[begin]})
    return edits


def config():
    trials = []
    for takeoff, prepare, hold, brake in product(
        range(16429, 16438), (False, True), (12, 16, 20, 24, 28, 32, 36), range(16486, 16497, 2)
    ):
        commands = {f: R if f<brake else L for f in range(BRANCH+1, END+1)}
        if prepare:
            commands[takeoff-1] = L
        for f in range(takeoff, takeoff+hold):
            commands[f] = commands[f][:-1]+"A"
        trials.append({
            "id": f"j{takeoff}-p{int(prepare)}-h{hold}-l{brake}",
            "edits": compose(commands),
        })
    room = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3, "0x000e": 8}
    phase = {**room, "0x00b5": 1}
    destination = {**phase, "0x0750": 2, "0x0751": 0}
    events = [
        {"id": "head_contact_candidate", "kind": "diagnostic",
         "start_frame": 16438, "end_frame": 16477,
         "when": {**phase, "0x00ce": {"min": 14, "max": 29}, "0x009f": 1},
         "previous": {"0x009f": {"min": 128, "max": 255}}},
        {"id": "far_side_survival", "kind": "diagnostic", "start_frame": 16474, "end_frame": 16506,
         "when": {**phase, "0x006d": 13, "0x0086": {"min": 96, "max": 160}}},
        {"id": "loaded_ground_turn", "kind": "diagnostic", "start_frame": 16495, "end_frame": 16538,
         "when": {**destination, "0x00ce": 128, "0x001d": 0, "0x0057": {"min": 216, "max": 255},
                  "0x006d": 13, "0x0086": {"min": 115, "max": 160}}},
    ]
    return {
        "schema_version": 3, "branch_frame": BRANCH, "end_frame": END, "trials": trials,
        "milestones": events, "references": {}, "continuations": [],
        "trace_windows": [{"start_frame": 16504, "end_frame": 16517}],
        "limits": {"max_episodes": len(trials)+1,
                   "max_emulated_frames": BRANCH+(len(trials)+2)*(END-BRANCH)},
        "event_context": {"before_frames": 2, "after_frames": 2, "first_failure": True,
                          "milestones": [e["id"] for e in events], "max_snapshots": (len(trials)+1)*20},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    job = config()
    text = json.dumps(job, indent=2)+"\n"
    if args.check:
        assert OUT.read_text() == text
    else:
        OUT.parent.mkdir(exist_ok=True, parents=True)
        with OUT.open("x") as stream:
            stream.write(text)
    print(f"{len(job['trials'])} fixed controller histories")


if __name__ == "__main__":
    main()
