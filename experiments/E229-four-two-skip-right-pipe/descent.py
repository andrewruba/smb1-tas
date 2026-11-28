#!/usr/bin/env python3
"""Bound an ordinary warp-room fall past the right pipe in stock SMB1."""

import csv
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E162-four-two-roof-landing-phase"))
from turn import corner, parents, roof


EAST_MISS = 957 * 16
WEST_MISS = 916 * 16 - 1
CONTROL = ROOT / "local/experiments/E025/roof-fceux-runoff-001"
MAX_ADVANCES, MAX_LAYER = 12_000_000, 1_000_000


def descent_age(state):
    _, _, _, y, speed, force, fraction, _ = state
    age = 0
    while y < 128:
        whole, fraction = divmod(fraction + force, 256)
        y += speed + whole
        increment, force = divmod(force + 144, 256)
        speed += increment
        if speed >= 4 and force >= 128:
            speed, force = 4, 0
        age += 1
    assert 128 <= y <= 132
    return age


def west_bound(state, age):
    x, (speed, _, cached, *_), *_ = state
    assert speed == 0 or abs(speed) == cached
    cap = 40 if cached >= 25 else 24
    return x + sum(min(-16, max(-cap, min(0, speed) - 2 * elapsed))
                   for elapsed in range(1, age + 1))


def validate_east_miss():
    path = CONTROL / "trace.csv"
    record = json.loads((CONTROL / "validation.json").read_text())
    assert record["status"] == "complete" and record["original_start"]
    trace_hash = record["output_sha256"][path.name]
    assert trace_hash == roof.digest(path) == "645c92cc251b6fdfc4dc348fefc97efbd9fc092aeeb5ced836fe15c654fcf97b"
    with path.open(newline="") as stream:
        states = {int(row["frame"]): corner.pose(bytes.fromhex(row["ram_hex"]))
                  for row in csv.DictReader(stream) if 7638 <= int(row["frame"]) <= 7656}
    start, end = states[7638], states[7656]
    age = descent_age(start)
    assert (start[2], start[3], age) == (2, 56, 18)
    assert (end[0], end[2], end[3]) == (963 * 16 + 2, 2, 128)
    assert west_bound(start, age) <= end[0] and end[0] >= EAST_MISS
    return trace_hash


def clearance_states(starts, tiles):
    by_frame = {}
    for label, frame, state in starts:
        by_frame.setdefault(frame, []).append((label, state))
    active = {}
    advances = peak = clearances = outside = supports = 0
    for frame in range(min(by_frame), 7645):
        for label, state in by_frame.get(frame, ()):
            active.setdefault(state, (label, ()))
        following = {}
        for state, (label, path) in active.items():
            for raw in range(4):
                advances += 1
                after = corner.step(state, raw, tiles, 144)
                if after is None:
                    outside += 1
                elif after[2] == 0:
                    supports += 1
                elif after[3] >= 56:
                    clearances += 1
                    yield frame + 1, after, label, path + (raw,)
                else:
                    following.setdefault(after, (label, path + (raw,)))
        active = following
        peak = max(peak, len(active))
        assert advances <= MAX_ADVANCES and peak <= MAX_LAYER, (advances, peak)
    assert not active
    yield dict(advances=advances, peak=peak, clearances=clearances,
               outside=outside, earlier_supports=supports)


def screen(starts, tiles):
    profile = clearance_states(starts, tiles)
    minimum_west, minimum_east, west_survivors, east_survivors = None, None, 0, 0
    for result in profile:
        if isinstance(result, dict):
            counts = result
            break
        frame, state, label, pads = result
        age = descent_age(state)
        check = frame + age
        west = west_bound(state, age)
        east = EAST_MISS - 40 * (roof.DEADLINE - check)
        witness = dict(check=check, clearance=frame, x=state[0] / 16,
                       speed=state[1][0], cached=state[1][2], label=label, pads=list(pads))
        if minimum_west is None or west < minimum_west["x_ticks"]:
            minimum_west = dict(x_ticks=west, **witness)
        if minimum_east is None or east < minimum_east["x_ticks"]:
            minimum_east = dict(x_ticks=east, **witness)
        west_survivors += west <= WEST_MISS
        east_survivors += east <= roof.MOUTH
    assert minimum_west and minimum_east
    return dict(starts=len(starts), **counts, minimum_west=minimum_west, minimum_east=minimum_east,
                west_survivors=west_survivors, east_survivors=east_survivors)


def main():
    clean, tiles, clean_hash = roof.control()
    checks = corner.validate(tiles, clean)
    saved_miss = validate_east_miss()
    standard = list(corner.observed())
    matched = parents(wide=True)
    zero = [(label, frame, (*state[:6], 0, state[-1]))
            for label, frame, state in standard if label in matched]
    data = dict(clean_trace_sha256=clean_hash, east_miss_trace_sha256=saved_miss,
                validation=checks, standard=screen(standard, tiles), fraction_zero=screen(zero, tiles))
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
