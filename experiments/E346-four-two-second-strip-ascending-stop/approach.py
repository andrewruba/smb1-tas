#!/usr/bin/env python3
"""Bound an ascending side stop and inward foot response at X864 in 4-2."""

import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import product
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
sys.path.insert(0, str(EXPERIMENTS / "E340-four-two-second-strip-geometry"))
import geometry


OUT = ROOT / "local/experiments/E346"
FIRST, BRIDGE = 6921, 6982
START_X = 12969
MAX_MOVES, MAX_STATES = 18_000_000, 150_000
HELD_TICKS, BRIDGE_TICKS = 132 * 16, 14586
LEFT, RIGHT, DEEP, LAND, HEAD, AIR = range(6)
CONTROLS = (
    ("E130/fceux-fast-descent-001",
     "E130-four-two-shelf-descent/candidates/fast-descent.fm2", None),
    ("E130/fceux-earlier-thin-strip-001",
     "E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2", 6924),
    ("E154/fceux-inward-001",
     "E154-four-two-early-inward-strip/candidates/early-response.fm2", 6925),
)


def arcade(speed_class, hold):
    vertical = geometry.gravity.leap(speed_class)
    for offset in range(60):
        vertical = geometry.gravity.fall(vertical, offset < hold)
        yield vertical
        if offset and vertical[0] >= 176:
            return
    raise AssertionError("Dry arc did not return to the lower floor")


@cache
def probe(x, y, falling):
    tile = geometry.strip.brick_at
    if not falling and 144 <= y + 18 < 160 and y % 16 >= 4 and tile(x + 8):
        return HEAD
    if falling and 112 <= y < 128 and (tile(x + 3) or tile(x + 12)):
        return LAND if y < 117 else DEEP
    if 120 <= y <= 135:
        if tile(x + 2):
            return LEFT
        if tile(x + 13):
            return RIGHT
    return AIR


def controls():
    geometry.strip.check_terrain()
    tools = json.loads((ROOT / "toolchain.json").read_text())
    reports = {}
    for archive, movie, launch in CONTROLS:
        folder = ROOT / "local/experiments" / archive
        trace = folder / "trace.csv"
        receipt = json.loads((folder / "validation.json").read_text())
        assert receipt["status"] == "complete"
        assert receipt["trace_sha256"] == geometry.digest(trace)
        assert receipt["hashes"]["movie"] == geometry.digest(EXPERIMENTS / movie)
        assert receipt["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
        assert receipt["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
        samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
                   for row in geometry.rows(trace)}
        checked = Counter()
        seed = samples.get(FIRST)
        if seed:
            start = geometry.observed(seed)
            assert (start["x"], start["y"], start["speed"], start["camera"], start["timer"]) == (
                START_X / 16, 176, 40, 698, 0
            )
        if launch:
            for offset, vertical in enumerate(arcade(25, 11)):
                frame = launch + offset
                if frame not in samples or vertical[0] >= 176:
                    continue
                ram = samples[frame]
                assert geometry.ram_vertical(ram) == vertical, (archive, frame, vertical)
                checked["airborne_updates"] += 1
                sample = geometry.observed(ram)
                if sample["timer"] != 16 or sample["speed"] != 0:
                    continue
                moving = ram[0x45]
                direction = {253: LEFT, 254: RIGHT}[ram[0x490]]
                x_at_probe = int(sample["x"]) + (1 if direction == RIGHT else -1)
                actual = probe(x_at_probe, vertical[0], vertical[1] >= 0)
                assert actual == direction or (actual == DEEP and moving == (2 if direction == LEFT else 1))
                checked["side_resets" if actual == direction else "deep_resets"] += 1
        reports[archive] = dict(trace_sha256=receipt["trace_sha256"], **checked)
    return reports


class LimitReached(Exception):
    pass


def ranges(positions, cap):
    previous = -1
    for start in positions:
        end = min(start + cap, 898 * 16)
        yield from range(max(start, previous + 1), end + 1)
        previous = end


def screen():
    counters = Counter()

    def spent():
        if counters["moves"] >= MAX_MOVES:
            raise LimitReached("advance limit")
        counters["moves"] += 1

    @cache
    def before_contact(previous_positions, cap, y, falling):
        continuing, side = [], []
        for x in ranges(previous_positions, cap):
            spent()
            collision = probe(x // 16, y, falling)
            if collision in (AIR, LEFT):
                continuing.append(x)
            elif collision == RIGHT and not falling:
                side.append(x)
        return tuple(continuing), tuple(side)

    @cache
    def optimistic(speed, duration):
        return sum(min(40, max(0, speed) + 2 * num) for num in range(1, duration + 1))

    @cache
    def after_contact(positions, geometry):
        # The camera remains fixed while this timer is positive.
        active = {(x - 16, 0, RIGHT, False): 16 for x in positions}
        terminal = set()
        last_deep = max(index for index, (y, falling) in enumerate(geometry, 1)
                        if falling and 117 <= y <= 127)
        for offset, (y, falling) in enumerate(geometry, 1):
            following = {}
            for (at, speed, moving, inward), timer in active.items():
                if timer == 1 or falling and y > 135:
                    if inward:
                        terminal.add((offset - 1, at, speed, timer))
                    continue
                for next_speed in range(max(-40, speed - 2), min(40, speed + 2) + 1):
                    spent()
                    moved = at + next_speed
                    if not 832 * 16 <= moved < 898 * 16:
                        counters["corridor_exclusions"] += 1
                        continue
                    next_moving = (LEFT if next_speed < 0 else RIGHT) if next_speed else moving
                    hit = probe(moved // 16, y, falling)
                    if hit in (LAND, HEAD):
                        counters["changed_arcs"] += 1
                        continue
                    next_inward = inward or (hit == DEEP and next_moving == LEFT)
                    if hit == DEEP:
                        hit = next_moving
                    resets = hit == LEFT and next_speed <= 0 or hit == RIGHT and next_speed >= 0
                    if resets:
                        moved += 16 if hit == LEFT else -16
                        next_speed = 0
                    if not next_inward and (offset >= last_deep or moved + 40 * (last_deep - offset) < 852 * 16):
                        continue
                    state = moved, next_speed, next_moving, next_inward
                    following[state] = max(following.get(state, 0), 16 if resets else timer - 1)
            active = following
            counters["peak"] = max(counters["peak"], len(active))
            if len(active) > MAX_STATES:
                raise LimitReached("layer limit")
        return tuple(sorted(terminal))

    leaders, passes, stopped = [], [], set()
    interruption = None
    contexts = {}
    try:
        for launch_class, launch in product((25, 16, 0), range(6922, 6929)):
            cap = 40 if launch_class >= 25 else 24
            original = tuple(range(START_X, START_X + 40 * (launch - FIRST - 1) + 1))
            profiles = defaultdict(list)
            for held in range(1, 33):
                sampled = tuple((v[0], v[1] >= 0) for v in arcade(launch_class, held))
                profiles[sampled].append(held)
            counters["profiles"] += len(profiles)
            for sampled, holds in profiles.items():
                positions = original
                for index, (y, falling) in enumerate(sampled):
                    if not positions or falling and y > 127:
                        break
                    contexts = dict(launch=launch, speed_class=launch_class, holds=holds, stop_frame=launch + index)
                    positions, stops = before_contact(positions, cap, y, falling)
                    if not stops:
                        continue
                    suffix = sampled[index + 1:]
                    if not any(fall and 117 <= height <= 127 for height, fall in suffix):
                        continue
                    by_camera = defaultdict(list)
                    for x in stops:
                        camera = x // 16 - 112
                        by_camera[camera].append(x)
                        stopped.add((launch + index, x, y))
                    for camera, xs in by_camera.items():
                        best = None
                        for elapsed, at, speed, timer in after_contact(tuple(xs), suffix):
                            frame = launch + index + elapsed
                            offset = at + optimistic(speed, timer - 1) - camera * 16
                            pace = at + optimistic(speed, BRIDGE - frame)
                            rank = min(offset - HELD_TICKS, pace - BRIDGE_TICKS), offset, pace
                            if best is None or rank > best[0]:
                                row = dict(**contexts, camera=camera, stop_y=y,
                                           pre_stop_range=[xs[0] / 16, xs[-1] / 16], frame=frame,
                                           x=at / 16, raw_speed=speed, timer=timer,
                                           relaxed_offset=offset / 16, relaxed_bridge_x=pace / 16)
                                best = rank, row
                        if best:
                            leaders.append(best)
                            if best[0][0] >= 0:
                                passes.append(best)
    except LimitReached as error:
        interruption = dict(reason=str(error), **contexts)

    order = lambda entry: entry[0]
    return dict(**counters, distinct_side_stops=len(stopped), scored_groups=len(leaders),
                qualifying_groups=len(passes), interrupted=interruption,
                leaders=[row for _, row in sorted(leaders, key=order, reverse=True)[:12]],
                qualifying=[row for _, row in sorted(passes, key=order, reverse=True)[:12]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen"))
    args = parser.parse_args()
    result = {"controls": controls()}
    if args.stage == "screen":
        result["screen"] = screen()
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
