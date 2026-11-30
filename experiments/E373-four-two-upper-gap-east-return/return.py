#!/usr/bin/env python3
"""Bound a walk-off and recontact after the first upper-gap landing."""

from collections import defaultdict
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E366-four-two-upper-gap-steering"))
import upper


PIXEL = 16
LAST = 6800
ADVANCES, WIDTH = 3_000_000, 200_000
WEST, EAST = 461 * PIXEL, 468 * PIXEL


def movement_options():
    result = {}
    for raw in range(-40, 41):
        # E342 grants the ordinary two-unit change, the walking-cap
        # drop, and the grounded low-speed skid on any update.
        following = set(range(max(-40, raw - 2), min(40, raw + 2) + 1))
        if abs(raw) >= 24:
            following.add(24 if raw > 0 else -24)
        elif abs(raw) < 11:
            following.update(range(-2, 3))
        result[raw] = tuple(sorted(following))
    return result


def segment(x0, x1, origin):
    return ((1 << (x1 - x0)) - 1) << (x0 - origin)


def shift(positions, raw):
    return positions << raw if raw >= 0 else positions >> -raw


def compare(root, force, date):
    horizon = LAST - date
    origin = root.x - 40 * horizon
    end_x = root.x + 40 * horizon + 1
    west = segment(origin, WEST, origin)
    open_gap = segment(WEST, EAST, origin)
    east = segment(EAST, end_x, origin)
    side = segment(467 * PIXEL, EAST + 40, origin)
    earliest_deep = None
    latest_shallow = 0
    for fraction in (0, 255):
        heights = upper.fall_samples(112, 0, 0, fraction, force, 12)
        deep = next(update for update, y in enumerate(heights, 1) if y >= 117)
        earliest_deep = deep if earliest_deep is None else min(earliest_deep, deep)
        latest_shallow = max(latest_shallow, deep - 1)

    options = movement_options()
    active = {("west", 0, root.motion[0]): 1 << (root.x - origin)}
    advances = peak = 0
    initial_land = first_west_drop = earliest_return = None
    bank_speeds = {}
    best = {}
    interruption = None
    final_date = date
    for frame in range(date + 1, LAST + 1):
        following = defaultdict(int)
        for (phase, departure, before), positions in active.items():
            for raw in options[before]:
                advances += positions.bit_count()
                if advances > ADVANCES:
                    interruption = dict(frame=frame, reason="advance limit")
                    break
                moved = shift(positions, raw)
                if phase == "west":
                    following["west", 0, raw] |= moved & west
                    following["outbound", frame, raw] |= moved & open_gap
                elif phase == "outbound" and frame - departure <= latest_shallow:
                    following["west", 0, raw] |= moved & west
                    following["outbound", departure, raw] |= moved & open_gap
                    landing = moved & east
                    if landing:
                        if initial_land is None:
                            initial_land = frame
                        bank_speeds.setdefault(frame, set()).add(raw)
                        following["east", 0, raw] |= landing
                elif phase == "east":
                    following["east", 0, raw] |= moved & east
                    west_drop = moved & open_gap
                    if west_drop:
                        if first_west_drop is None:
                            first_west_drop = frame
                        following["return", frame, raw] |= west_drop
                elif phase == "return":
                    following["return", departure, raw] |= moved & open_gap
                    following["east", 0, raw] |= moved & east
                    contact = moved & side
                    if raw >= 0 and frame - departure >= earliest_deep and contact:
                        x = origin + contact.bit_length() - 1 - PIXEL
                        projected = x + upper.model.maximum_motion(0, upper.shelf.CHECK - frame)
                        earliest_return = frame if earliest_return is None else earliest_return
                        key = frame, departure
                        if key not in best or best[key][0] < projected:
                            best[key] = projected, dict(frame=frame, departure=departure, post_x=x / PIXEL,
                                                        incoming_raw=raw, projected_x=projected / PIXEL)
            if interruption:
                break
        if interruption:
            break
        width = sum(value.bit_count() for value in following.values())
        peak = max(peak, width)
        if width > WIDTH:
            interruption = dict(frame=frame, reason="position limit")
            break
        active = {state: bits for state, bits in following.items() if bits}
        final_date = frame

    ranked = sorted(best.values(), key=lambda item: (-item[0], item[1]["frame"], item[1]["departure"]))
    # After 6800, even the farthest first contact from the open gap
    # cannot restore enough pace. The prior X is at most 467.9375,
    # one cap step adds 2.5, and the west correction takes one pixel.
    first_late = LAST + 1
    late_ceiling = EAST - 1 + 40 - PIXEL + upper.model.maximum_motion(0, upper.shelf.CHECK - first_late)
    assert late_ceiling < upper.shelf.TARGET
    return dict(first_bank=initial_land,
                first_bank_raw_range={frame: [min(values), max(values)] for frame, values in bank_speeds.items()},
                first_west_drop=first_west_drop, earliest_return=earliest_return,
                earliest_deep_age=earliest_deep, last_shallow_age=latest_shallow,
                advances=advances, peak=peak, last_complete=final_date, interruption=interruption,
                first_late_contact=first_late, late_pace_ceiling=late_ceiling / PIXEL,
                best_recontact=ranked[0][1] if ranked else None,
                qualifiers=[item[1] for item in ranked if item[0] >= upper.shelf.TARGET])


def main():
    start, _, _, controls = upper.controls()
    archive, _ = upper.carry.pin_samples(upper.MOVIE, upper.TRACE)
    bank = upper.shelf.observed(archive[6784])
    assert start.fall == bank.fall == 144
    assert bank.y == 112 and bank.state == 0 and bank.x == 7489 and bank.motion[0] == 40
    compared = compare(start, start.fall, upper.FIRST)
    print(json.dumps(dict(control=controls["upper"], bank=upper.model.position_summary(6784, bank),
                          comparison=compared), indent=2))


if __name__ == "__main__":
    main()
