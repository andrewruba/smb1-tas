#!/usr/bin/env python3
"""Compare a first descending foot reset with the second-strip bridge gates."""

from collections import Counter, defaultdict
from functools import cache
import json
from pathlib import Path
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
sys.path.insert(0, str(EXPERIMENTS / "E382-four-two-second-strip-restart"))
import restart


GEOMETRY = restart.approach.geometry
FIRST, BRIDGE = restart.approach.FIRST, restart.BRIDGE
FIRST_RESET, LAST_RESET = 6938, 6942
PIXEL, CAP, TIMER = 16, 40, 16
FLOOR_X = restart.approach.START_X
MIN_ROOT_X = 852 * PIXEL
MAX_ROOT_X = FLOOR_X + CAP * (LAST_RESET - FIRST)
MIN_APPROACH_X = MIN_ROOT_X - CAP * (LAST_RESET - FIRST)
AIR, HEAD, LAND, DEEP, EAST, WEST = range(6)
LEFT, RIGHT = -1, 1
MAX_CHECKS, MAX_WIDTH, MAX_SECONDS = 40_000_000, 150_000, 120


class LimitReached(Exception):
    pass


def verified_controls():
    anchor_controls, tiles = restart.controls_and_terrain()
    prefix, checks = GEOMETRY.pinned_controls()
    contact = prefix[0]
    assert contact.frame == 6940 and checks[contact.source] == 23
    path = restart.LOCAL / contact.source / "trace.csv"
    samples = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in GEOMETRY.rows(path)}

    def observed(frame):
        sample = GEOMETRY.observed(samples[frame])
        return tuple(sample[key] for key in ("x", "y", "speed", "camera", "timer"))

    assert max(samples) == BRIDGE
    assert not any(samples[f][0x785] for f in range(FIRST, 6940))
    assert observed(6939) == (855.4375, 118, 40, 743, 0)
    assert observed(6940) == (856.9375, 118, 0, 745, 16)
    assert observed(6948) == (864.875, 134, 0, 745, 16)
    assert observed(6963) == (876.75, 176, 24, 745, 1)
    assert observed(BRIDGE) == (916.8125, 178, 40, 785, 0)
    assert samples[6940][0x490] == 254 and samples[6940][0x45] == 1
    assert all((samples[f][0x785], samples[f][0x490], samples[f][0x45]) == (16, 253, 2)
               for f in range(6941, 6949))
    assert restart.restart(0, 15) == 221
    e383 = restart.read_json(EXPERIMENTS / "E383-four-two-separate-strip-holds/evidence.json")
    prg = restart.ROOT / "external/smb1-disassembly/src/prg.asm"
    assert GEOMETRY.digest(prg) == e383["controls"]["prg_sha256"]
    anchor = dict(movie=contact.checksum, trace=GEOMETRY.digest(path),
                  frames={f: observed(f) for f in (6939, 6940, 6948, 6963, BRIDGE)},
                  native_inward_resets=8, verified_held_updates=checks[contact.source])
    return dict(anchor_controls=anchor_controls, thin_strip=anchor,
                prg_sha256=GEOMETRY.digest(prg)), tiles


def span(start, end):
    if start > end:
        return 0
    return ((1 << (end - start + 1)) - 1) << (start - MIN_APPROACH_X)


def points(mask):
    while mask:
        tail = mask & -mask
        yield MIN_APPROACH_X + tail.bit_length() - 1
        mask ^= tail


def spread(positions, cap):
    """Reach all moves from zero through cap without constraining the raw phase."""
    distance = 1
    while distance <= cap:
        step = min(distance, cap - distance + 1)
        positions |= positions << step
        distance += step
    return positions


def relaxed_response(at, speed, direction, timer, hit):
    direction = LEFT if speed < 0 else RIGHT if speed > 0 else direction
    response = hit if hit != DEEP else EAST if direction == LEFT else WEST
    if (response == EAST and speed <= 0) or (response == WEST and speed >= 0):
        at += PIXEL if response == EAST else -PIXEL
        return at, 0, direction, TIMER, response == EAST
    return at, speed, direction, timer - 1, False


class Screen:
    def __init__(self, tiles):
        self.tiles = tiles
        self.count = Counter()
        self.started = monotonic()
        self.probe = cache(self.probe)
        self.masks = cache(self.masks)
        self.opening = cache(self.opening)
        self.carry = cache(self.carry)

    def work(self, bucket, amount=1):
        if sum(self.count[key] for key in ("terrain_checks", "approach_positions", "carry_moves")) + amount > MAX_CHECKS:
            raise LimitReached("movement cap")
        self.count[bucket] += amount
        if monotonic() - self.started >= MAX_SECONDS:
            raise LimitReached("time cap")

    def probe(self, x, y, falling):
        def tile(dx, dy):
            return self.tiles[((x + dx) & ~15, (y + dy) & ~15)]

        if not falling and y % 16 >= 4 and tile(8, 18):
            return HEAD
        foot = tile(3, 32) or tile(12, 32)
        if falling and foot:
            return LAND if y % 16 < 5 else DEEP
        if tile(2, 24):
            return EAST
        if tile(13, 24):
            return WEST
        return AIR

    def masks(self, y, falling):
        masks = [0] * 6
        for x in range(MIN_APPROACH_X // PIXEL, MAX_ROOT_X // PIXEL + 1):
            begin = max(MIN_APPROACH_X, x * PIXEL)
            end = min(MAX_ROOT_X, (x + 1) * PIXEL - 1)
            self.work("terrain_checks")
            masks[self.probe(x, y, falling)] |= span(begin, end)
        return masks

    def opening(self, launch, kap, arc):
        distance = CAP * (launch - FIRST - 1)
        positions = span(max(MIN_APPROACH_X, FLOOR_X - distance), FLOOR_X + distance)
        first_stops = []
        for index, (y, falling) in enumerate(arc):
            frame = launch + index
            if frame > LAST_RESET or not positions or (falling and y >= 176):
                break
            room = span(MIN_ROOT_X - CAP * (LAST_RESET - frame), FLOOR_X + CAP * (frame - FIRST))
            right = spread(positions, kap) & room
            left = (spread(positions, kap) >> kap) & room
            self.work("approach_positions", (right | left).bit_count())
            clear, _, _, deep, east_side, west_side = self.masks(y, falling)
            if frame >= FIRST_RESET and falling and 117 <= y <= 127:
                deep_right = right & deep & span(MIN_ROOT_X, MAX_ROOT_X)
                if deep_right:
                    first_stops.append((index, deep_right))
            # A side touched while strictly leaving it can change the next
            # input mask, but it cannot reset X or start the camera hold.
            positions = (right | left) & clear
            positions |= (right & east_side) | (left & west_side)
        return tuple(first_stops)

    def carry(self, pre_positions, suffix):
        active = {(x - PIXEL, 0, RIGHT, False): (TIMER, x - PIXEL, DEEP) for x in pre_positions}
        terminal = set()
        for age, (y, falling) in enumerate(suffix, 1):
            following = {}
            for (x, raw, direction, inward), entry in active.items():
                timer, last_x, last_probe = entry
                if timer == 1 or falling and y > 135:
                    terminal.add((age - 1, x, raw, timer, last_x, last_probe, inward))
                    continue
                low, high = max(-CAP, raw - 2), min(CAP, raw + 2)
                self.work("carry_moves", high - low + 1)
                for speed in range(low, high + 1):
                    at = x + speed
                    if not 832 * PIXEL <= at < 899 * PIXEL:
                        self.count["outside_terrain"] += 1
                        continue
                    hit = self.probe(at // PIXEL, y, falling)
                    if hit in (HEAD, LAND):
                        self.count["changed_arcs"] += 1
                        continue
                    at, speed, moved, next_timer, east = relaxed_response(at, speed, direction, timer, hit)
                    next_last_x, next_last_probe = (at, hit) if next_timer == TIMER else (last_x, last_probe)
                    key = at, speed, moved, inward or east
                    # Camera and next probe dates are fixed for this cache key.
                    # A later unlock preserves every continuous-hold option.
                    if key not in following or next_timer > following[key][0]:
                        following[key] = next_timer, next_last_x, next_last_probe
            active = following
            self.count["peak_width"] = max(self.count["peak_width"], len(active))
            if len(active) > MAX_WIDTH:
                raise LimitReached("layer cap")
            if not active:
                break
        assert not active, "geometry ended before reaching the last contact height"
        return tuple(sorted(terminal))

    def report(self):
        profile_counts = defaultdict(lambda: Counter(planned=0, complete=0))
        partitions = restart.profiles()
        for cls, launch, _, _ in partitions:
            profile_counts[cls, launch]["planned"] += 1
        first_stops, leaders, qualifiers = set(), [], []
        contexts = {}
        interruption = None
        try:
            for cls, launch, arc, holds in partitions:
                contexts = dict(launch_class=cls, launch=launch, a_hold=holds)
                cap = CAP if cls == 25 else 24
                for index, positions in self.opening(launch, cap, arc):
                    frame, y = launch + index, arc[index][0]
                    by_camera = defaultdict(list)
                    for x in points(positions):
                        camera = x // PIXEL - 112
                        by_camera[camera].append(x)
                        first_stops.add((frame, x, y))
                    for camera, xs in by_camera.items():
                        rows = []
                        for age, x, raw, timer, last_x, last_probe, inward in self.carry(tuple(xs), arc[index + 1:]):
                            runway = BRIDGE - frame - age
                            raw_limit = min(CAP, max(0, raw) + (255 + 456 * runway) // 256)
                            if raw_limit < CAP:
                                continue
                            offset, pace = restart.project(x, camera, raw, timer, frame + age)
                            rank = (min(offset - restart.CAMERA_GATE, pace - restart.PACE_GATE), offset, pace)
                            rows.append((rank, (age, x, raw, timer, last_x, last_probe, inward)))
                        if rows:
                            rank, (age, x, raw, timer, last_x, last_probe, inward) = max(rows)
                            row = dict(**contexts, first_frame=frame, first_y=y, camera=camera,
                                       pre_x=[xs[0] / PIXEL, xs[-1] / PIXEL], frame=frame + age,
                                       x=x / PIXEL, raw=raw, timer=timer, last_x=last_x / PIXEL,
                                       last_probe=restart.PROBE_NAMES[last_probe],
                                       last_contact=frame + age - (TIMER - timer), inward=inward,
                                       held_offset=rank[1] / PIXEL, bridge_x=rank[2] / PIXEL)
                            leaders.append((rank, row))
                            if rank[0] >= 0:
                                qualifiers.append(row)
                profile_counts[cls, launch]["complete"] += 1
        except LimitReached as cause:
            interruption = dict(**contexts, reason=str(cause))
        leaders.sort(key=lambda entry: entry[0], reverse=True)
        return dict(**self.count, completed=sum(c["complete"] for c in profile_counts.values()),
                    planned=len(partitions), interruption=interruption,
                    completed_by_partition=[dict(launch_class=k[0], launch=k[1], **c)
                                            for k, c in profile_counts.items()],
                    distinct_first_stops=len(first_stops), scored_groups=len(leaders),
                    qualifying_groups=len(qualifiers), qualifiers=qualifiers,
                    leaders=[row for _, row in leaders[:12]])


def main():
    controls, tiles = verified_controls()
    print(json.dumps(dict(controls=controls, screen=Screen(tiles).report()), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
