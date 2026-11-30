#!/usr/bin/env python3
"""Bound ordinary dry relands from the measured 4-2 Y48 stair support."""

from collections import defaultdict
from functools import cache
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
sys.path.insert(0, str(EXPERIMENTS / "E347-four-two-stair-inner-probe"))
import stair


PIXEL = 16
FIRST = 7560
WEST, RIGHT_PROBE, INNER = 704 * PIXEL, 755 * PIXEL, 766 * PIXEL
MAX_RAW, ARC_LIMIT, TAIL_LIMIT, TAIL_COUNT, PASS_LIMIT = 40, 64, 100, 11, 16
EAST = INNER + TAIL_LIMIT * (MAX_RAW + PIXEL)
DOMAIN = (1 << (EAST - WEST)) - 1
DRY_JUMPS = (("standing", -4, 32, 112), ("walking", -4, 30, 96), ("running", -5, 40, 144))


def control():
    stairs = stair.stairs
    terrain = stairs.setup_terrain()
    movie = EXPERIMENTS / "E252-four-two-shallow-stair-rebound/candidates/descent-top.fm2"
    archive = ROOT / "local/experiments/E252/descent-top-fceux"
    rows, digest = stairs.pinned(archive, movie, 7554, 7562)
    for frame in range(7555, 7563):
        actual = stairs.pose(rows[frame])
        previous = stairs.pose(rows[frame - 1])
        assert stairs.wall.step(previous, rows[frame][0x6FC]) == actual, frame
    pose = stairs.pose(rows[FIRST])
    assert (pose.x / PIXEL, pose.y, pose.state, pose.motion[0]) == (759.375, 48, 0, 0)
    return pose.x, dict(frame=FIRST, x=pose.x / PIXEL, y=pose.y, raw=pose.motion[0],
                        checked_updates=8, trace_sha256=digest, terrain_sha256=terrain)


def arc(speed, rise, fall, held):
    y, force, fraction = 48, 0, 0
    for step in range(1, TAIL_LIMIT + 1):
        gravity = rise if speed < 0 and step <= held else fall
        carry, fraction = divmod(fraction + force, 256)
        y += speed + carry
        carry, force = divmod(force + gravity, 256)
        speed += carry
        if speed >= 4 and force >= 128:
            speed, force = 4, 0
        yield y, speed
        if y >= 207:
            break


@cache
def movement(previous):
    values = set(range(max(-MAX_RAW, previous - 2), min(MAX_RAW, previous + 2) + 1))
    if abs(previous) >= 24:
        values.add(24 if previous > 0 else -24)
    if abs(previous) < 11:
        values.update(range(-2, 3))
    return tuple(sorted(values))


def shift(positions, raw):
    return ((positions << raw) & DOMAIN) if raw >= 0 else (positions >> -raw)


def beyond(positions):
    return WEST + positions.bit_length() - 1


@cache
def geometry(y, falling):
    masks = defaultdict(int)
    for x in range(WEST, EAST, PIXEL):
        surface, support_y, side = stair.probes(x // PIXEL, y, falling)
        masks[surface, support_y, side] |= ((1 << PIXEL) - 1) << (x - WEST)
    return dict(masks)


def launch_positions(limit):
    positions = 0
    for (_, support_y, _), mask in geometry(48, True).items():
        if support_y == 48:
            positions |= mask
    positions &= (1 << (limit - WEST + 1)) - 1
    unblocked = positions & ((1 << (RIGHT_PROBE - WEST)) - 1)
    return {raw: positions if raw <= 0 else unblocked for raw in range(-MAX_RAW, MAX_RAW + 1)}


def evaluate(limit):
    grounded = launch_positions(limit)
    best_support, best_deep = None, None
    updates = moves = 0
    tails, unfinished = [], []
    for name, initial, rise, fall in DRY_JUMPS:
        for held in range(1, 33):
            active = grounded
            for update, (y, speed) in enumerate(arc(initial, rise, fall, held), 1):
                updates += 1
                incoming = defaultdict(int)
                for previous, positions in active.items():
                    for raw in movement(previous):
                        moves += positions.bit_count()
                        incoming[raw] |= positions
                next_positions = defaultdict(int)
                for raw, positions in incoming.items():
                    moved = shift(positions, raw)
                    for (surface, support_y, side), mask in geometry(y, speed >= 0).items():
                        before = moved & mask
                        if not before or surface == "head":
                            continue
                        sample = (name, held, update, y, raw)
                        if side == 2 and support_y is not None and support_y >= 48 and beyond(before) >= INNER:
                            return dict(hit=(*sample, beyond(before) / PIXEL), moves=moves, updates=updates)
                        if surface == "deep":
                            after = shift(before, -PIXEL if raw > 0 else PIXEL)
                            if raw == 0:
                                after |= shift(before, -PIXEL)
                            if after and 37 <= y <= 47 and (best_deep is None or beyond(after) > best_deep[0]):
                                best_deep = beyond(after), sample
                            next_positions[0] |= after
                            continue
                        stopped = (side == 1 and raw >= 0) or (side == 2 and raw <= 0)
                        after = shift(before, -PIXEL if side == 1 else PIXEL) if stopped else before
                        if surface != "support":
                            if y < 207:
                                next_positions[0 if stopped else raw] |= after
                        elif after and support_y == 48 and (best_support is None or beyond(after) > best_support[0]):
                            best_support = beyond(after), sample
                active = {raw: positions for raw, positions in next_positions.items() if positions}
                if not active:
                    break
                if update == ARC_LIMIT:
                    if len(tails) == TAIL_COUNT:
                        break
                    edge = max(beyond(positions) for positions in active.values())
                    tails.append(dict(profile=name, hold=held, y=y, vy=speed, x=edge / PIXEL))
            if active:
                unfinished.append((name, held))
    return dict(hit=None, moves=moves, updates=updates, profiles=96, tails=tails, unfinished=unfinished,
                best_support=best_support, best_deep=best_deep)


def main():
    limit, checks = control()
    passes = []
    for _ in range(PASS_LIMIT):
        if limit + 2 >= INNER:
            outcome = "grounded inner sample admitted"
            break
        result = evaluate(limit)
        result["launch_limit"] = limit / PIXEL
        passes.append(result)
        if result["hit"]:
            outcome = "airborne inner sample admitted"
            break
        if result["unfinished"]:
            outcome = "arc limit reached"
            break
        if result["best_support"] is None or result["best_support"][0] <= limit:
            outcome = "stationary envelope"
            break
        limit = result["best_support"][0]
    else:
        outcome = "closure limit reached"
    print(json.dumps(dict(control=checks, passes=passes, outcome=outcome), indent=2))


if __name__ == "__main__":
    main()
