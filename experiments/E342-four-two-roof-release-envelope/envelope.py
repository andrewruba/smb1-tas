#!/usr/bin/env python3
"""Screen the no-jump 4-2 roof release position and speed envelope."""

import argparse
from functools import lru_cache
from itertools import chain
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPERIMENTS = ROOT / "experiments"
OUT = ROOT / "local/experiments/E342"
sys.path[:0] = [str(EXPERIMENTS / name) for name in (
    "E206-four-two-intermediate-roof-phase",
    "E266-four-two-roof-release-composition",
    "E336-four-two-high-wall-return-bound",
)]
import compose
import falls
import return_bound


roof, corner = compose.roof, compose.corner
DEPARTURES = range(7626, 7636)
PROFILES = (248, 0)
LIMIT, LAYER_LIMIT = 12_000_000, 50_000
CAP, AIR_CAP, EDGE, WALL = 40, 24, roof.EDGE, 979 * 16


def force_profile(initial):
    y, speed, force, fraction = 32, 0, 0, initial
    states = []
    while y < 128:
        whole, fraction = divmod(fraction + force, 256)
        y += speed + whole
        whole, force = divmod(force + 144, 256)
        speed += whole
        if speed >= 4 and force >= 128:
            speed, force = 4, 0
        states.append((y, speed, force, fraction))
    signature = tuple(((y + 32) // 16, (y + 24) // 16, y % 16 < 5, y < 56, y <= 132)
                      for y, *_ in states)
    assert signature == falls.signature(initial)[:len(states)]
    return states


def ground_choices(speed):
    ordinary = range(max(-CAP, speed - 2), min(CAP, speed + 2) + 1)
    if speed >= AIR_CAP:
        return chain(ordinary, (AIR_CAP,))
    if speed <= -AIR_CAP:
        return chain(ordinary, (-AIR_CAP,))
    if abs(speed) < 11:
        return chain(ordinary, range(-2, 3))
    return ordinary


def ground_limits(start, start_x):
    frontier = {speed: start_x for speed in range(-CAP, CAP + 1)}
    released = {}
    for f in range(start + 1, max(DEPARTURES) + 1):
        possible = set()
        following = {}
        for speed, x in frontier.items():
            for advanced in ground_choices(speed):
                if f in DEPARTURES and advanced > 0:
                    for preceding in range(EDGE - advanced, min(x, EDGE - 1) + 1):
                        possible.add((preceding + advanced, advanced))
                moved = min(x + advanced, EDGE - 1)
                if advanced not in following or moved > following[advanced]:
                    following[advanced] = moved
        frontier = following
        if f in DEPARTURES:
            released[f] = possible
    return released


def tiles_at(tiles, x, y, offsets):
    whole = x // 16
    return any(tiles[(whole + offset) // 16, y] for offset in offsets)


def collision(x, raw, y, tiles):
    if x >= WALL:
        return ((x, raw, "wall"),)
    if tiles_at(tiles, x, (y + 32) // 16, (3, 12)):
        if y % 16 >= 5:
            if raw == 0:
                return ((x - 16, 0, "air"), (x + 16, 0, "air"))
            return ((x - 16 if raw > 0 else x + 16, 0, "air"),)
        y &= 240
        contact = "roof" if y == 32 else "support"
    else:
        contact = "air" if y < 128 else "bypass"
    if tiles_at(tiles, x, (y + 24) // 16, (2,)):
        if raw <= 0:
            return ((x + 16, 0, contact),)
    elif tiles_at(tiles, x, (y + 24) // 16, (13,)):
        if raw >= 0:
            return ((x - 16, 0, contact),)
    return ((x, raw, contact),)


@lru_cache(maxsize=None)
def return_allowance(speed, length):
    speed = min(0, speed)
    # A one-pixel correction may replace a smaller west step. Keep
    # the better velocity anyway, which only improves this allowance.
    return sum(min(-16, max(-CAP, speed - 2 * step)) for step in range(1, length + 1))


class Envelope:
    def __init__(self, tiles, wall_deadline):
        self.tiles = tiles
        self.wall_deadline = wall_deadline
        self.advances = 0
        self.widest = 0
        self.first_date = min(DEPARTURES)
        self.contacts = lru_cache(maxsize=250_000)(
            lambda x, speed, y: collision(x, speed, y, self.tiles)
        )

    def moves(self, x, raw, y):
        for advanced in range(max(-AIR_CAP, raw - 2), min(CAP, raw + 2) + 1):
            self.advances += 1
            if self.advances > LIMIT:
                raise RuntimeError(f"Movement limit exceeded with {x=}, {raw=}, {y=}")
            yield from self.contacts(x + advanced, advanced, y)

    def profile(self, fraction, roots):
        vertical = force_profile(fraction)
        layers = [roots]
        for y, *_ in vertical:
            following = {(x, raw) for before_x, before_raw in layers[-1]
                         for x, raw, contact in self.moves(before_x, before_raw, y) if contact == "air"}
            self.widest = max(self.widest, len(following))
            if self.widest > LAYER_LIMIT:
                raise RuntimeError(f"State limit exceeded with {fraction=}, {y=}")
            layers.append(following)
        assert not layers[-1]
        preferred = {}
        wall_possible = set()
        for depth in range(len(vertical) - 1, -1, -1):
            y = vertical[depth][0]
            date = self.first_date + depth + 1
            updates = roof.DEADLINE - date
            assert updates - (max(DEPARTURES) - self.first_date) >= 20
            earlier = {}
            earlier_wall = set()
            for state in layers[depth]:
                options = []
                for moved, speed, contact in self.moves(*state, y):
                    if contact == "roof":
                        continue
                    if contact == "wall":
                        earlier_wall.add(state)
                        continue
                    if contact == "air":
                        next_state = moved, speed
                        if next_state in wall_possible:
                            earlier_wall.add(state)
                        if next_state in preferred:
                            options.append(preferred[next_state])
                    else:
                        projected = moved + return_allowance(speed, updates)
                        options.append((projected, date, moved, speed, contact))
                if options:
                    earlier[state] = min(options)
            preferred = earlier
            wall_possible = earlier_wall
        self.contacts.cache_clear()
        return preferred, wall_possible

    def cohort(self, frame, roots, outcomes):
        preferred, wall_possible = outcomes
        best, survivors = None, []
        offset = frame - self.first_date
        for root in sorted(roots):
            options = []
            if root in preferred:
                x, contact_date, moved, speed, contact = preferred[root]
                options.append((x + offset * CAP, contact_date + offset, moved, speed, contact))
            if root in wall_possible:
                options.append((self.wall_deadline, 7635, WALL - 16, 0, "wall-allowance"))
            if options:
                chosen = min(options)
                if best is None or chosen < best:
                    best = chosen
                if chosen[0] <= roof.MOUTH:
                    survivors.append(root)
        names = ("projected_x16", "at_frame", "x16", "raw_speed", "contact")
        return dict(roots=len(roots), best=dict(zip(names, best)) if best else None, qualifiers=survivors)


def verified_setup():
    clean, original_tiles, trace_hash = roof.control()
    validations = corner.validate(original_tiles, clean)
    archive = return_bound.evidence()
    assert archive["trace_sha256"] == trace_hash
    assert (archive["opening_x"], archive["earliest_wall_update"]) == (62.0625, 7635)
    roof_x = int(archive["opening_x"] * 16) + (roof.CAP - return_bound.OPEN) * CAP
    assert roof_x == roof.position(clean[roof.CAP]) == 15073
    tiles = {(x // 16, y // 16): clean[roof.CAP][(0x500 if (x // 16) % 32 < 16 else 0x5D0)
                                                   + (x // 16) % 16 + y - 32]
             for x in range(864, 1024, 16) for y in range(32, 240, 16)}
    stock = corner.pose(clean[7631])
    assert stock[0] == EDGE and stock[1][0] > 0 and stock[2:] == (2, 32, 0, 0, 248, 255)
    for frame in range(7632, 7660):
        before = corner.pose(clean[frame - 1])
        after = corner.pose(clean[frame])
        x, h, _, y, vy, force, fraction, _ = before
        new_h = corner.lateral(h, clean[frame][0x6FC] & 3, before[-1])
        assert abs(new_h[0] - h[0]) <= 2
        rise, fraction = divmod(fraction + force, 256)
        options = collision(x + new_h[0], new_h[0], y + vy + rise, tiles)
        assert any((moved, speed) == (after[0], after[1][0]) for moved, speed, _ in options), frame
    groups = {falls.signature(fraction) for fraction in range(256)}
    assert groups == {falls.signature(fraction) for fraction in PROFILES}
    # The first seven retreat updates cannot reach within a side
    # probe of any pipe or roof, even at the relaxed rate of two
    # raw units per update. At all ordinary drop heights, any
    # remaining western side correction must come from the wall.
    first_seven_x = 978 * 16 - sum(2 * step for step in range(1, 8))
    assert first_seven_x / 16 == 974.5
    for x in (960, 976):
        assert not any(tiles[x // 16, y // 16] for y in range(32, 208, 16))
    assert (archive["deadline_x_floor"], archive["miss_pixels"]) == (814.25, 1.3125)
    return clean, tiles, roof_x, stock, validations | {
        "trace_sha256": trace_hash,
        "terrain_sha256": archive["terrain"]["columns_sha256"],
        "whole_roof_fraction_profiles": len(groups),
        "stock_geometry_updates": 28,
        "wall_projection": archive["deadline_x_floor"],
        "first_seven_wall_retreat_x_floor": first_seven_x / 16,
    }


def screen():
    clean, tiles, roof_x, stock, checks = verified_setup()
    allowed = ground_limits(roof.CAP, roof_x)
    # This additional comparison grants the same ground move types
    # from the earlier locked cap, limiting late low-speed states
    # without relying on a stored force or a specific coast input.
    earlier = ground_limits(roof.BRANCH, roof.position(clean[roof.BRANCH]))
    assert all(earlier[f] <= allowed[f] for f in DEPARTURES)
    assert (stock[0], stock[1][0]) in earlier[7631]
    comparison = Envelope(tiles, int(checks["wall_projection"] * 16))
    outcomes = {p: comparison.profile(p, set().union(*allowed.values())) for p in PROFILES}
    cohorts = {}
    for f in DEPARTURES:
        profiles = {p: comparison.cohort(f, allowed[f], outcomes[p]) for p in PROFILES}
        tighter = {p: comparison.cohort(f, earlier[f], outcomes[p]) for p in PROFILES}
        cohorts[f] = dict(roots_at_7620=len(allowed[f]), roots_at_lock=len(earlier[f]), profiles=profiles,
                          ground_from_lock=tighter)
        print(f"{f}: {sum(len(v['qualifiers']) for v in profiles.values())} broad and "
              f"{sum(len(v['qualifiers']) for v in tighter.values())} tighter qualifiers",
              file=sys.stderr, flush=True)
    picked = {(f, p): len(profiles["profiles"][p]["qualifiers"])
              for f, profiles in cohorts.items() for p in PROFILES}
    return dict(checks=checks, cohorts=cohorts, advances=comparison.advances, widest_layer=comparison.widest,
                qualifiers=sum(picked.values()), later_qualifiers=sum(v for (f, _), v in picked.items() if f >= 7633))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen"))
    if parser.parse_args().stage == "check":
        print(json.dumps(verified_setup()[-1], indent=2))
        return
    print(json.dumps(screen(), indent=2))


if __name__ == "__main__":
    main()
