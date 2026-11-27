#!/usr/bin/env python3
"""Continue two measured pipe-top supports through return and water entry."""
import argparse
from itertools import product
import json
from pathlib import Path

from generate import ROOT, segment

END = 16755
RIGHT = "R.....B."
LEFT = ".L....B."
DOWN = "..D....."
CONTROL = {
    "0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x000e": 8,
}
WATER_DEST = {"0x0750": 2, "0x0751": 0}
RUN = ROOT / "local/experiments/E066"


def edits_for(branch, first, hold, brake, ret, flip_before_first):
    final = 16555
    buttons = {f: RIGHT if f < brake else LEFT for f in range(branch+1, final+1)}
    if flip_before_first:
        buttons[first-1] = LEFT
    if hold:
        for frame in range(first, first+hold):
            buttons[frame] = buttons[frame][:-1] + "A"
    if ret:
        buttons[ret-1] = "R......."
        for frame in range(ret, ret+6):
            buttons[frame] = LEFT[:-1] + "A"
    for frame in range(16545, final+1):
        buttons[frame] = DOWN
    out = []
    start = branch+1
    for frame in range(start+1, final+1):
        if buttons[frame] != buttons[start]:
            out.append(segment(start, frame-1, buttons[start]))
            start = frame
    out.append(segment(start, final, buttons[start]))
    return out


def config(parent):
    if parent == "early":
        branch = 16472
        launches = ((16473, False), (16474, True), (16475, True))
        holds = (1, 5, 8, 16, 32)
        brakes = (16489, 16492, 16495, 16498, 16501)
    else:
        branch = 16488
        launches = ((16489, False),)
        holds = (0, 1, 6, 16, 32)
        brakes = (16489, 16492, 16495, 16498, 16501)
    trials = []
    for (start, flip), hold, brake, ret in product(
        launches, holds, brakes, (0, 16528, 16531, 16534, 16536)
    ):
        trials.append({
            "id": f"j{start}-h{hold}-l{brake}-r{ret}",
            "edits": edits_for(branch, start, hold, brake, ret, flip),
        })
    castle = {**CONTROL, **WATER_DEST, "0x074e": 3}
    marks = [
        {
            "id": "correct_destination", "kind": "diagnostic", "start_frame": 16500, "end_frame": 16545,
            "when": castle,
        },
        {
            "id": "loaded_floor_turn", "kind": "diagnostic", "start_frame": 16500, "end_frame": 16548,
            "when": {**castle, "0x00b5": 1, "0x00ce": 128, "0x001d": 0,
                     "0x0057": {"min": 216, "max": 255}},
        },
        {
            "id": "water_pipe_entry", "kind": "diagnostic", "start_frame": 16530, "end_frame": 16560,
            "when": {**castle, "0x000e": 3, "0x006d": 13, "0x0086": {"min": 68, "max": 76},
                     "0x00b5": 1, "0x00ce": 80},
            "previous": {"0x000e": 8},
        },
        {
            "id": "water_controls", "kind": "section", "start_frame": 16610, "end_frame": END,
            "when": {**CONTROL, **WATER_DEST, "0x074e": 0},
        },
    ]
    return {
        "schema_version": 3, "branch_frame": branch, "end_frame": END, "trials": trials,
        "milestones": marks, "references": {}, "continuations": [],
        "trace_windows": [{"start_frame": 16512, "end_frame": 16542}],
        "limits": {
            "max_episodes": len(trials)+1,
            "max_emulated_frames": branch+(len(trials)+2)*(END-branch),
        },
        "event_context": {
            "before_frames": 2, "after_frames": 2, "first_failure": False,
            "milestones": [entry["id"] for entry in marks],
            "max_snapshots": (len(trials)+1)*20,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for parent in ("early", "far"):
        job = config(parent)
        path = RUN / f"generated/{parent}-turn.json"
        text = json.dumps(job, indent=2) + "\n"
        if args.check:
            assert path.read_text() == text
        else:
            with path.open("x") as stream:
                stream.write(text)
        print(f"{parent}: {len(job['trials'])} fixed controller schedules")


if __name__ == "__main__":
    main()
