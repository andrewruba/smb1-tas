#!/usr/bin/env python3
"""Screen late first contacts with favorable ordinary movement and holds."""

from functools import cache
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E366-four-two-upper-gap-steering"))
import upper


PIXEL, CAP, FRICTION = 16, 40, 456
END, TARGET, GAP = 6843, 9026, 132 * PIXEL
HOLD, NORMAL_GAP, FRACTION = 15, 112, PIXEL - 1
START_GAP = 111 * PIXEL + FRACTION
START_X = {"deep or held floor": 468 * PIXEL + FRACTION, "west-side-only": 466 * PIXEL + FRACTION}
FIRST, LAST = 6790, 6794
MIN_CAP_AGE, MOVES, WIDTH = 22, 2_000_000, 250_000


@cache
def motion(age):
    return sum(min(CAP, (255 + FRICTION * update) // 256) for update in range(1, age + 1))


def after_block(gap, age):
    if age <= HOLD:
        return gap + motion(age)
    # Beyond expiration, ordinary scroll preserves an already-wide
    # integer gap or permits it to reach 112. Its fractional part
    # can finish anywhere in the containing pixel.
    held_integer = (gap + motion(HOLD)) // PIXEL
    return max(held_integer, NORMAL_GAP) * PIXEL + FRACTION


def recovery_bounds():
    _, _, _, controls = upper.controls()
    e365 = upper.carry.load(ROOT / "experiments/E365-four-two-lift-side-bound/evidence.json")
    e370 = upper.carry.load(ROOT / "experiments/E370-four-two-upper-gap-contact-partitions/evidence.json")
    assert (MIN_CAP_AGE * CAP - motion(MIN_CAP_AGE)) / PIXEL == e365["recovery_loss"] == 26.125
    assert motion(MIN_CAP_AGE) - motion(MIN_CAP_AGE - 1) == CAP
    assert motion(MIN_CAP_AGE - 1) - motion(MIN_CAP_AGE - 2) < CAP
    assert e370["bounds"]["no_reset_post_x"] * PIXEL == START_X["deep or held floor"]
    source = upper.gap.PREVIOUS / "candidates/upper-gap-contact.fm2"
    samples, trace = upper.carry.pin_samples(source, upper.gap.ARCHIVE / "pinned-gap")
    first, last = 6787, max(samples)
    raw = samples[first]
    assert raw[0x57] == 0 and raw[0x785] == 16
    base_x = upper.carry.x16(raw)
    base_gap = base_x - upper.carry.camera(raw) * PIXEL
    assert base_x <= START_X["deep or held floor"] and base_gap <= START_GAP
    checks, resets = 0, []
    for frame in range(first + 1, last + 1):
        current = samples[frame]
        x = upper.carry.x16(current)
        separation = x - upper.carry.camera(current) * PIXEL
        age = frame - first
        if current[0x57] == 0 and current[0x785] == 16:
            east = not bool(current[0x490] & 2)
            if east:
                bound_x = base_x + motion(age - 1) + PIXEL
                bound_gap = after_block(base_gap, age - 1) + PIXEL
            else:
                bound_x = base_x + motion(age) - PIXEL
                bound_gap = after_block(base_gap, age) - PIXEL
            resets.append(dict(frame=frame, east=east))
            assert x <= bound_x and separation <= bound_gap, (frame, x, separation, bound_x, bound_gap)
            first, base_x, base_gap = frame, x, separation
        else:
            assert x <= base_x + motion(age), frame
            assert separation <= after_block(base_gap, age), frame
        checks += 1
    return dict(earlier_approach=controls, recovery_checks=checks, source_sha256=upper.carry.digest(source),
                trace_sha256=trace, resets=resets)


def frontier(layer):
    greatest = -10_000
    for gap, (position, path) in sorted(layer.items(), reverse=True):
        if position > greatest:
            greatest = position
            yield gap, position, path


def award(layers, date, gap, position, path):
    old = layers[date].get(gap)
    if old is None or position > old[0]:
        layers[date][gap] = position, path


def screen(frame, start, moves):
    horizon = END - frame
    layers = [{} for _ in range(horizon + 1)]
    award(layers, 0, START_GAP, start, ())
    closest, checked, peak = None, 0, 0
    for date in range(horizon - MIN_CAP_AGE + 1):
        for separation, position, path in frontier(layers[date]):
            age = horizon - date
            last_gap, last_x = after_block(separation, age), position + motion(age)
            if last_gap >= GAP and (closest is None or last_x > closest[0]):
                closest = last_x, last_gap, (*path, (age, "run"))
            latest_reset = horizon - MIN_CAP_AGE
            for ordinary in range(latest_reset - date + 1):
                block_gap, block_x = after_block(separation, ordinary), position + motion(ordinary)
                if ordinary:
                    award(layers, date + ordinary, block_gap - PIXEL, block_x - PIXEL, (*path, (ordinary, "west")))
                    checked += 1
                if date + ordinary < latest_reset:
                    award(layers, date + ordinary + 1, block_gap + PIXEL, block_x + PIXEL, (*path, (ordinary, "east")))
                    checked += 1
                if checked > moves:
                    return dict(complete=False, reason="transitions", checks=checked - 1, peak=peak)
        peak = max(peak, len(layers[date]))
        if peak > WIDTH:
            return dict(complete=False, reason="width", checks=checked, peak=peak)
    return dict(complete=True, checks=checked, peak=peak,
                greatest_x=closest[0] / PIXEL if closest else None,
                generous_gap=closest[1] / PIXEL if closest else None,
                selected_blocks=closest[2] if closest else None,
                eligible=bool(closest and closest[0] >= TARGET))


def immediate_patterns(frame, start):
    """List every reset schedule that fits the displacement and gap budget."""
    horizon = END - frame
    allotment = start + motion(horizon) - TARGET
    possible = [(0, 0, START_GAP, ())]
    accepted, checked = [], 0
    while possible:
        elapsed, loss, gap, path = possible.pop()
        if after_block(gap, horizon - elapsed) >= GAP:
            accepted.append(path)
        latest = horizon - MIN_CAP_AGE - elapsed
        for n in range(latest + 1):
            # Relative to preserving cap, each closed block spends the
            # corresponding amount of the allowance before the final run.
            block_loss = n * CAP - motion(n)
            checked += 2
            if n and loss + block_loss + PIXEL <= allotment:
                possible.append((elapsed + n, loss + block_loss + PIXEL, after_block(gap, n) - PIXEL,
                                 (*path, (n, "west"))))
            east_loss = block_loss + CAP - PIXEL
            if n < latest and loss + east_loss <= allotment:
                possible.append((elapsed + n + 1, loss + east_loss, after_block(gap, n) + PIXEL,
                                 (*path, (n, "east"))))
            # CAP - next speed is never negative, so these costs
            # cannot shrink in the remaining longer blocks.
            if loss + min(block_loss + PIXEL, east_loss) > allotment:
                break
    return dict(extra_loss_allowed=allotment / PIXEL, checked=checked, accepted=sorted(set(accepted)))


def fall(phase):
    y, speed, force, fraction = phase
    whole, fraction = divmod(fraction + force, 256)
    y += speed + whole
    whole, force = divmod(force + 144, 256)
    speed += whole
    if speed >= 4 and force >= 128:
        speed, force = 4, 0
    return y, speed, force, fraction


def geometry(patterns):
    assert patterns["accepted"] == [((0, "east"),) * 7]
    _, tiles, _, _ = upper.controls()
    for row in (144, 160):
        assert tiles[464, row] == 0 and tiles[480, row] == 0x52
    # The locked first departure cannot occur before 6782. This
    # leaves at most eight actual falling updates by 6790.
    observed = set()
    advances = 0
    for fraction in range(256):
        phase = 112, 0, 0, fraction
        for age in range(1, FIRST - 6782 + 1):
            phase = fall(phase)
            if phase[0] >= 117:
                observed.add(phase)
            advances += 1
    assert (min(v[0] for v in observed), max(v[0] for v in observed), min(v[1] for v in observed)) == (117, 128, 2)
    # All seven requested moves are themselves resets. There is no
    # signed leftward move faster than 2/16 from raw zero before
    # an east reset, so after each the player advances to the east.
    first_possible_x = 467 * PIXEL - 2
    last_possible_pre_x = START_X["deep or held floor"] + 6 * PIXEL
    assert first_possible_x // PIXEL + 2 >= 464  # No left probe into X448.
    assert last_possible_pre_x // PIXEL + 2 < 480  # Nor a left probe into X480.
    # With neither side probe able to drive east, only descending
    # deep feet can do so. Grant the weakest initial fall and phase.
    weakest = (117, 2, 0, 0)
    steps = []
    for _ in range(4):
        weakest = fall(weakest)
        steps.append(weakest[0])
        advances += 1
    assert steps[-1] >= 128
    return dict(checked_vertical_updates=advances, reaching_phases=len(observed),
                approach_assumptions=dict(a_released=True, prior_reset=False, first_departure_at_or_after=6782,
                                          earliest_height=112, falling_force=144, initial_fractions=256),
                starting_height=[117, 128], minimum_initial_fall_speed=2,
                last_possible_pre_x=last_possible_pre_x / PIXEL,
                lowest_initial_fall_heights=steps, maximum_consecutive_deep_east_moves=3,
                required_consecutive_east_moves=7, eligible=False)


def main():
    controls = recovery_bounds()
    total = 0
    cases = {}
    for name, x in START_X.items():
        rows = {}
        for frame in range(FIRST, LAST + 1):
            row = screen(frame, x, MOVES - total)
            total += row["checks"]
            rows[frame] = row
        cases[name] = rows
    eligible = [(name, f) for name, rows in cases.items() for f, result in rows.items() if result["eligible"]]
    details = None
    if eligible:
        assert eligible == [("deep or held floor", FIRST)]
        patterns = immediate_patterns(FIRST, START_X["deep or held floor"])
        details = dict(patterns=patterns, geometry=geometry(patterns))
    relaxation = dict(initial_raw_speed=0, initial_hold_timer=16, maximum_held_updates=HOLD,
                      initial_gap=START_GAP / PIXEL, start_x_by_contact={k: v / PIXEL for k, v in START_X.items()},
                      friction=FRICTION, force_denominator=256, maximum_starting_force=255,
                      terminal_raw_speed=CAP, minimum_updates_from_reset_to_cap=MIN_CAP_AGE,
                      camera_floor_without_hold=NORMAL_GAP, support_granted=True)
    print(json.dumps(dict(controls=controls, relaxation=relaxation, cases=cases, total_checks=total,
                          surviving_date=details),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
