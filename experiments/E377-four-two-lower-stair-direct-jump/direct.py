#!/usr/bin/env python3
"""Check projected inner-side access from the earlier stock warp-room stairs."""

import csv
from itertools import product
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "experiments" / name) for name in (
    "E347-four-two-stair-inner-probe",
    "E372-four-two-lower-tall-pipe-bound",
)]
import lower
import stair


carry = lower.carry
E025 = ROOT / "experiments/E025-next-route-tests/roof/evidence"
PILOT = ROOT / "experiments/E310-four-two-early-main-roof/candidates/early-main-roof.fm2"
PILOT_PIN = carry.LOCAL / "E310/fceux-pilot-001"
STAIR_HEIGHTS = ((80, 736), (96, 720), (112, 704))
PIXEL = 16
OUTER, FOOT, INNER = (value * PIXEL for value in (755, 756, 766))
RUN_CAP, ACCELERATION = 40, 2
MAX_DEEP = 9


def controls():
    samples, pilot_hash = carry.pin_samples(PILOT, PILOT_PIN)
    landmarks = {}
    for frame, expected in ((7510, (667.0625, 128)), (7522, (697.0625, 96)), (7534, (727.0625, 64))):
        live = carry.pose(frame, samples[frame])
        assert (live["x"], live["y"], live["state"], live["speed"]) == (*expected, 0, 40)
        landmarks[frame] = dict(x=live["x"], y=live["y"], speed=live["speed"])

    folder = carry.LOCAL / "E025/roof-map-fceux-001"
    observation = carry.load(folder / "observation.json")
    saved_map = carry.load(E025 / "map-summary.json")["provenance"]["fceux"]["manifest"]
    trace_hash = carry.digest(folder / "trace.csv")
    assert observation["status"] == saved_map["status"] == "complete"
    assert observation["output_sha256"]["trace.csv"] == saved_map["output_sha256"]["trace.csv"] == trace_hash
    trace = {frame: ram for _, frame, ram in carry.observed(folder)}
    retimed = carry.pose(7526, trace[7526])
    assert (retimed["x"], retimed["y"], retimed["state"], retimed["speed"]) == (702.0625, 96, 0, 40)
    verified_tiles = {}
    map_csv = E025 / "map-tiles.csv"
    with map_csv.open(newline="") as stream:
        for row in csv.DictReader(stream):
            x, y, tile = (int(row[key]) for key in ("world_x", "screen_y", "metatile"))
            if 672 <= x <= 784 and 32 <= y <= 176:
                assert trace[int(row["frame"])][int(row["address"], 16)] == tile
                verified_tiles[x, y] = tile
    for x in range(672, 785, 16):
        top = min(y for (tx, y), tile in verified_tiles.items() if tx == x and tile)
        assert top == (160 - x + 672 if x < 784 else 64)
    for y in range(64, 177, 16):
        assert verified_tiles[768, y] == 0x61
        assert verified_tiles[784, y] == (0x61 if y == 64 else 0)

    shallow_movie = ROOT / "experiments/E252-four-two-shallow-stair-rebound/candidates/descent-top.fm2"
    shallow, shallow_hash = carry.pin_samples(shallow_movie, carry.LOCAL / "E252/descent-top-fceux")
    shallow_landmarks = {}
    for frame, expected in ((7559, (760.3125, 47, 1)), (7560, (759.375, 48, 0))):
        shape = carry.pose(frame, shallow[frame])
        assert (shape["x"], shape["y"], shape["state"], shape["speed"]) == (*expected, 0)
        shallow_landmarks[frame] = dict(x=shape["x"], y=shape["y"], state=shape["state"])
    return verified_tiles, dict(
        pilot_trace_sha256=pilot_hash, map_trace_sha256=trace_hash, map_csv_sha256=carry.digest(map_csv),
        pilot_movie_sha256=carry.digest(PILOT), verified_tiles=len(verified_tiles), pilot_supports=landmarks,
        retimed_y96={key: retimed[key] for key in ("frame", "x", "y", "speed")},
        shallow_movie_sha256=carry.digest(shallow_movie), shallow_trace_sha256=shallow_hash,
        shallow_contacts=shallow_landmarks,
    )


def east_reach(start, speed, cap, updates):
    if speed:
        return start + updates * cap
    acceleration = sum(min(cap, ACCELERATION * n) for n in range(1, updates + 1))
    return start + max(updates * PIXEL, acceleration)


def at(tiles, x, y):
    cell = x & ~15, y & ~15
    assert cell in tiles, ("probe outside checked terrain", x, y)
    return tiles[cell]


def dry_bound(arc, start, speed, cap):
    apex = min(y for y, _ in arc)
    deep = [index for index, (y, falling) in enumerate(arc, 1) if falling and 37 <= y <= 47]
    safe_side = [index for index, (y, _) in enumerate(arc, 1) if y <= 39]
    if not deep:
        return "side only", OUTER - 1 + RUN_CAP, max(safe_side, default=0), 0

    outer_sample = OUTER - 1 + RUN_CAP - PIXEL + MAX_DEEP * PIXEL + ACCELERATION
    first_from_west = FOOT - 1 + RUN_CAP - PIXEL
    if apex < 37:
        # A first shallow foot inside the roof takes this path onto Y32.
        # Otherwise the first deep entry from the west first loses one pixel.
        assert any(falling and 32 <= y <= 36 for y, falling in arc[:deep[0] - 1])
        shallow_sample = first_from_west + (MAX_DEEP - 1) * PIXEL + ACCELERATION
        return "earlier shallow", shallow_sample, max(safe_side, default=0), len(deep)
    if not safe_side or east_reach(start, speed, cap, max(safe_side)) < OUTER:
        # Reach the side only after it has started blocking. Grant all
        # nine potential corrections from the most favorable west stop.
        return "outer side before foot", outer_sample, max(safe_side, default=0), len(deep)

    last_before_first_deep = east_reach(start, speed, cap, deep[0] - 1)
    if last_before_first_deep < FOOT:
        # Without an earlier deep contact, each later entry also has to
        # come from west of the foot. It cannot gain a frame by withdrawing.
        shallow_sample = first_from_west + (len(deep) - 1) * PIXEL + ACCELERATION
        return "foot first sampled from west", shallow_sample, max(safe_side), len(deep)

    incoming = east_reach(start, speed, cap, deep[0])
    return "already over foot at first fall", incoming + len(deep) * PIXEL + ACCELERATION, max(safe_side), len(deep)


def main():
    tiles, proof = controls()
    source = lower.SOURCE.read_text()
    source_hash = carry.digest(lower.SOURCE)
    assert source_hash == "01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137"
    proof["source_sha256"] = source_hash
    small = lower.table(source, "BlockBufferAdderData")[2]
    offsets_x = lower.table(source, "BlockBuffer_X_Adder")[small:small + 7]
    offsets_y = lower.table(source, "BlockBuffer_Y_Adder")[small:small + 7]
    assert offsets_x == (8, 3, 12, 2, 2, 13, 13)
    assert offsets_y == (18, 32, 32, 24, 24, 24, 24)
    fall = lower.table(source, "FallMForceData")[:5]
    raw_gain = (2 * max(lower.table(source, "FrictionData")) + 255) // 256
    assert (min(fall), raw_gain, lower.table(source, "MaxRightXSpdData")[0]) == (96, ACCELERATION, RUN_CAP)
    assert all(not at(tiles, 755 + 13, y + 24) for y in (37, 38, 39))
    assert all(at(tiles, 755 + 13, y + 24) for y in range(40, 49))
    assert all(not at(tiles, 765 + 2, y + 24) and at(tiles, 766 + 2, y + 24) for y in range(40, 49))
    assert all(not at(tiles, 755 + 12, y + 32) and at(tiles, 756 + 12, y + 32) for y in range(32, 48))

    depths = [37 + (96 * moves * (moves - 1)) // 512 for moves in range(10)]
    assert depths == [37, 37, 37, 38, 39, 40, 42, 44, 47, 50]
    assert sum(37 <= y <= 47 for y in depths) == MAX_DEEP

    results, samples, represented = {}, 0, 0
    for height, next_step in STAIR_HEIGHTS:
        assert at(tiles, next_step - 16, height + 32) == 0x61
        assert at(tiles, next_step, height + 16) == 0x61
        assert at(tiles, next_step - 1, height + 16) == 0
        assert at(tiles, next_step + 1, height + 32) == 0x61
        # At the inward threshold both feet sample the body of the
        # next step, beyond the exposed lower top.
        assert all(at(tiles, next_step - 2 + foot, height + 32) == 0x61 for foot in (3, 12))
        for x in range(next_step - 13, next_step - 2):
            assert not at(tiles, x + 2, height + 24)
            assert at(tiles, x + 13, height + 24) == 0x61
        grants = ((next_step - 13) * PIXEL - 1, (next_step - 2) * PIXEL - 1)
        report = dict(west_cap_x=grants[0] / PIXEL, east_zero_speed_x=grants[1] / PIXEL,
                      profiles=0, head_candidates=[], exceptional=[], best=None)
        for (name, cache, cap), hold in product(stair.CLASSES, range(1, 33)):
            arc = tuple((y + height - 64, falling) for y, falling in stair.vertical(cache, hold))
            samples += len(arc)
            report["profiles"] += 1
            for kind, start, speed in (("west-cap", grants[0], cap), ("east-zero", grants[1], 0)):
                for n, (y, falling) in enumerate(arc, 1):
                    represented += 1
                    if not falling and y >= 16 and y % 16 >= 4:
                        px = east_reach(start, speed, cap, n) // PIXEL
                        # Only the eastmost reached head can encounter the
                        # stepped boundary. Support behind the takeoff is
                        # already above the head probe on the first update.
                        if at(tiles, px + 8, y + 18):
                            report["head_candidates"].append([name, hold, kind, n, y, px])
                route, clearance, side_end, deep_samples = dry_bound(arc, start, speed, cap)
                candidate = dict(speed_class=name, hold=hold, start=kind, kind=route,
                                 apex=min(y for y, _ in arc), side_air_through=side_end,
                                 deep_samples=deep_samples, first_shallow_side_x=clearance / PIXEL)
                if route in ("foot first sampled from west", "already over foot at first fall"):
                    report["exceptional"].append(candidate)
                if report["best"] is None or clearance / PIXEL > report["best"]["first_shallow_side_x"]:
                    report["best"] = candidate
        results[height] = report
    assert samples <= 18_432 and represented <= 100_000
    assert all(report["profiles"] == 96 for report in results.values())
    print(json.dumps(dict(
        controls=proof, vertical_steps=samples, represented_checks=represented,
        optimistic_37_band=depths, target_x=INNER / PIXEL, results=results,
    ), indent=2))


if __name__ == "__main__":
    main()
