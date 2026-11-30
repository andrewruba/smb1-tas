#!/usr/bin/env python3
"""Bound later first deep-foot holds in the stock second-brick-strip geometry."""

from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
import sys


EXPERIMENTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS / "E416-four-two-first-deep-strip-reset"))
import exact


D = exact.deep
R = D.restart
G = D.GEOMETRY
PIXEL, CAP = D.PIXEL, D.CAP
FIRST, BRIDGE = D.FIRST, D.BRIDGE
FIRST_MIN, FIRST_MAX, RESET_MAX = 6943, 6953, 6960
LAUNCHES = range(6922, 6945)
MIN_FOOT = 852 * PIXEL
MIN_TERRAIN_X, MAX_TERRAIN_X = 784, 944
BIT_ORIGIN = MIN_TERRAIN_X * PIXEL


def tile(ram, x, y):
    index = x // 16 % 32
    base = 0x500 if index < 16 else 0x5D0
    return ram[base + index % 16 + y - 32]


def controls():
    early, previous_tiles = D.verified_controls()
    root = exact.pinned("E130/fceux-fast-descent-001", G.MOVIE)[FIRST]
    thin = exact.pinned(G.CONTROLS[0][0], G.CONTROLS[0][1])
    example = "E163-four-two-second-strip-facing/candidates/both-facing-hold.fm2"
    walking = exact.pinned("E163/fceux-hold-001", EXPERIMENTS / example)
    east = exact.pinned("E130/fceux-fast-far-floor-001",
                        EXPERIMENTS / "E130-four-two-shelf-descent/candidates/fast-far-floor.fm2")

    def state(trace, frame):
        observed = G.observed(trace[frame])
        return tuple(observed[key] for key in ("x", "y", "speed", "camera", "timer"))

    assert state(walking, 6950) == (855.75, 117, 0, 744, 16)
    assert state(walking, 6959) == (864.6875, 133, 0, 744, 16)
    assert state(walking, 6974) == (876.375, 176, 22, 744, 1)
    assert state(walking, 6982) == (889.4375, 176, 29, 757, 0)
    assert all(walking[frame][0x490] == 253 and walking[frame][0x785] == 16
               for frame in range(6951, 6960))
    assert R.restart(0, 15) == 221
    assert 16 * 112 - 1 + 6 * 16 + 221 < R.CAMERA_GATE
    assert min(40, (255 + 456 * 21) // 256) == 38
    assert min(40, (255 + 456 * 22) // 256) == 40
    assert R.restart(0, 23) + round(864.6875 * 16) == round(896.0625 * 16)
    assert (FIRST_MAX - 9, BRIDGE - 22, RESET_MAX - 7) == (max(LAUNCHES), RESET_MAX, FIRST_MAX)
    assert (root[0x33], root[0x45], root[0x57], root[0x700], root[0x490]) == (1, 1, 40, 40, 255)

    indexes = tuple(product(range(MIN_TERRAIN_X, MAX_TERRAIN_X + 1, 16), range(32, 225, 16)))
    tiles = {key: tile(root, *key) for key in indexes}
    assert all(tiles[key] == value for key, value in previous_tiles.items())
    assert set(tiles.values()) <= {0, 0x52, 0x54, 0xC0, 0xC1}
    for ram in (thin[6943], thin[6960], walking[6950], walking[6959], east[6945], east[6950]):
        assert all(tile(ram, *key) == value for key, value in tiles.items())
    assert [tiles[x, 144] for x in range(864, 945, 16)] == [0xC0, 0xC1, 0xC0, 0, 0, 0]
    assert all(tiles[x, 208] == 0x54 for x in range(784, 912, 16))
    assert tiles[912, 208] == 0
    assert all(tiles[x, 192] == 0 for x in range(784, 945, 16))
    return dict(prg_sha256=early["prg_sha256"], tile_cells=len(tiles), tile_frame_checks=6,
                thin_strip=early["thin_strip"],
                walking={frame: state(walking, frame) for frame in (6950, 6959, 6974, 6982)},
                restart=dict(last_first=FIRST_MAX, last_reset=RESET_MAX, held_displacement=13.8125,
                             raw40_updates=22, minimum_contact_gap=7)), tiles


def span(low, high):
    if low > high:
        return 0
    assert low >= BIT_ORIGIN
    return ((1 << (high - low + 1)) - 1) << (low - BIT_ORIGIN)


def points(mask):
    while mask:
        bit = mask & -mask
        yield BIT_ORIGIN + bit.bit_length() - 1
        mask ^= bit


def profiles():
    for cls, date in product((25, 16, 0), LAUNCHES):
        unique = defaultdict(list)
        for hold in range(1, 36):
            arc = tuple((y, vy >= 0) for y, vy, *_ in R.approach.arcade(cls, hold))
            unique[arc].append(hold)
        for arc, holds in unique.items():
            yield cls, date, arc, holds


class LateScreen(D.Screen):
    def masks(self, y, falling):
        result = [0] * 6
        for x in range(MIN_TERRAIN_X, FIRST_X_MAX // 16 + 1):
            high = min((x + 1) * PIXEL - 1, FIRST_X_MAX)
            self.work("terrain_checks")
            result[self.probe(x, y, falling)] |= span(x * PIXEL, high)
        return result

    def opening(self, launch, cap, arc, stops):
        target = stops[-1]
        prep = CAP * (launch - FIRST - 1)
        seed_min = max(D.FLOOR_X - prep, MIN_FOOT - CAP * (target - launch + 1))
        positions = span(seed_min, D.FLOOR_X + prep)
        openings = []
        for offset, (y, falling) in enumerate(arc):
            frame = launch + offset
            if frame > target or not positions:
                break
            limit = CAP * (frame - FIRST)
            low = max(D.FLOOR_X - limit, MIN_FOOT - CAP * (target - frame))
            room = span(low, D.FLOOR_X + limit)
            right = (D.spread(positions, cap - 1) << 1) & room
            left = (D.spread(positions, cap - 1) >> cap) & room
            still = positions & room
            self.work("approach_positions", (right | left | still).bit_count())
            clear, _, _, deep, east, west = self.masks(y, falling)
            if frame in stops:
                first_deep = (right | still) & deep & span(MIN_FOOT, FIRST_X_MAX)
                if first_deep:
                    openings.append((offset, first_deep))
            positions = ((right | left | still) & clear) | (right & east) | (left & west)
        return tuple(openings)

    def carry(self, pre_x, suffix):
        active = {(x - PIXEL, 0, D.RIGHT): (D.TIMER, x - PIXEL, D.DEEP) for x in pre_x}
        terminal = set()
        for age, (y, falling) in enumerate(suffix, 1):
            following = {}
            for (x, raw, moving), (timer, last_x, last_probe) in active.items():
                if timer == 1 or falling and y > 135:
                    terminal.add((age - 1, x, raw, timer, last_x, last_probe, False))
                    continue
                low, high = max(-CAP, raw - 2), min(CAP, raw + 2)
                self.work("carry_moves", high - low + 1)
                for speed in range(low, high + 1):
                    at = x + speed
                    if not MIN_TERRAIN_X <= at // PIXEL <= MAX_TERRAIN_X + 2:
                        self.count["outside_terrain"] += 1
                        continue
                    hit = self.probe(at // PIXEL, y, falling)
                    if hit in (D.HEAD, D.LAND):
                        self.count["changed_arcs"] += 1
                        continue
                    at, speed, direction, next_timer, _ = D.relaxed_response(at, speed, moving, timer, hit)
                    key = at, speed, direction
                    if key not in following and len(following) == D.MAX_WIDTH:
                        raise D.LimitReached("layer cap")
                    if key not in following or next_timer > following[key][0]:
                        contact = (at, hit) if next_timer == D.TIMER else (last_x, last_probe)
                        following[key] = (next_timer, *contact)
            active = following
            self.count["peak_width"] = max(self.count["peak_width"], len(active))
            if not active:
                break
        # Remaining states are still within the checked band at the latest
        # useful reset. Their relaxed exit grants no further collisions.
        for (x, raw, _), (timer, last_x, last_probe) in active.items():
            terminal.add((len(suffix), x, raw, timer, last_x, last_probe, True))
        return tuple(sorted(terminal))

    def report(self):
        dated = tuple(profiles())
        out = {frame: Counter() for frame in range(FIRST_MIN, FIRST_MAX + 1)}
        leaders, qualifiers, stops_measured = [], [], set()
        progress = []
        current = {}
        interruption = None
        try:
            for begin, end in ((6943, 6945), (6946, FIRST_MAX)):
                part = dict(first=begin, last=end, complete_profiles=0, planned_profiles=len(dated))
                progress.append(part)
                for cls, launch, arc, holds in dated:
                    current = dict(first=begin, last=end, launch_class=cls, launch=launch, a_hold=holds)
                    hits = tuple(launch + i for i, (y, falling) in enumerate(arc)
                                 if begin <= launch + i <= end and falling and 117 <= y <= 127)
                    for frame in hits:
                        out[frame]["vertical_profiles"] += 1
                    if hits:
                        cap = CAP if cls == 25 else 24
                        for index, positions in self.opening(launch, cap, arc, hits):
                            first = launch + index
                            y = arc[index][0]
                            current["contact"] = first
                            by_camera = defaultdict(list)
                            for x in points(positions):
                                camera = x // PIXEL - 112
                                by_camera[camera].append(x)
                                stops_measured.add((first, x, y))
                            out[first]["opening_camera_groups"] += len(by_camera)
                            suffix = arc[index + 1:RESET_MAX + 1 - launch]
                            for camera, xs in by_camera.items():
                                best = self.score(camera, first, tuple(xs), suffix)
                                if best is None:
                                    continue
                                rank, row = best
                                context = dict(launch_class=cls, launch=launch, a_hold=holds,
                                               first_frame=first, first_y=y, camera=camera,
                                               pre_x=[xs[0] / PIXEL, xs[-1] / PIXEL])
                                leaders.append((rank, {**context, **row}))
                                out[first]["scored_groups"] += 1
                                if rank[0] >= 0:
                                    qualifiers.append({**context, **row})
                                    out[first]["qualifying_groups"] += 1
                    part["complete_profiles"] += 1
        except D.LimitReached as cause:
            interruption = dict(current, reason=str(cause))
        leaders.sort(key=lambda pair: pair[0], reverse=True)
        return dict(**self.count, total_distinct_profiles=len(dated), partitions=progress,
                    first_date_counts=out, distinct_first_stops=len(stops_measured),
                    interruption=interruption, qualifying=qualifiers, leaders=[row for _, row in leaders[:12]])

    def score(self, camera, first, xs, suffix):
        best = None
        for age, x, raw, timer, last_x, last_probe, pending in self.carry(xs, suffix):
            frame = first + age
            if min(CAP, max(0, raw) + (255 + 456 * (BRIDGE - frame)) // 256) < CAP:
                continue
            offset, bridge = R.project(x, camera, raw, timer, frame)
            rank = min(offset - R.CAMERA_GATE, bridge - R.PACE_GATE), offset, bridge
            if best is None or rank > best[0]:
                row = dict(frame=frame, x=x / PIXEL, raw=raw, timer=timer,
                           last_reset=frame - (D.TIMER - timer), last_reset_x=last_x / PIXEL,
                           last_probe=R.PROBE_NAMES[last_probe], held_offset=offset / PIXEL,
                           bridge_x=bridge / PIXEL, pending_geometry=pending)
                best = rank, row
        return best


FIRST_X_MAX = D.FLOOR_X + CAP * (FIRST_MAX - FIRST)


def phase_ceiling(rows):
    """Tighten the optimistic +2 movement bound for the surviving A11 arc."""
    arc = exact.vertical_samples(6924)
    first, final, floor = 6940, 6948, max(arc)
    contacts = [arc[frame][0] for frame in range(first + 1, final + 1)]
    assert contacts == [118, 119, 120, 122, 124, 127, 130, 134]
    assert all(arc[f][0] > 135 for f in range(final + 1, floor + 1))
    # Even granting an eastward pixel on every contact after the initial
    # west reset, the left side cannot overlap after both feet have left
    # through the eastern edge. The two side-only tail updates are explicit.
    assert FIRST_X_MAX - PIXEL + len(contacts) * PIXEL < 909 * PIXEL
    air_updates = floor - final
    assert air_updates == 11

    def displacement(adders):
        fraction = 255
        distance = 0
        for adder in adders:
            fraction += adder
            distance += fraction // 256
        return distance

    ordinary = R.restart(0, D.TIMER - 1)
    # Fifteen air updates at 416/256 cannot enter a frame with cache
    # 25, so the 228/256 running coefficient never applies in the air.
    assert (255 + 14 * 416) // 256 < 25
    held = D.TIMER - 1
    low_cache = max(displacement([416] * air + [456] * (held - air))
                    for air in range(air_updates, held + 1))
    left_face = displacement([208] + [416] * (air_updates - 1) + [456] * (held - air_updates))
    right_face = displacement([416] + [208] * (air_updates - 1) + [456] * (held - air_updates))
    n = len(contacts)
    at_most_seven = max(east * PIXEL + (n - east) * (n - east + 1) for east in range(n))
    baseline = 112 * PIXEL - 1
    bounds = dict(last_west=baseline + (n - 2) * PIXEL + ordinary,
                  last_east_stale_cache=baseline + 2 * PIXEL + ordinary,
                  last_east_low_cache_at_most_seven=baseline + at_most_seven + low_cache,
                  eight_east=baseline + n * PIXEL - 1 + max(left_face, right_face))
    assert (ordinary, low_cache, left_face, right_face, max(bounds.values())) == (221, 203, 192, 127, 2110)

    covered = [row for row in rows if (row["launch_class"], row["a_hold"], row["first_y"],
                                      row["first_frame"] - row["launch"]) == (25, [11], 118, 16)]
    return dict(covered_groups=len(covered), unclosed_groups=[row for row in rows if row not in covered],
                first_air_updates=air_updates, remaining_contact_heights=contacts,
                phase_255_travel_ticks=dict(ordinary=ordinary, low_cache=low_cache,
                                            eight_east_left_facing=left_face, eight_east_right_facing=right_face),
                offset_upper_pixels={name: ticks / PIXEL for name, ticks in bounds.items()},
                strongest_upper_pixels=max(bounds.values()) / PIXEL)


if __name__ == "__main__":
    verified, tiles = controls()
    screen = LateScreen(tiles).report()
    print(json.dumps(dict(controls=verified, screen=screen, refinement=phase_ceiling(screen["qualifying"])),
                     sort_keys=True, indent=2))
