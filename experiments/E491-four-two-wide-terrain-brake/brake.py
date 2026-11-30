#!/usr/bin/env python3
"""Compare ordinary terrain braking on the measured NES 4-2 wide routes."""

from collections import Counter
import heapq
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E450 = HERE.parent / "E450-four-two-plant-free-source-camera-hold"
sys.path.insert(0, str(E450))
import contact


carry, recovery = contact.carry, contact.recovery
FIRST, CHECK, LAST = 6843, 7142, 7160
CAP, PIXEL, MOUTH = contact.CAP, contact.PIXEL, contact.MOUTH
MOVIES = {
    "remake": ROOT / "local/experiments/E236/remake.fm2",
    "wide": HERE.parent / "E286-four-two-airborne-clip-recovery/candidates/wider-shelf-force.fm2",
}


def observe(route, tape):
    movie = MOVIES[route]
    rows, sha = carry.pin_samples(movie, carry.LOCAL / "E288" / route)
    anchored = carry.load(HERE.parent / "E306-four-two-prelanding-source-brake/evidence.json")["controls"][route]
    assert (sha, carry.digest(movie)) == (anchored["trace_sha256"], anchored["movie_sha256"])
    delta = Counter(carry.x16(rows[f]) - carry.x16(rows[f - 1]) for f in range(FIRST + 1, CHECK + 1))
    first = contact.point(FIRST, rows[FIRST])
    goal = contact.point(CHECK, rows[CHECK])
    assert (goal["x"], goal["camera"]) == (anchored["x"], anchored["camera"])
    gap = 132 if route == "remake" else 133
    assert all(carry.live(rows[f]) and rows[f][0x754] == 1 and rows[f][0x57] == CAP
               and not rows[f][0x785] and not rows[f][0x723] and not rows[f][0x3A1]
               and carry.x16(rows[f]) // PIXEL - carry.camera(rows[f]) == gap
               for f in range(FIRST, CHECK + 1))
    compare = 0
    if tape:
        for f in range(FIRST, CHECK + 1):
            assert all(tape[f][a] == rows[f][a] for a in (0x6d, 0x86, 0x400, 0x57, 0x71a, 0x71c, 0x785))
            compare += 1
    return rows, dict(movie_sha256=anchored["movie_sha256"], trace_sha256=sha, first=first, check=goal,
                      physical_x16_motion=dict(delta), transfer_samples=compare)


def tiles_for(rows):
    columns = tuple(range(1312, 1377, 16))
    heights = tuple(range(48, 225, 16))
    terrain = {(x, y): recovery.audit.tile(rows[CHECK], x, y) for x, y in product(columns, heights)}
    assert all(recovery.audit.tile(rows[f], x, y) == val
               for f in range(CHECK, LAST + 1) for (x, y), val in terrain.items())
    assert all(not terrain[x, y] for x, y in product(columns, range(48, 160, 16)))
    assert [terrain[x, 160] for x in columns] == [0, 0, 0x10, 0x11, 0]
    assert all([terrain[x, y] for x in columns] == [0, 0, 0x14, 0x15, 0] for y in (176, 192))
    assert all(terrain[x, 208] for x in columns)
    return terrain


def east_cost():
    # Allow the relaxed walking clamp at 22–24 and every two-unit
    # speed change. A skim at raw 10 already earns a free zero-speed
    # reset and the full pixel, regardless of its facing and cache.
    pending = [(0, CAP, ())]
    costs = {CAP: 0}
    checks = 0
    while pending:
        loss, speed, path = heapq.heappop(pending)
        if loss != costs[speed]:
            continue
        if speed <= 10:
            return dict(pace_cost_x16=loss + CAP - PIXEL, allowed_speed_path=path + (0,), checks=checks)
        moves = set(range(max(0, speed - 2), min(CAP, speed + 2) + 1))
        if speed > 24:
            moves.update(range(22, 25))
        for after in sorted(moves):
            candidate = loss + CAP - after
            checks += 1
            if candidate < costs.get(after, float("inf")):
                costs[after] = candidate
                heapq.heappush(pending, (candidate, after, path + (after,)))
    raise AssertionError("No relaxed eastward stop")


def earliest_descending_rehop():
    first_nonascending, updates = {}, 0
    for speed in (0, 16, 25):
        earliest = 45
        for hold in range(1, 41):
            vertical = (128, *recovery.gravity.leap(speed)[1:])
            for age in range(1, 45):
                vertical = recovery.gravity.fall(vertical, age <= hold)
                updates += 1
                if vertical[1] >= 0:
                    earliest = min(earliest, age)
                    break
        assert earliest < 45
        first_nonascending[speed] = earliest
    assert updates <= 6_000
    return dict(first_nonascending=first_nonascending, checks=updates)


def bound(rows, terrain, east, rehop):
    x = carry.x16(rows[FIRST])

    def cap(f):
        return x + CAP * (f - FIRST)

    west = {f: cap(f) - PIXEL + contact.foot_reach(0, LAST - f) for f in range(FIRST + 1, LAST)}
    east_end = max(cap(f) - east["pace_cost_x16"] + contact.foot_reach(0, LAST - f)
                   for f in range(FIRST + 1, LAST))
    earliest = min(f for f, limit in west.items() if limit >= MOUTH)
    latest = max(f for f, limit in west.items() if limit >= MOUTH)
    # The source corridor is clear above the pipe. In the pipe side
    # rows the left side is tested first, so right-only west movement
    # must start before the left side overlaps the pipe's left tile.
    max_side_x = max(x for x in range(1320, cap(LAST) // PIXEL + 1)
                     if not terrain[((x + 2) & ~15, 160)] and terrain[((x + 13) & ~15, 160)])
    side_post = (max_side_x + 1) * PIXEL - 1 - PIXEL
    # A descending player outside the right-foot reach can advance
    # one capped step into a deep first overlap. Inside that reach,
    # prior shallow feet on a normal descent would have grounded it.
    first_foot_x = 1344 - 12
    deep_post = first_foot_x * PIXEL - 1 + CAP - PIXEL
    first_source_support = next(f for f in range(CHECK, LAST + 1) if cap(f) >= first_foot_x * PIXEL)
    earliest_return = first_source_support + min(rehop["first_nonascending"].values())
    # The cap cannot leave the top via its east edge by the deadline.
    # A west-edge departure outside X1332 is covered by the same
    # first-overlap limit when returning to the pipe.
    assert cap(LAST) < (1376 - 3) * PIXEL and earliest_return > LAST
    after_side = side_post + contact.foot_reach(0, LAST - earliest)
    after_deep = deep_post + contact.foot_reach(0, LAST - earliest)
    assert east_end < MOUTH and max(after_side, after_deep) < MOUTH
    return dict(full_cap_at_7160_x16=cap(LAST), first_east_bound_x16=east_end,
                first_west_position_eligible=[earliest, latest], west_before_earliest_x16=west[earliest - 1],
                west_at_earliest_x16=west[earliest], max_side_pre_x=max_side_x, max_side_post_x16=side_post,
                max_deep_post_x16=deep_post, after_side_bound_x16=after_side, after_deep_bound_x16=after_deep,
                first_shallow_support_allowed=first_source_support, earliest_rehop_nonascending=earliest_return,
                frame_cases=2 * len(west))


def run():
    for name, sha in recovery.audit.GAME_SOURCE.items():
        assert carry.digest(recovery.audit.GAME_DIR / name) == sha
    e311 = HERE.parent / "E311-four-two-native-remake-start"
    transfer, transfer_sha = carry.pin_samples(e311 / "candidates/remake-from-r000.fm2",
                                               carry.LOCAL / "E311/fceux-transfer-001")
    routes, limits, terrain = {}, {}, None
    east, rehop = east_cost(), earliest_descending_rehop()
    for name in MOVIES:
        rows, data = observe(name, transfer if name == "remake" else None)
        assert data["physical_x16_motion"] == {CAP: CHECK - FIRST}
        probe = tiles_for(rows)
        if terrain is not None:
            assert probe == terrain
        terrain = probe
        routes[name] = data
        limits[name] = bound(rows, terrain, east, rehop)
    assert sum(limit["frame_cases"] for limit in limits.values()) <= 1_500
    return dict(transfer_trace_sha256=transfer_sha, routes=routes, first_east_recurrence=east,
                rehop=rehop, terminal=limits)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
