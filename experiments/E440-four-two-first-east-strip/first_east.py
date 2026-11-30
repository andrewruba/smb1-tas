#!/usr/bin/env python3
"""Check the original NES second-strip first eastward contact from the E130 floor."""

import json
from collections import Counter
from functools import cache
from pathlib import Path
import sys
from time import monotonic


EXPERIMENTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS / "E423-four-two-late-first-deep-strip-reset"))
import late


D, R = late.D, late.R
PIXEL, CAP = late.PIXEL, late.CAP
START, BRIDGE, LAST_RESET = late.FIRST, late.BRIDGE, late.RESET_MAX
MIN_PRE_X = 852 * PIXEL
MIN_X = 784 * PIXEL
ORIGIN = 720 * PIXEL
MAX_CHECKS, MAX_PROBES, MAX_SECONDS = 12_000_000, 160_000, 90
MAX_GAP = 112 * PIXEL + PIXEL - 1
FULL_HOLD = R.restart(0, D.TIMER - 1)
MIN_PENDING = next(n for n in range(D.TIMER) if MAX_GAP + PIXEL * (1 + n) + FULL_HOLD >= R.CAMERA_GATE)
LAST_FIRST = LAST_RESET - MIN_PENDING


def bitspan(low, high):
    assert low >= ORIGIN
    return ((1 << (high - low + 1)) - 1) << (low - ORIGIN) if low <= high else 0


def shift(mask, delta):
    return mask << delta if delta >= 0 else mask >> -delta


def jump_class(speed):
    return 25 if abs(speed) >= 25 else 16 if abs(speed) >= 16 else 0


@cache
def speeds(previous, grounded):
    cap = CAP if grounded or abs(previous) >= 25 else 24
    choices = set(range(max(-cap, previous - 2), min(cap, previous + 2) + 1))
    if grounded and abs(previous) > 24:
        choices.add(24 if previous > 0 else -24)
    if grounded and abs(previous) < 11:
        choices.update(range(-2, 3))
    return tuple(sorted(choices))


def after_reset(x, first):
    # Reaching 132 needs at least five more moves before the last reset.
    # Give each a full eastward pixel. Delaying that reset costs a capped
    # recovery move and adds at most one capped move, so never helps pace.
    return x + PIXEL * (1 + MIN_PENDING) + R.restart(0, BRIDGE - first - MIN_PENDING)


class Screen:
    def __init__(self, tiles):
        self.terrain = D.Screen(tiles)
        self.started = monotonic()
        self.count = Counter()

    def work(self, name, n=1):
        self.count[name] += n
        if (self.count["position_transitions"] + self.count["scalar_transitions"] > MAX_CHECKS
                or self.count["probes"] > MAX_PROBES or monotonic() - self.started >= MAX_SECONDS):
            raise D.LimitReached(f"{name} exceeded comparison budget")

    @cache
    def tiles(self, frame, y, falling):
        result = [0] * 6
        hi = (D.FLOOR_X + CAP * (frame - START)) // PIXEL
        for x in range(MIN_X // PIXEL, hi + 1):
            self.work("probes")
            hit = self.terrain.probe(x, y, falling)
            result[hit] |= bitspan(x * PIXEL, (x + 1) * PIXEL - 1)
        return tuple(result)

    def advance(self, previous, grounded):
        arrivals = {}
        for raw, positions in previous.items():
            options = speeds(raw, grounded)
            self.work("position_transitions", len(options))
            for speed in options:
                arrivals[speed] = arrivals.get(speed, 0) | shift(positions, speed)
        return arrivals

    def scalar_advance(self, previous, grounded):
        arrivals = {}
        for raw, x in previous.items():
            options = speeds(raw, grounded)
            self.work("scalar_transitions", len(options))
            for speed in options:
                arrivals[speed] = max(x + speed, arrivals.get(speed, -1))
        return arrivals

    def grounded_roots(self):
        positions = {CAP: bitspan(D.FLOOR_X, D.FLOOR_X)}
        scalar = {CAP: D.FLOOR_X}
        roots = {}
        for frame in late.LAUNCHES:
            roots[frame] = positions, scalar
            positions = self.advance(positions, True)
            scalar = self.scalar_advance(scalar, True)
            assert all(positions[raw].bit_length() - 1 + ORIGIN == x for raw, x in scalar.items())
        return roots

    @cache
    def scalar_arc(self, cls, launch):
        previous = {speed: x for speed, x in self.roots[launch][1].items() if jump_class(speed) == cls}
        ceilings = {}
        for frame in range(launch, LAST_FIRST + 1):
            previous = self.scalar_advance(previous, False)
            choices = (x for raw, x in previous.items() if raw <= 0)
            ceilings[frame] = max(choices, default=-1)
        return ceilings

    def opening(self, cls, launch, arc):
        upper = self.scalar_arc(cls, launch)
        windows = {}
        for offset, (y, falling) in enumerate(arc):
            frame = launch + offset
            if frame > LAST_FIRST or falling and y >= 176:
                break
            feet = falling and 117 <= y <= 127
            side = 120 <= y <= 135
            if upper[frame] >= MIN_PRE_X and (feet or side and upper[frame] >= 862 * PIXEL):
                windows[frame] = upper[frame]
        if not windows:
            return {}
        self.count["profiles_with_scalar_windows"] += 1
        active = {speed: mask for speed, mask in self.roots[launch][0].items() if jump_class(speed) == cls}
        last_frame = max(windows)
        stops = {}
        for index, (y, falling) in enumerate(arc):
            frame = launch + index
            if frame > last_frame or not active:
                break
            clear, _, _, deep, east, west = self.tiles(frame, y, falling)
            next_low = max(ORIGIN, MIN_PRE_X - CAP * (last_frame - frame))
            room = bitspan(next_low, D.FLOOR_X + CAP * (frame - START))
            active_next = {}
            for speed, positions in self.advance(active, False).items():
                positions &= room
                if positions & bitspan(ORIGIN, MIN_X - 1):
                    raise D.LimitReached("reachable strip approach outside the checked columns")
                no_reset = clear | (east if speed > 0 else west if speed < 0 else 0)
                continuing = positions & no_reset
                if continuing:
                    active_next[speed] = continuing
                if speed <= 0 and frame in windows:
                    hits = (deep | east) & positions & bitspan(MIN_PRE_X, windows[frame])
                    if hits:
                        assert hits.bit_length() - 1 + ORIGIN <= upper[frame]
                        stops[frame] = stops.get(frame, 0) | hits
            active = active_next
            self.count["peak_speed_states"] = max(self.count["peak_speed_states"], len(active))
        return stops

    def report(self):
        assert MIN_PENDING == 5 and LAST_FIRST == 6955
        assert (255 + 21 * 456) // 256 < CAP <= (255 + 22 * 456) // 256
        assert all(2 * n <= PIXEL for n in range(1, MIN_PENDING + 1))
        assert MAX_GAP + PIXEL * MIN_PENDING + FULL_HOLD == 131 * PIXEL + 12
        self.roots = self.grounded_roots()
        profiles = tuple(late.profiles())
        union, best, tied = {}, {}, []
        interruption = None
        for cls, launch, arc, holds in profiles:
            try:
                contacts = self.opening(cls, launch, arc)
            except D.LimitReached as reason:
                interruption = dict(launch=launch, launch_class=cls, a_hold=holds, reason=str(reason))
                break
            self.count["profiles_complete"] += 1
            for frame, positions in contacts.items():
                union[frame] = union.get(frame, 0) | positions
                x = positions.bit_length() - 1 + ORIGIN
                pace = after_reset(x, frame)
                if pace >= R.PACE_GATE:
                    tied.append(dict(frame=frame, launch=launch, launch_class=cls, a_hold=holds,
                                     pre_x=x / PIXEL, bridge_x_upper=pace / PIXEL))
                if frame not in best or x > best[frame][0]:
                    best[frame] = x, dict(launch=launch, launch_class=cls, a_hold=holds,
                                          pre_x=x / PIXEL, bridge_x_upper=pace / PIXEL)
        return dict(bounds=dict(first_reset_latest=LAST_FIRST, final_reset_latest=LAST_RESET,
                                minimum_additional_moves=MIN_PENDING, phase_255_held_displacement=FULL_HOLD / PIXEL,
                                maximal_four_move_hold=(MAX_GAP + PIXEL * MIN_PENDING + FULL_HOLD) / PIXEL),
                    counts=dict(self.count), total_profiles=len(profiles), interruption=interruption,
                    first_east_by_date={frame: dict(**best[frame][1], positions=mask.bit_count())
                                        for frame, mask in sorted(union.items())}, qualifying=tied)


if __name__ == "__main__":
    controls, tiles = late.controls()
    print(json.dumps(dict(controls=controls, search=Screen(tiles).report()), sort_keys=True, indent=2))
