#!/usr/bin/env python3
"""Apply E105's optimistic camera and horizontal recurrence to E111."""

import argparse
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E105-eight-four-nearer-fish"))
from bound import DESTINATION_CAMERA, MOUTH_RIGHT, speed_options  # noqa: E402


DEADLINE, MAX_FRONTIER, MAX_TRANSITIONS = 16548, 525_000, 125_000_000
OPTIONS = {v: tuple(speed_options(v, True)) for v in range(-40, 41)}


def bound(pose):
    start_x = int(pose["x"] * 16)
    assert start_x == pose["x"] * 16 and pose["speed"] == 0
    frontier = {(start_x, 0): pose["camera"]}
    expanded, largest, first_load = 0, 1, None
    for frame in range(pose["frame"] + 1, DEADLINE + 1):
        following = {}
        for (x, velocity), camera in frontier.items():
            choices = OPTIONS[velocity]
            expanded += len(choices)
            for next_speed in choices:
                next_x = x + next_speed
                gain = max(0, next_x // 16 - x // 16)
                next_camera = min(DESTINATION_CAMERA, camera + gain)
                key = next_x, next_speed
                if next_camera > following.get(key, 0):
                    following[key] = next_camera
        frontier = following
        largest = max(largest, len(frontier))
        if largest > MAX_FRONTIER or expanded > MAX_TRANSITIONS:
            raise RuntimeError(f"Model limit reached on frame {frame}")
        if first_load is None and DESTINATION_CAMERA in frontier.values():
            first_load = frame
    left_edge = min(x for (x, _), camera in frontier.items() if camera == DESTINATION_CAMERA)
    return dict(start_frame=pose["frame"], start_x=pose["x"], start_camera=pose["camera"],
                deadline=DEADLINE, first_possible_camera_load=first_load,
                min_loaded_x=left_edge / 16, mouth_right=MOUTH_RIGHT / 16,
                deficit=(left_edge - MOUTH_RIGHT) / 16,
                transitions=expanded, largest_frontier=largest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=("early", "next", "late"))
    args = parser.parse_args()
    facts = json.loads((HERE / "evidence.json").read_text())
    group = "late" if args.seed == "late" else "early"
    print(json.dumps(bound(facts["scout"][group]["seeds"][args.seed]), indent=2))
