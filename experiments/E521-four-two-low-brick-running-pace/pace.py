#!/usr/bin/env python3
"""Compare exact dry movement before a low-brick running jump in NES 4-2."""

from functools import cache
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
E519 = HERE.parent / "E519-four-two-held-floor-hop"
FIRST = 6953
HEAD_X16 = 904 * 16
MAX_MOVES, MAX_STATES = 8_000_000, 120_000

sys.path.insert(0, str(E519))
from hop import carry, floor, window, controls
from takeoff import prior


@cache
def motion_options(grounded, state):
    distinct = {}
    for pad in window.choices(grounded).values():
        moved = prior.trajectory(grounded, False, state, pad)
        if moved[0] >= 0:
            distinct.setdefault(moved, pad)
    return tuple(distinct.items())


def advance(states, grounded, work):
    following = {}
    for state, (x16, history) in states.items():
        choices = motion_options(grounded, state)
        work += len(choices)
        if work > MAX_MOVES:
            return None, MAX_MOVES
        for after, pad in choices:
            x = x16 + after[0]
            if after not in following or x > following[after][0]:
                following[after] = x, history + bytes((pad,))
        if len(following) > MAX_STATES:
            return None, work
    return following, work


def check(info):
    for _, rows, _ in info.values():
        for f in range(FIRST, 6972):
            row = rows[f]
            assert carry.live(row) and (row[0xce], row[0x1d], row[0x490]) == (176, 0, 255)
            assert floor.tile(row, 896, 144) == 0xc0
            assert floor.tile(row, 896, 208) == 0x54
            if f == FIRST:
                assert row[0x785] == 1 and carry.camera(row) == 739
                continue
            x, state = window.motion(rows[f-1])
            after = prior.trajectory(True, False, state, row[0x6fc])
            assert (x+after[0], after) == window.motion(row)
            assert carry.camera(row) - carry.camera(rows[f-1]) == (x+after[0])//16-x//16


def exact(info):
    target = info["E512"][1]
    work, results, eligible = 0, {}, {}
    for name, (_, rows, _) in info.items():
        x, state = window.motion(rows[FIRST])
        ground = {state: (x, b"")}
        results[name] = {}
        for f in range(FIRST+1, 6969):
            if f >= 6965:
                air = {motion: pair for motion, pair in ground.items() if motion[2] >= 25}
                for _ in range(8):
                    air, work = advance(air, False, work)
                    if air is None:
                        return dict(complete=False, moves=work, summary=results), eligible
                movement, (end, history) = max(air.items(), key=lambda item: (item[1][0], item[0][0]))
                target_x = carry.x16(target[f+7])
                result = dict(frame=f+7, x16=end, gain_x16=end-target_x,
                              active_motion=len(air), motion=list(movement), pads=list(history))
                results[name][f] = result
                if end >= HEAD_X16 and end > target_x:
                    eligible.setdefault(name, {})[f] = result
            ground, work = advance(ground, True, work)
            if ground is None:
                return dict(complete=False, moves=work, summary=results), eligible
    return dict(complete=True, moves=work, summary=results), eligible


def run():
    info = controls()
    check(info)
    report, eligible = exact(info)
    return dict(floor=report, playback_eligible={parent: list(launches) for parent, launches in eligible.items()})


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
