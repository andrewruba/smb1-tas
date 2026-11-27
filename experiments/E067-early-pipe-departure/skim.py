#!/usr/bin/env python3
"""Bracket the head-contact threshold with short original-controller holds."""
import argparse
from itertools import product
import json

from generate import BRANCH, ROOT, R, L

END = 16487
OUTPUT = ROOT / "local/experiments/E067/generated/skim.json"


def ideal_y(hold):
    """Running jump on Y96 under an uninterrupted row-Y32 solid ceiling."""
    y, remainder, velocity, velocity_fraction = 96, 0, -5, 0
    force = 40
    result = {}
    for step in range(1, 39):
        if velocity >= 0 or step > hold:
            force = 144
        carry, remainder = divmod(remainder+velocity_fraction, 256)
        y += velocity+carry
        carry, velocity_fraction = divmod(velocity_fraction+force, 256)
        velocity += carry
        if velocity >= 4 and velocity_fraction >= 128:
            velocity, velocity_fraction = 4, 0
        head = y+18
        if velocity < 0 and 36 <= head < 48:
            velocity = 1
        result[step] = y
    return result


def config():
    branches = []
    for start, hold, prep in product(range(16434, 16438), (13, 14, 15), (False, True)):
        run_before = start-1-int(prep)
        edits = [{"frame": BRANCH+1, "length": run_before-BRANCH, "buttons": R}]
        if prep:
            edits.append({"frame": start-1, "length": 1, "buttons": L})
        edits.extend([
            {"frame": start, "length": hold, "buttons": R[:-1]+"A"},
            {"frame": start+hold, "length": END-start-hold+1, "buttons": R},
        ])
        branches.append({"id": f"j{start}-h{hold}-p{int(prep)}", "edits": edits})
    control = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
               "0x074e": 3, "0x000e": 8, "0x00b5": 1}
    marks = [{
        "id": "top_support", "kind": "diagnostic", "start_frame": 16470, "end_frame": 16485,
        "when": {**control, "0x001d": 0, "0x00ce": 80, "0x006d": 13,
                 "0x0086": {"min": 52, "max": 92}},
    }]
    return {
        "schema_version": 3, "branch_frame": BRANCH, "end_frame": END, "trials": branches,
        "milestones": marks, "references": {}, "continuations": [],
        "trace_windows": [{"start_frame": 16450, "end_frame": END}],
        "limits": {"max_episodes": len(branches)+1,
                   "max_emulated_frames": BRANCH+(len(branches)+2)*(END-BRANCH)},
        "event_context": {"before_frames": 2, "after_frames": 2, "first_failure": True,
                          "milestones": ["top_support"], "max_snapshots": (len(branches)+1)*10},
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    assert [ideal_y(36)[f-16436] for f in range(16470,16473)] == [88,92,96]
    print("Predicted player Y on frame 16472 from jump 16437:",
          {hold: ideal_y(hold)[36] for hold in (12,13,14,15,16,36)})
    data = json.dumps(config(), indent=2)+"\n"
    if args.check:
        assert OUTPUT.read_text() == data
    else:
        with OUTPUT.open("x") as stream:
            stream.write(data)


if __name__ == "__main__":
    main()
