#!/usr/bin/env python3
"""Bound repeated dry jumps between the stock 4-2 Y48 and Y64 stairs."""

import argparse
from collections import defaultdict
from functools import cache
import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = ROOT / "experiments/E385-four-two-beyond-bound-y64-restart"
spec = importlib.util.spec_from_file_location("alternating_previous", PREVIOUS / "restart.py")
restart = importlib.util.module_from_spec(spec)
spec.loader.exec_module(restart)
jump, lip = restart.jump, restart.west_lip
P = restart.PIXEL
INNER = 766 * P
WEST, EAST = 368 * P, 957 * P
DOMAIN = (1 << (EAST - WEST)) - 1
SIDE = {48: 755 * P, 64: 739 * P}
FOOT = {48: 740 * P, 64: 724 * P}
HEIGHTS = (48, 64)
DEPTH, TRANSITIONS, WIDTH = 100, 9_000_000, 120_000


def families():
    for force, speed, rise, low, high in jump.CLASSES:
        holds = (-256 * speed + rise - 1) // rise
        for hold in range(1, holds + 1):
            yield force, speed, rise, low, high, hold


def vertical(height, speed, force, rise, hold, fraction=0):
    y, vy, flow = height, speed, 0
    for age in range(1, DEPTH + 1):
        previous = y
        gravity = rise if age <= hold and vy < 0 else force
        y, vy, flow, fraction = jump.advance_vertical(y, vy, flow, fraction, gravity)
        assert y - previous <= 5
        yield age, y, vy
        if y >= 207:
            return


def lower_reland(trajectory, walking, budget):
    samples = []
    for age, y, vy in trajectory:
        budget["vertical"] += 1
        assert budget["vertical"] <= 30_000
        if vy >= 0:
            samples.append((age, y, vy))
            if y >= 64:
                break
    top = [row for row in samples if 48 <= row[1] <= 52]
    deep = [row for row in samples if 53 <= row[1] <= 63]
    age, y, _ = samples[-1]
    assert top and 64 <= y <= 68 and len(deep) <= 4
    budget["scalar"] += len(top) + len(deep) + 1
    assert budget["scalar"] <= 25_000

    def raw_cap(update):
        return min(24, 2 * update) if walking else 40

    # A miss of every normal Y48 sample leaves the last position west of X740.
    # If the last deep sample missed as well, ordinary Y64 has only one step
    # to advance from west of X740. Its right side corrects any positive step.
    direct_pre_side = 740 * P - 1 + raw_cap(age)
    direct = max(740 * P - 1, direct_pre_side - P)
    deep_max = 0
    for i, (update, _, _) in enumerate(deep):
        remaining = len(deep) - 1 - i
        # First eastward deep contact resets the positive raw value and
        # moves one pixel west. A subsequent increment can be at most a pixel,
        # even granting either remembered direction on the next update.
        first_contact = 740 * P - 1 + raw_cap(update) - P
        deep_max = max(deep_max, first_contact + remaining * P)
    pre_side = max(direct_pre_side, deep_max + 2)
    assert pre_side < 750 * P, "The Y64 left side could enter the reland bound"
    # A preceding impeded sample has raw zero. Positive raw gives up a pixel
    # to the right-side stop; negative raw loses horizontal distance itself.
    return dict(deep=len(deep), last_Y48=top[-1], first_Y64=samples[-1],
                pre_side=pre_side / P, x=max(direct, deep_max) / P)


def scalar(west_support):
    budget = dict(vertical=0, scalar=0)
    ranges = {}
    for height in HEIGHTS:
        rows = [dict(force=force, hold=hold, **lower_reland(
                    vertical(height, speed, force, rise, hold), False, budget))
                for force, speed, rise, _, _, hold in families()]
        assert len(rows) == 99
        ranges[f"fresh_Y{height}"] = dict(profiles=len(rows), max_deep=max(row["deep"] for row in rows),
                                          best=max(rows, key=lambda row: row["x"]))
    assert all(west_support[height] == FOOT[height] for height in HEIGHTS)
    ground = [dict(force=force, fraction=fraction, **lower_reland(
                  vertical(48, 0, force, 0, 0, fraction), True, budget))
              for force, *_ in jump.CLASSES for fraction in range(256)]
    assert len(ground) == 768
    ranges["ground_Y48"] = dict(profiles=len(ground), max_deep=max(row["deep"] for row in ground),
                                best=max(ground, key=lambda row: row["x"]))
    return ranges, budget


def shift(bits, raw):
    return ((bits << raw) & DOMAIN) if raw >= 0 else bits >> -raw


def eastmost(bits):
    return WEST + bits.bit_length() - 1


def from_x(x):
    return DOMAIN ^ ((1 << (x - WEST)) - 1)


@cache
def shape(y, falling):
    masks = defaultdict(int)
    for x in range(WEST, EAST, P):
        flags = stair.probes(x // P, y, falling)
        masks[flags] |= ((1 << P) - 1) << (x - WEST)
    return masks


def verify_stair_roots(budget):
    checks = 0
    for height in HEIGHTS:
        for force, speed, rise, _, _, hold in families():
            for age, y, vy in vertical(height, speed, force, rise, hold):
                budget["vertical"] += 1
                assert budget["vertical"] <= 30_000
                if vy >= 0 and y > 68:
                    break
                level = y & 240
                if vy < 0 or level not in HEIGHTS or y % 16 > 4:
                    continue
                # A correction moving west requires nonnegative raw, so net
                # westward travel per update cannot exceed the raw cap of 40.
                other = from_x(FOOT[height] - age * 40) & (DOMAIN ^ from_x(FOOT[level]))
                checks += 1
                for (surface, touched_y, _), bits in shape(y, True).items():
                    if surface == "support" and touched_y == level:
                        assert not (bits & other), (height, age, y, force, hold)
    return checks


def origins(height, limit, low, high):
    support = 0
    for (surface, level, _), bits in shape(height, True).items():
        if surface == "support" and level == height:
            support |= bits
    support &= from_x(FOOT[height]) & (DOMAIN ^ from_x(limit + 1))
    open_side = support & (DOMAIN ^ from_x(SIDE[height]))
    # A prior speed reset preserves the absolute cache and moving direction.
    result = {(0, direction): support for direction in (1, 2)}
    for m in range(max(1, low), high + 1):
        result[-m, 2] = support
        result[m, 1] = open_side
    return result


def reverse_lanes(trajectory, limits, budget):
    future = 0
    lanes = {}
    for age, y, vy in reversed(trajectory):
        current = 0
        for (surface, level, side), bits in shape(y, vy >= 0).items():
            if surface == "head":
                current |= bits
                continue
            if surface != "deep" and side == 2 and level >= 48:
                current |= bits & from_x(INNER)
            if surface == "support":
                if level in limits:
                    allowance = P if side == 2 else 0
                    current |= bits & from_x(limits[level] + 1 - allowance)
                continue
            if y >= 207:
                continue
            branches = future
            if surface == "deep" or side == 1:
                branches |= shift(future, P)
            if surface == "deep" or side == 2:
                branches |= shift(future, -P)
            current |= branches & bits
        lanes[age] = current
        future = 0
        if current and age > 1:
            budget["backward"] += 81
            if budget["forward"] + budget["backward"] > TRANSITIONS:
                return None
            for raw in range(-40, 41):
                future |= shift(current, raw)
    return lanes


def screen(height, limits, budget):
    outcome = dict(height=height, complete_profiles=0, cut=None, head=None, inner=None, extended={})
    for force, speed, rise, low, high, hold in families():
        trajectory = tuple(vertical(height, speed, force, rise, hold))
        lanes = reverse_lanes(trajectory, limits, budget)
        if lanes is None:
            outcome["cut"] = (force, hold, "reverse limit")
            return outcome
        active = origins(height, limits[height], low, high)
        for age, y, vy in trajectory:
            incoming = defaultdict(int)
            budget["updates"] += 1
            for (before, direction), bits in active.items():
                for raw in jump.sky_options(before):
                    budget["forward"] += 1
                    moving = 1 if raw > 0 else 2 if raw < 0 else direction
                    incoming[raw, moving] |= shift(bits, raw) & lanes[age]
            if budget["updates"] > 24_000 or budget["forward"] + budget["backward"] > TRANSITIONS:
                outcome["cut"] = (force, hold, age, "work limit")
                return outcome
            following = defaultdict(int)
            for (raw, moving), bits in incoming.items():
                for (surface, level, side), mask in shape(y, vy >= 0).items():
                    tested = bits & mask
                    if not tested:
                        continue
                    x = eastmost(tested)
                    entry = dict(force=force, hold=hold, age=age, y=y, raw=raw, x=x / P)
                    if surface == "head":
                        if outcome["head"] is None or x / P > outcome["head"]["x"]:
                            outcome["head"] = entry
                        continue
                    if surface != "deep" and level >= 48 and side == 2 and x >= INNER:
                        outcome["inner"] = entry
                        return outcome
                    contact = moving if surface == "deep" else side
                    blocked = (contact == 1 and raw >= 0) or (contact == 2 and raw <= 0)
                    after = shift(tested, -P if contact == 1 else P) if blocked else tested
                    if not after:
                        continue
                    if surface == "support":
                        post = eastmost(after)
                        if level in limits and post > limits[level]:
                            previous = outcome["extended"].get(level)
                            if previous is None or post > previous["post"]:
                                outcome["extended"][level] = entry | {"post": post}
                    elif y < 207:
                        following[0 if blocked else raw, moving] |= after
            active = following
            width = sum(bits.bit_count() for bits in active.values())
            budget["width"] = max(width, budget["width"])
            if width > WIDTH:
                outcome["cut"] = (force, hold, age, "width limit")
                return outcome
            if not active:
                break
        if active:
            outcome["cut"] = (force, hold, age, "vertical horizon")
            return outcome
        outcome["complete_profiles"] += 1
    return outcome


def run():
    global stair
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scalar", action="store_true")
    args = parser.parse_args()
    relands, _, controls = lip.controls()
    stair = relands.stair
    measured, original = restart.measured()
    prior = json.loads((PREVIOUS / "evidence.json").read_text())
    assert measured / P == 741.875
    assert not prior["admitted_chamber"] and prior["controls"]["terrain_sha256"] == controls["terrain_sha256"]
    steps, _ = lip.terrain()
    support = dict(steps)
    results, scalar_budget = scalar(support)
    grants = {48: round(prior["targeted_prior_Y48"] * P),
              64: max(round(prior["tail"]["X"] * P),
                      *(round(group["best"]["x"] * P) for group in results.values()))}
    output = dict(controls=controls, E072_trace_sha256=original["trace_sha256"],
                  scalar=results, scalar_checks=scalar_budget, bounds={y: x / P for y, x in grants.items()})
    if args.scalar:
        print(json.dumps(output, indent=2))
        return

    # At most 100 updates at the combined motion and correction cap cannot
    # take any supported root out of this west boundary. The east boundary
    # is the first possible ordinary roof release over the far edge.
    assert WEST < min(support[y] for y in HEIGHTS) - DEPTH * (40 + P)
    solid = lip.stairs.wall.solid
    assert all(solid(x + 3, 64) for x in range(768, EAST // P, P))
    assert solid(EAST // P + 2, 64) and not solid(EAST // P + 3, 64)
    output["same_height_geometry_checks"] = verify_stair_roots(scalar_budget)
    assert output["same_height_geometry_checks"] + scalar_budget["scalar"] <= 25_000
    budget = dict(forward=0, backward=0, updates=0, width=0)
    passes = []
    outcome = "closure pass limit"
    for _ in range(3):
        # A right-side ejection from a clear column at the full running cap
        # stops west of the granted maximum. Already blocked ground cannot
        # advance east while the next pre-side sample remains left of the inner probe.
        for y, x in grants.items():
            assert SIDE[y] - 1 + 40 - P <= x and x + 40 < SIDE[y] + 11 * P
        groups = [screen(y, grants, budget) for y in HEIGHTS]
        passes.append({"grants": {y: x / P for y, x in grants.items()}, "groups": groups})
        if any(group["inner"] for group in groups):
            outcome = "inner probe admitted"
            break
        if any(group["cut"] for group in groups):
            outcome = "partial pass"
            break
        new = dict(grants)
        for group in groups:
            for level, entry in group["extended"].items():
                new[level] = max(new[level], entry["post"])
        if new == grants:
            outcome = "stationary apart from head boundary" if any(group["head"] for group in groups) else "stationary"
            break
        grants = new
    print(json.dumps(output | dict(passes=passes, outcome=outcome, movement=budget), indent=2))


if __name__ == "__main__":
    run()
