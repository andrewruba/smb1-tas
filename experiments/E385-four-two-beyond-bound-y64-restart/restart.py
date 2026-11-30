#!/usr/bin/env python3
"""Bound one fresh jump from the farther-east stock 4-2 Y64 support."""

import argparse
import csv
from collections import defaultdict
from functools import cache
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E385"
west_path = ROOT / "experiments/E381-four-two-west-roof-lip-drop/west.py"
spec = importlib.util.spec_from_file_location("y64_west_checks", west_path)
west_lip = importlib.util.module_from_spec(spec)
spec.loader.exec_module(west_lip)
jump, roof, stairs = west_lip.jump, west_lip.roof, west_lip.stairs

PIXEL = 16
WEST, EAST = 560 * PIXEL, 784 * PIXEL
SIDE, INNER, Y48 = 739 * PIXEL, 766 * PIXEL, 48
MASK = (1 << (EAST - WEST)) - 1
MOVES, PROFILES, WIDTH = 6_000_000, 12_800, 120_000
EPISODE = "j7527-h5-left7542-h6"


def measured():
    folder = LOCAL / "E072/stair-side-001"
    trace = folder / "trace.csv"
    movie = folder / "candidates" / f"{EPISODE}.fm2"
    read = json.loads((folder / "run.json").read_text())
    assert read["status"] == "complete" and read["counters"]["control_replays"] == 1
    assert read["outputs_sha256"][trace.name] == roof.digest(trace)
    assert read["candidate_sha256"][movie.name] == roof.digest(movie)
    assert read["hashes_sha256"]["rom"] == json.loads((ROOT / "toolchain.json").read_text())["baseline"]["rom_file_sha256"]
    with trace.open(newline="") as stream:
        rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                if row["episode_id"] == EPISODE and 7542 <= int(row["frame"]) <= 7545}
    snapshots = []
    for date in range(7542, 7546):
        ram = rows[date]
        pose = stairs.pose(ram)
        if date > 7542:
            assert stairs.wall.step(stairs.pose(rows[date - 1]), ram[0x6FC]) == pose
        snapshots.append(dict(frame=date, x=pose.x / PIXEL, y=pose.y, grounded=not pose.state,
                              motion=pose.motion, fraction=pose.fraction, fall_force=pose.fall,
                              side_timer=ram[0x785], collision_bits=ram[0x490]))
    assert [row["x"] for row in snapshots] == [741.0, 741.875, 742.875, 741.875]
    assert [row["y"] for row in snapshots] == [57, 59, 61, 64]
    final = snapshots[-1]
    assert final["grounded"] and final["motion"][:3:2] == (0, 0)
    assert (final["collision_bits"], final["side_timer"], final["fraction"]) == (254, 16, 176)
    return round(final["x"] * PIXEL), dict(trace_sha256=roof.digest(trace), movie_sha256=roof.digest(movie),
                                          snapshots=snapshots, episode=EPISODE)


def tail_limit():
    hops, falls, checks = west_lip.serial_profiles()
    assert sum(checks.values()) <= 25_000
    assert min(row["raw_vertical_at_first_Y48"] for row in hops + falls) == 3
    deep_samples = (63 - 53) // 3 + 1
    crossing = 740 * PIXEL - 1 + 24 - PIXEL
    limit = crossing + (deep_samples - 1) * PIXEL - 1
    assert limit + 2 < 750 * PIXEL and limit / PIXEL == 743.375
    return limit, dict(tail_checks=checks, maximum_deep_samples=deep_samples, X=limit / PIXEL)


def shift(bits, raw):
    return ((bits << raw) & MASK) if raw >= 0 else bits >> -raw


def far(bits):
    return WEST + bits.bit_length() - 1


@cache
def shape(y, falling):
    by_contact = defaultdict(int)
    for x in range(WEST, EAST, PIXEL):
        flags = stair.probes(x // PIXEL, y, falling)
        by_contact[flags] |= ((1 << PIXEL) - 1) << (x - WEST)
    return by_contact


def starting(limit, low, high):
    ground = 0
    for (surface, lower_y, _), bits in shape(64, True).items():
        if surface == "support" and lower_y == 64:
            ground |= bits
    ground &= (1 << (limit - WEST + 1)) - 1
    open_side = ground & ((1 << (SIDE - WEST)) - 1)
    blocked = ground ^ open_side
    result = {(0, direction): ground if low == 0 else blocked for direction in (1, 2)}
    for magnitude in range(max(1, low), high + 1):
        result[-magnitude, 2] = ground
        result[magnitude, 1] = open_side
    return result


def arc(force, initial, rise, hold):
    state = 64, initial, 0, 0
    for age in range(1, 98):
        state = jump.advance_vertical(*state, rise if age <= hold and state[1] < 0 else force)
        yield age, state[0], state[1] >= 0
        if state[0] >= 207:
            break


def backward_probe_masks(trajectory, previous_best, budget):
    future = 0
    viable = {}
    inner_band = MASK ^ ((1 << (INNER - WEST)) - 1)
    landing_band = MASK ^ ((1 << (previous_best + 1 - PIXEL - WEST)) - 1)
    for age, y, falling in reversed(trajectory):
        current = 0
        for (surface, touched_y, side), mask in shape(y, falling).items():
            if surface == "head":
                current |= mask
                continue
            if surface != "deep" and side == 2 and touched_y >= Y48:
                current |= mask & inner_band
            if surface == "support":
                if touched_y == Y48:
                    current |= mask & landing_band
                continue
            if y >= 207:
                continue
            branches = future
            if surface == "deep" or side == 1:
                branches |= shift(future, PIXEL)
            if surface == "deep" or side == 2:
                branches |= shift(future, -PIXEL)
            current |= branches & mask
        viable[age] = current
        future = 0
        if current and age > 1:
            for raw in range(-40, 41):
                budget["reverse_checks"] += 1
                if budget["advances"] + budget["reverse_checks"] > MOVES:
                    return None
                future |= shift(current, raw)
    return viable


def envelope(limit, budget, earlier=None, previous_best=None):
    result = dict(launch_limit=limit / PIXEL, completed=0, interrupted=None, best_Y48=None,
                  best_deep=None, best_head=None, hit=None) if earlier is None else (earlier | {"interrupted": None})
    already = result["completed"]
    ordinal = 0
    for force, initial, rise, low, high in jump.CLASSES:
        saturation = (-256 * initial + rise - 1) // rise
        origin = starting(limit, low, high)
        for hold in range(1, saturation + 1):
            ordinal += 1
            if ordinal <= already:
                continue
            trajectory = tuple(arc(force, initial, rise, hold))
            lanes = backward_probe_masks(trajectory, previous_best, budget) if previous_best is not None else None
            if previous_best is not None and lanes is None:
                result["interrupted"] = dict(force=force, hold=hold, reason="reverse movement limit")
                return result
            active = origin
            for age, y, falling in trajectory:
                budget["updates"] += 1
                incoming = defaultdict(int)
                for (previous, direction), bits in active.items():
                    for raw in jump.sky_options(previous):
                        budget["advances"] += 1
                        moving = 1 if raw > 0 else 2 if raw < 0 else direction
                        moved = shift(bits, raw)
                        incoming[raw, moving] |= moved if lanes is None else moved & lanes[age]
                if budget["updates"] > PROFILES or budget["advances"] + budget.get("reverse_checks", 0) > MOVES:
                    result["interrupted"] = dict(force=force, hold=hold, age=age, reason="work limit")
                    return result
                following = defaultdict(int)
                for (raw, moving), bits in incoming.items():
                    for (surface, touched_y, side), mask in shape(y, falling).items():
                        before = bits & mask
                        if not before:
                            continue
                        entry = dict(force=force, hold=hold, age=age, y=y, raw=raw, x=far(before) / PIXEL)
                        if surface == "head":
                            if result["best_head"] is None or entry["x"] > result["best_head"]["x"]:
                                result["best_head"] = entry
                            continue
                        if surface != "deep" and side == 2 and touched_y >= Y48 and far(before) >= INNER:
                            result["hit"] = entry
                            return result
                        selected_side = moving if surface == "deep" else side
                        blocked = (selected_side == 1 and raw >= 0) or (selected_side == 2 and raw <= 0)
                        after = shift(before, -PIXEL if selected_side == 1 else PIXEL) if blocked else before
                        if not after:
                            continue
                        entry["x_after"] = far(after) / PIXEL
                        if surface == "support":
                            if touched_y == Y48 and (result["best_Y48"] is None or entry["x_after"] > result["best_Y48"]["x_after"]):
                                result["best_Y48"] = entry
                        elif y < 207:
                            following[0 if blocked else raw, moving] |= after
                            if surface == "deep" and 37 <= y <= 47 and (
                                    result["best_deep"] is None or entry["x_after"] > result["best_deep"]["x_after"]):
                                result["best_deep"] = entry
                active = following
                width = sum(bits.bit_count() for bits in active.values())
                budget["peak"] = max(budget["peak"], width)
                if width > WIDTH:
                    result["interrupted"] = dict(force=force, hold=hold, age=age, reason="width limit")
                    return result
                if not active:
                    break
            if active:
                result["interrupted"] = dict(force=force, hold=hold, age=age, reason="vertical horizon")
                return result
            result["completed"] += 1
    return result


def main():
    global stair
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", nargs="?", choices=("initial", "remainder"), default="initial")
    stage = parser.parse_args().stage
    relands, current, checks = west_lip.controls()
    stair = relands.stair
    real, observed = measured()
    maximum, tail = tail_limit()
    earlier = None
    previous_best = None
    if stage == "remainder":
        archive = OUT / "screen.json"
        earlier = json.loads(archive.read_text())
        assert json.loads(json.dumps(observed)) == earlier["measured"]
        assert json.loads(json.dumps(tail)) == earlier["tail"]
        budget = earlier["movement"] | {"reverse_checks": 0}
        assert all(earlier[key]["completed"] == 24 for key in ("measured_root", "granted_root"))
        previous_best = round(max(earlier[key]["best_Y48"]["x_after"] for key in ("measured_root", "granted_root")) * PIXEL)
        actual_bound = envelope(real, budget, earlier["measured_root"], previous_best)
        granted_bound = envelope(maximum, budget, earlier["granted_root"], previous_best)
    else:
        budget = dict(advances=0, updates=0, peak=0)
        actual_bound = envelope(real, budget)
        granted_bound = envelope(maximum, budget)
    highest = max((row["best_Y48"]["x_after"] for row in (actual_bound, granted_bound) if row["best_Y48"]), default=0)
    if earlier is not None and round(highest * PIXEL) <= previous_best:
        continuation = earlier["continuation"]
    else:
        continuation = list(west_lip.continuation(relands, round(highest * PIXEL))) if highest * PIXEL > current else []
    result = dict(controls=checks, measured=observed, tail=tail, measured_root=actual_bound,
                  granted_root=granted_bound, movement=budget, continuation=continuation,
                  admitted_chamber=bool(actual_bound["hit"] or granted_bound["hit"] or any(row["hit"] for row in continuation)))
    if earlier is not None:
        result["initial_screen_sha256"] = roof.digest(archive)
        result["targeted_prior_Y48"] = previous_best / PIXEL
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
