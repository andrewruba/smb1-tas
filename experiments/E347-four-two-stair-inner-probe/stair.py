#!/usr/bin/env python3
"""Screen the west entrance to the original 4-2 warp chamber."""

import argparse
from functools import cache
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E310-four-two-early-main-roof"))
import stairs

OUT = ROOT / "local/experiments/E347"
LAUNCH_FRAME = 7534
WEST, PRE_FACE, EAST = 704 * 16, 739 * 16, 784 * 16
PROBE = 766 * 16
CAP, WIDTH = 12_000_000, 200_000
# Starting below X739, a full cap update and a one-pixel correction
# can leave at most X740.4375 beyond the first blocked side sample.
GROUND_STOP = PRE_FACE - 1 + 40 - 16
CLASSES = (("running", 25, 40), ("walking", 16, 24), ("standing", 0, 24))


def controls():
    tile_hash = stairs.setup_terrain()
    ordinary, main_trace = stairs.parent()
    movie = stairs.RETAINED / "early-main-roof.fm2"
    sample, tap_trace = stairs.pinned(stairs.OUT / "fceux-pilot-001", movie, 7533, 7560)
    lower = stairs.pose(sample[LAUNCH_FRAME])
    assert (lower.x, lower.y, lower.state, lower.motion[0]) == (11633, 64, 0, 40)
    paths = (
        ("E113", "fceux-contact-001", "E113-four-two-shallow-stair-apex", "shallow-stair-contact", 7539, 7563),
        ("E252", "descent-depth-fceux", "E252-four-two-shallow-stair-rebound", "descent-depth", 7554, 7561),
    )
    matching = {}
    probe_checks = 0
    for name, folder, experiment, stem, start, end in paths:
        retained = ROOT / "experiments" / experiment / "candidates" / f"{stem}.fm2"
        rows, digest = stairs.pinned(ROOT / "local/experiments" / name / folder, retained, start, end)
        for frame in range(start + 1, end + 1):
            assert stairs.wall.step(stairs.pose(rows[frame - 1]), rows[frame][0x6FC]) == stairs.pose(rows[frame]), frame
            old, actual = (stairs.pose(rows[index]) for index in (frame - 1, frame))
            if old.state and old.vy >= 0 and 37 <= old.y < 48:
                args = stairs.wall.horizontal.input_class(rows[frame][0x6FC], False, False)
                movement = stairs.wall.horizontal_move(old.motion, args, old.sides)
                y = old.y + old.vy + (old.fraction + old.force) // 256
                after, _, support = inspect_after(old.x + movement[0], movement[0], movement[4], 24, y, True)
                assert (after[0], after[1], support) == (actual.x, actual.motion[0], actual.state == 0)
                probe_checks += 1
        reach = max(stairs.pose(value).x for value in rows.values() if 37 <= value[0xce] <= 47)
        matching[name] = dict(updates=end - start, maximum_deep_x=reach / 16, trace_sha256=digest)
    for frame in range(7534, 7561):
        assert stairs.wall.step(stairs.pose(sample[frame - 1]), sample[frame][0x6FC]) == stairs.pose(sample[frame]), frame
    assert len(ordinary) > 160
    return lower, dict(terrain_sha256=tile_hash, e122_trace_sha256=main_trace,
                       lower_stair_trace_sha256=tap_trace, lower_stair_checked=27, contacts=matching,
                       probe_updates=probe_checks)


def vertical(cache_value, held):
    speed, rise, fall = ((-5, 40, 144) if cache_value >= 25 else
                         (-4, 30, 96) if cache_value >= 16 else (-4, 32, 112))
    y, force, fraction = 64, 0, 0
    arc = []
    for update in range(1, 65):
        gravity = rise if update <= held and speed < 0 else fall
        carry, fraction = divmod(fraction + force, 256)
        y += speed + carry
        carry, force = divmod(force + gravity, 256)
        speed += carry
        if speed >= 4 and force >= 128:
            speed, force = 4, 0
        arc.append((y, speed >= 0))
        if speed >= 0 and y >= 68:
            break
    return tuple(arc)


@cache
def probes(x, y, falling):
    look = stairs.wall.solid
    if not falling and 16 <= y < 207 and y % 16 >= 4 and look(x + 8, y + 18):
        return "head", None, None
    if falling and 0 <= y < 207 and (look(x + 3, y + 32) or look(x + 12, y + 32)):
        if y % 16 >= 5:
            return "deep", None, None
        y &= 240
        state = "support"
    else:
        state = "air"
    direction = 2 if 8 <= y < 207 and look(x + 2, y + 24) else (
        1 if 8 <= y < 207 and look(x + 13, y + 24) else 0)
    return state, y, direction


def roots(origin, speed_cap):
    unimpeded = {(x + speed, speed, 1 if speed > 0 else 2, speed_cap)
                 for x in range(origin, PRE_FACE)
                 for speed in range(-speed_cap, speed_cap + 1) if speed}
    unimpeded.update((x, 0, direction, speed_cap)
                     for x in range(origin, PRE_FACE) for direction in (1, 2))
    unimpeded.update((x + speed, speed, 1 if speed >= 0 else 2, 24)
                     for x in range(PRE_FACE, GROUND_STOP + 1) for speed in range(-2, 3))
    return unimpeded


def inspect_after(x, speed, moving, cap, y, falling):
    surface, touched_y, side = probes(x // 16, y, falling)
    if surface == "head":
        return None, False, False
    if surface == "deep":
        side = moving
    inner = side == 2 and surface != "deep" and touched_y >= 48 and x >= PROBE
    if side == 1 and speed >= 0:
        x, speed, cap = x - 16, 0, 24
    elif side == 2 and speed <= 0:
        x, speed, cap = x + 16, 0, 24
    return (x, speed, moving, cap), inner, surface == "support"


def reverse_geometry(arc):
    """Grant any displacement and legal correction sign before the probe."""
    target = set()
    allowed = []
    examined = 0
    for y, falling in reversed(arc):
        candidates = set()
        for x in range(WEST, EAST):
            examined += 1
            surface, touched_y, side = probes(x // 16, y, falling)
            if surface == "head":
                continue
            if side == 2 and touched_y >= 48 and x >= PROBE:
                candidates.add(x)
                continue
            if surface == "support":
                continue
            if x in target or (surface == "deep" or side == 1) and x - 16 in target or (
                    surface == "deep" or side == 2) and x + 16 in target:
                candidates.add(x)
        allowed.append(candidates)
        target.clear()
        right = WEST - 1
        for center in sorted(candidates):
            last = min(EAST - 1, center + 40)
            target.update(range(max(WEST, right + 1, center - 40), last + 1))
            right = last
    return allowed[::-1], examined


def screen(origin, limit, completed):
    moves = geometry_checks = 0
    entries, results = [], {}
    for name, cache_value, speed_cap in CLASSES:
        profiles = {}
        for held in range(1, 33):
            profiles.setdefault(vertical(cache_value, held), []).append(held)
        offset = completed.get(name, 0)
        if offset == len(profiles):
            continue
        max_peak, best, contact_best, class_moves = 0, None, None, 0
        capacity = None
        tested = 0
        ordered = sorted(profiles.items(), key=lambda pair: (abs(min(y for y, _ in pair[0]) - 37), pair[1][0]))
        initial = roots(origin, speed_cap)
        for arc, holds in ordered[offset:]:
            allowed, examined = reverse_geometry(arc)
            geometry_checks += examined
            active = initial
            found = False
            for update, (y, falling) in enumerate(arc, 1):
                following = set()
                lane = allowed[update - 1]
                # The grounded-to-air update is already included in roots().
                if update == 1:
                    candidates = {state for state in active if state[0] in lane}
                else:
                    candidates = {(x + speed, speed, 1 if speed > 0 else 2 if speed < 0 else moving, cap)
                                  for x, previous, moving, cap in active
                                  for speed in range(max(-cap, previous - 2), min(cap, previous + 2) + 1)
                                  if x + speed in lane}
                if class_moves + len(candidates) > limit or len(candidates) > WIDTH:
                    capacity = dict(holds=holds, update=update, states=len(candidates))
                    break
                moves += len(candidates)
                class_moves += len(candidates)
                for before in sorted(candidates):
                    if not WEST <= before[0] < EAST:
                        continue
                    after, inner, support = inspect_after(*before, y, falling)
                    if after is None:
                        continue
                    deepest = falling and 37 <= y <= 47 and (best is None or after[0] > best[0])
                    high_step = support and 48 <= y <= 52 and (contact_best is None or after[0] > contact_best[0])
                    if deepest or high_step or inner:
                        report = dict(x=after[0] / 16, before_x=before[0] / 16, y=y, update=update,
                                      holds=holds, speed=after[1], grounded=support, speed_class=name)
                        if deepest:
                            best = after[0], report
                        if high_step:
                            contact_best = after[0], report
                        if inner:
                            entries.append(report)
                            found = True
                            break
                    if not support:
                        following.add(after)
                max_peak = max(max_peak, len(following))
                active = following
                if found or not active:
                    break
            if capacity:
                break
            tested += 1
        results[name] = dict(profiles=len(profiles), advances=class_moves, peak=max_peak,
                             tested=tested, interrupted=capacity,
                             best_inward_depth=best[1] if best else None,
                             best_high_step=contact_best[1] if contact_best else None)
        if offset:
            results[name]["already_tested"] = offset
    return dict(advances=moves, geometry_checks=geometry_checks, results=results, passing=entries)


def report(control_checks):
    stages = {}
    covered = dict.fromkeys((name for name, _, _ in CLASSES), 0)
    for label in ("classes", "remaining", "long-running"):
        receipt = json.loads((OUT / f"{label}.json").read_text())
        assert all(control_checks[key] == value for key, value in receipt["controls"].items())
        current = receipt["screen"]
        for name, result in current["results"].items():
            assert result.get("already_tested", 0) == covered[name]
            covered[name] += result["tested"]
        assert not current["passing"]
        stages[label] = current
    assert set(covered.values()) == {32}
    return dict(controls=control_checks, stages=stages, covered=covered,
                total_advances=sum(stage["advances"] for stage in stages.values()),
                total_geometry_checks=sum(stage["geometry_checks"] for stage in stages.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-advances", type=int, default=CAP)
    parser.add_argument("--remaining", type=Path, action="append", default=[],
                        help="resume after the completed profiles in previous reports")
    parser.add_argument("--report", action="store_true", help="check and combine completed tranches")
    args = parser.parse_args()
    assert 0 < args.max_advances <= CAP
    completed = {}
    for previous_path in args.remaining:
        previous = json.loads(previous_path.read_text())["screen"]["results"]
        for name, result in previous.items():
            count = result["tested"] + result.get("already_tested", 0)
            completed[name] = max(completed.get(name, 0), count)
    start, samples = controls()
    if args.report:
        print(json.dumps(report(samples), indent=2))
        return
    result = screen(start.x, args.max_advances, completed)
    print(json.dumps(dict(controls=samples, screen=result), indent=2))


if __name__ == "__main__":
    main()
