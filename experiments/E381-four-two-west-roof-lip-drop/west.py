#!/usr/bin/env python3
"""Bound the stock small-Mario west roof lip return without a new movie."""

import csv
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
sys.path.insert(0, str(ROOT / "experiments/E350-four-two-direct-roof-jumps"))
import jump

stairs, roof = jump.descent.stairs, jump.roof
PIXEL, AIR_CAP = 16, 24
EDGE, INNER = 756 * PIXEL, 766 * PIXEL
AH_STEPS, PHASE_LIMIT, TERRAIN_STEPS = 64, 25_000, 25_000


def envelope_module():
    path = ROOT / "experiments/E376-four-two-shallow-reland-envelope/relands.py"
    spec = importlib.util.spec_from_file_location("west_lower_reland", path)
    relands = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(relands)
    return relands


def controls():
    source = ROOT / "experiments/E310-four-two-early-main-roof"
    movie = source / "candidates/early-main-roof.fm2"
    column_sha = stairs.setup_terrain()
    trace, trace_sha = stairs.pinned(LOCAL / "E310/fceux-pilot-001", movie, 7545, 7547)
    evidence = json.loads((source / "evidence.json").read_text())
    assert (trace_sha, roof.digest(movie)) == (evidence["pilot_trace_sha256"], evidence["pilot_movie_sha256"])
    before, rooted, after = (stairs.pose(trace[frame]) for frame in (7545, 7546, 7547))
    assert before.state and (rooted.x / PIXEL, rooted.y, rooted.state, rooted.motion[0]) == (757.0625, 32, 0, 40)
    assert stairs.wall.step(before, trace[7546][0x6FC]) == rooted
    assert stairs.wall.step(rooted, trace[7547][0x6FC]) == after
    relands = envelope_module()
    measured, checked = relands.control()
    assert measured / PIXEL == 759.375 and checked["terrain_sha256"] == column_sha
    return relands, measured, dict(E310_trace_sha256=trace_sha, E310_movie_sha256=roof.digest(movie),
                                   start_x=rooted.x / PIXEL, start_fraction=rooted.fraction,
                                   E252_foothold=checked, terrain_sha256=column_sha)


def terrain():
    path = LOCAL / "E025/fresh-r000-001/columns.csv"
    with path.open(newline="") as stream:
        columns = {int(row["world_column"]) * PIXEL: bytes.fromhex(row["tiles_hex"])
                   for row in csv.DictReader(stream) if row["visit"] == "10"}

    def tile(x, y):
        return columns[x // PIXEL * PIXEL][(y - 32) // PIXEL] if y >= 32 else 0

    assert tile(767, 64) == 0 and tile(768, 64) == 0x61
    assert all(not tile(x, y) for x in range(640, 784, PIXEL) for y in (32, 48))
    assert (768 - 12) * PIXEL == EDGE and (768 - 2) * PIXEL == INNER
    assert 768 - 13 == 755
    rows = []
    checked = 0
    for height in range(48, 161, PIXEL):
        first = 800 - height
        y = height + 32
        assert not tile(first - 1, y)
        assert all(tile(x, y) == 0x61 for x in range(first, 769, PIXEL))
        checked += 2 + (768 - first) // PIXEL
        rows.append((height, (first - 12) * PIXEL))
    return tuple(rows), dict(rows_checked=checked, west_edge=EDGE / PIXEL, inner_probe=INNER / PIXEL)


def vertical(start, fall, rise, hold, counts):
    state = start
    for age in range(1, AH_STEPS + 1):
        gravity = rise if age <= hold and state[1] < 0 else fall
        previous = state[0]
        state = jump.advance_vertical(*state, gravity)
        samples = state[0], state[1]
        counts["vertical"] += 1
        assert counts["vertical"] <= PHASE_LIMIT and state[0] - previous <= 5
        yield age, samples
        if state[0] >= 48:
            return
    raise RuntimeError("vertical profile exceeded 64 updates")


def west_cross(samples, hopped):
    # Until the first ordinary support, every line has either stayed
    # west of the normal Y32 foot gate or it has already ended.
    assert any(32 <= y <= 36 for _, (y, vy) in samples if vy >= 0) or not hopped
    assert 48 <= samples[-1][1][0] <= 52
    deep = [age for age, (y, vy) in samples if 37 <= y <= 47 and vy >= 0]
    candidates = []
    direct_landing_age = samples[-1][0]
    raw = AIR_CAP if hopped else min(AIR_CAP, 2 * direct_landing_age)
    baseline = EDGE - 1 + raw - PIXEL
    for i, age in enumerate(deep):
        cap = AIR_CAP if hopped else min(AIR_CAP, 2 * age)
        remaining = len(deep) - 1 - i
        crossing = EDGE - 1 + cap - PIXEL
        if remaining:
            # The first correction leaves MovingDir east. A subsequent
            # leftward crawl gets its first pixel only after moving west
            # at raw speed -1 or faster.
            crossing += remaining * PIXEL - 1
        candidates.append(crossing)
    # With no deep correction, entering at Y48 uses the same east
    # cap and one-pixel right-side correction. Otherwise the last
    # correction leaves raw zero, with at most two raw units next.
    maximum = max(candidates, default=baseline)
    return dict(deep_samples=len(deep), raw_vertical_at_first_Y48=samples[-1][1][1],
                deepest_X=max(maximum + 2, EDGE - 1 + raw) / PIXEL,
                maximum_Y48_support=max(baseline, maximum) / PIXEL)


def serial_profiles():
    counts = {"vertical": 0, "geometry": 0}
    hops, falls = [], []
    for force, speed, rise, _, _ in jump.CLASSES:
        saturation = (-256 * speed + rise - 1) // rise
        for hold in range(1, saturation + 1):
            sequence = list(vertical((32, speed, 0, 0), force, rise, hold, counts))
            hops.append(dict(force=force, hold=hold, **west_cross(sequence, True)))
            counts["geometry"] += len(sequence)
        for fraction in range(256):
            sequence = list(vertical((32, 0, 0, fraction), force, 0, 0, counts))
            falls.append(dict(force=force, fraction=fraction, **west_cross(sequence, False)))
            counts["geometry"] += len(sequence)
    assert len(hops) == 99 and len(falls) == 768 and counts["geometry"] <= TERRAIN_STEPS
    return hops, falls, counts


def deeper(rows, slowest):
    assert slowest > 0
    bounds = []
    for (height, west), (next_y, _) in zip(rows, rows[1:]):
        steps = (next_y - height + 4 + slowest - 1) // slowest
        extreme = west - 1 + steps * AIR_CAP
        bounds.append(dict(previous_missed_support=height, first_deeper_support=next_y,
                           updates_granted=steps, eastmost_X=extreme / PIXEL))
    height, west = rows[-1]
    steps = (207 - height + 4 + slowest - 1) // slowest
    extreme = west - 1 + steps * AIR_CAP
    bounds.append(dict(previous_missed_support=height, first_deeper_support=207,
                       updates_granted=steps, eastmost_X=extreme / PIXEL))
    return bounds


def continuation(relands, initial):
    previous = initial
    for _ in range(2):
        outcome = relands.evaluate(previous)
        assert outcome["updates"] <= 6_400
        yield outcome
        if outcome["hit"] or outcome["unfinished"] or not outcome["best_support"]:
            return
        following = outcome["best_support"][0]
        if following <= previous:
            return
        previous = following


def main():
    relands, measured, checked = controls()
    rows, map_evidence = terrain()
    hops, falls, counts = serial_profiles()
    slowest = min(row["raw_vertical_at_first_Y48"] for row in hops + falls)
    escapes = deeper(rows, slowest)
    counts["geometry"] += map_evidence["rows_checked"] + len(escapes)
    assert counts["geometry"] <= TERRAIN_STEPS
    best_hop = max(hops, key=lambda row: row["maximum_Y48_support"])
    best_fall = max(falls, key=lambda row: row["maximum_Y48_support"])
    direct = max(max(row["deepest_X"] for row in hops + falls), max(row["eastmost_X"] for row in escapes))
    best = round(max(best_hop["maximum_Y48_support"], best_fall["maximum_Y48_support"]) * PIXEL)
    follow = list(continuation(relands, best)) if best > measured else []
    print(json.dumps(dict(controls=checked, terrain=map_evidence, checks=counts,
                          hop=dict(profiles=len(hops), maximum_deep_samples=max(row["deep_samples"] for row in hops), best=best_hop),
                          ground_departure=dict(profiles=len(falls), maximum_deep_samples=max(row["deep_samples"] for row in falls), best=best_fall),
                          deeper=escapes, maximum_direct_X=direct, improves_Y48=best > measured, continuation=follow,
                          inner_gate=direct >= INNER / PIXEL or any(p["hit"] for p in follow)), indent=2))


if __name__ == "__main__":
    main()
