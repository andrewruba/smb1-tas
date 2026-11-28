#!/usr/bin/env python3
"""Bound the clean 1-1 bonus-room launch before touching the right shelf."""

from dataclasses import replace
from functools import cache
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E127-one-one-flag-contact-model"))
from screen import Horizontal, motion  # noqa: E402


@cache
def motion_at_origin(pose, pad):
    moved = motion(pose, pad)
    return replace(moved, x16=0), moved.x16


def advance(frontier, pads):
    following = {}
    for pose, position in frontier.items():
        for pad in pads:
            after, delta = motion_at_origin(pose, pad)
            prior = following.get(after)
            if prior is None or position + delta < prior:
                following[after] = position + delta
    return following


def envelope():
    """Grant free horizontal motion through floor arrival and preparation."""
    start = Horizontal(0, speed=0, force=0, cache=0, moving=0, state=2, running=0)
    frontier = {start: 24 * 16}
    for frame in range(656, 690):
        # Facing stays right in the air. Both directions move like Right.
        # The falling cached speed remains below 25, so B has no effect.
        frontier = advance(frontier, (0, 1, 2))
        if frame == 670:
            leftmost_670 = min(frontier.values()) / 16
    max_bottom_speed = max(pose.speed for pose in frontier)
    assert max_bottom_speed == 20 and leftmost_670 == 14.625
    frontier = {replace(pose, state=0): x for pose, x in frontier.items()}

    pads = tuple(pad | b for pad in range(16) for b in (0, 64))
    floor = {}
    for frame in range(690, 696):
        frontier = advance(frontier, pads)
        leftmost = min((x for pose, x in frontier.items() if pose.speed >= 25), default=None)
        floor[frame] = dict(states=len(frontier), first_running_x=None if leftmost is None else leftmost / 16)
    assert [result["first_running_x"] for result in floor.values()] == [None, None, None, 52, 50.625, 49.0625]
    return dict(leftmost_670=leftmost_670, max_bottom_speed=max_bottom_speed, clean_floor=floor)


if __name__ == "__main__":
    print(json.dumps(envelope(), indent=2))
