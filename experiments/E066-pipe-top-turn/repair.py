#!/usr/bin/env python3
"""Screen earlier floor snaps followed by a reconstructed return jump."""
import argparse
from itertools import product
import json

from generate import segment
from turn import CONTROL, DOWN, LEFT, RIGHT, RUN, WATER_DEST

BRANCH = 16480
END = 16762


def edits_for(plateau, brake, restart, hold, down):
    edits = []
    if plateau:
        edits.append(segment(16481, 16480+plateau, "......B."))
    edits.append(segment(16481+plateau, brake-1, RIGHT))
    edits.extend([
        segment(brake, restart-2, LEFT),
        segment(restart-1, restart-1, "R......."),
        segment(restart, restart+hold-1, LEFT[:-1]+"A"),
        segment(restart+hold, down-1, LEFT),
        segment(down, 16565, DOWN),
    ])
    return edits


def config():
    trials = []
    for plateau, brake, restart, hold, down in product(
        range(5), (16493, 16494, 16495), (16531, 16533, 16535, 16537, 16539, 16541),
        (6, 10, 13), (16546, 16553),
    ):
        if restart+hold >= down:
            continue
        trials.append({
            "id": f"c{plateau}-l{brake}-j{restart}-h{hold}-d{down}",
            "edits": edits_for(plateau, brake, restart, hold, down),
        })
    castle = {**CONTROL, **WATER_DEST, "0x074e": 3}
    milestones = [
        {"id": "loaded_turn", "kind": "diagnostic", "start_frame": 16500, "end_frame": 16535,
         "when": {**castle, "0x00b5": 1, "0x001d": 0, "0x00ce": 128, "0x0057": {"min": 216, "max": 255}}},
        {"id": "correct_pipe", "kind": "diagnostic", "start_frame": 16529, "end_frame": 16570,
         "when": {**castle, "0x000e": 3, "0x006d": 13, "0x0086": {"min": 68, "max": 76},
                  "0x00b5": 1, "0x00ce": 80}, "previous": {"0x000e": 8}},
        {"id": "correct_water", "kind": "section", "start_frame": 16650, "end_frame": END,
         "when": {**CONTROL, **WATER_DEST, "0x074e": 0}},
    ]
    return {
        "schema_version": 3, "branch_frame": BRANCH, "end_frame": END, "trials": trials,
        "milestones": milestones, "references": {}, "continuations": [],
        "trace_windows": [{"start_frame": 16508, "end_frame": 16537}],
        "limits": {"max_episodes": len(trials)+1,
                   "max_emulated_frames": BRANCH+(len(trials)+2)*(END-BRANCH)},
        "event_context": {"before_frames": 2, "after_frames": 2, "first_failure": False,
                          "milestones": [m["id"] for m in milestones],
                          "max_snapshots": (len(trials)+1)*15},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    job = config()
    path = RUN / "generated/return-refinement.json"
    text = json.dumps(job, indent=2)+"\n"
    if args.check:
        assert path.read_text() == text
    else:
        with path.open("x") as stream:
            stream.write(text)
    print(f"{len(job['trials'])} fixed histories")


if __name__ == "__main__":
    main()
