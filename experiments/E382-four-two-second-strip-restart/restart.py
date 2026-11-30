#!/usr/bin/env python3
"""Check dry second-strip side holds with the stock restart ceiling."""

from collections import Counter, defaultdict
from functools import cache
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
sys.path.insert(0, str(EXPERIMENTS / "E346-four-two-second-strip-ascending-stop"))
import approach


ROOT = EXPERIMENTS.parent
LOCAL = ROOT / "local/experiments"
BRIDGE = 6982
CAMERA_GATE, PACE_GATE = 132 * 16, 911 * 16 + 10
MAX_MOVES, MAX_STATES = 80_000_000, 150_000
AIR, HEAD, LAND, DEEP, EAST, WEST = range(6)
PROBE_NAMES = {DEEP: "deep foot", EAST: "west-side sample", WEST: "east-side sample"}
WEST_MOVEMENT, EAST_MOVEMENT = -1, 1


def read_json(path):
    return json.loads(path.read_text())


@cache
def restart(raw, frames):
    return sum(min(40, max(0, raw) + (255 + 456 * update) // 256)
               for update in range(1, frames + 1))


def project(x, camera, raw, timer, frame):
    return (x + restart(raw, max(0, timer - 1)) - 16 * camera,
            x + restart(raw, BRIDGE - frame))


def previous_projections():
    evidence = read_json(EXPERIMENTS / "E346-four-two-second-strip-ascending-stop/evidence.json")
    rows = evidence["relaxed"]["screen"]["qualifying"]
    result = []
    for row in rows:
        offset, pace = project(round(16 * row["x"]), row["camera"], row["raw_speed"], row["timer"], row["frame"])
        result.append(dict(launch=row["launch"], frame=row["frame"], x=row["x"], camera=row["camera"],
                           held_offset=offset / 16, bridge_x=pace / 16))
    assert len(result) == 5 and max(row["held_offset"] for row in result) == 131.875
    assert restart(0, 15) == 221
    return result


def controls_and_terrain():
    controls = approach.controls()
    geometry = approach.geometry
    folder = LOCAL / "E346/fceux-west-stop-001"
    trace = folder / "trace.csv"
    receipt = read_json(folder / "validation.json")
    toolchain = read_json(ROOT / "toolchain.json")
    movie = EXPERIMENTS / "E346-four-two-second-strip-ascending-stop/candidates/west-stop.fm2"
    assert receipt["status"] == "complete" and geometry.digest(trace) == receipt["trace_sha256"]
    assert geometry.digest(movie) == receipt["hashes"]["movie"]
    assert receipt["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert receipt["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    ram = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in geometry.rows(trace)}
    assert list(ram) == list(range(6936, BRIDGE + 1))
    stop = geometry.observed(ram[6938])
    assert (stop["x"], stop["y"], stop["camera"], stop["speed"], stop["timer"]) == (851.9375, 121, 740, 0, 16)
    controls["E346 west stop"] = dict(trace_sha256=receipt["trace_sha256"], frame=6938, stop=stop,
                                      later_contacts=[f for f in ram if f > 6938 and ram[f][0x785] == 16])
    floor = LOCAL / "E130/fceux-fast-descent-001/trace.csv"
    before = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in geometry.rows(floor)}
    # Project the actual columns from the pinned level buffer. The western
    # column includes the preceding stacked strip, which can stop a dry arc.
    tiles = {}
    for x, y in product(range(800, 897, 16), range(32, 225, 16)):
        index = x // 16 % 32
        address = (0x500 if index < 16 else 0x5D0) + index % 16 + y - 32
        samples = [r[address] for r in ram.values()]
        assert len(set(samples)) == 1, (x, y)
        tiles[x, y] = samples[0]
        if x <= 880:
            assert before[6921][address] == tiles[x, y], (x, y)
    assert [tiles[x, 144] for x in range(800, 897, 16)] == [0xC0, 0xC0, 0, 0, 0xC0, 0xC1, 0xC0]
    controls["loaded terrain"] = dict(cells=len(tiles), first_column=800, last_column=896)
    return controls, tiles


def profiles():
    result = []
    for speed_class, launch in product((25, 16, 0), range(6922, 6929)):
        distinct = defaultdict(list)
        for held in range(1, 36):
            arc = tuple((y, speed >= 0) for y, speed, *_ in approach.arcade(speed_class, held))
            distinct[arc].append(held)
        assert tuple(approach.arcade(speed_class, 35)) == tuple(approach.arcade(speed_class, 36))
        for arc, holds in distinct.items():
            result.append((speed_class, launch, arc, holds))
    return result


class LimitReached(Exception):
    pass


def screen(tiles):
    counts = Counter()

    def advance():
        if counts["transitions"] == MAX_MOVES:
            raise LimitReached("transition cap")
        counts["transitions"] += 1

    @cache
    def probe(x, y, falling):
        def tile(dx, dy):
            return tiles[((x + dx) & ~15, (y + dy) & ~15)]

        if not falling and y % 16 >= 4 and tile(8, 18):
            return HEAD
        if falling and (tile(3, 32) or tile(12, 32)):
            return LAND if y % 16 < 5 else DEEP
        if tile(2, 24):
            return EAST
        if tile(13, 24):
            return WEST
        return AIR

    @cache
    def first_approach(positions, cap, y, falling):
        continuing, stops = [], []
        for x in approach.ranges(positions, cap):
            advance()
            hit = probe(x // 16, y, falling)
            if hit in (AIR, EAST):
                continuing.append(x)
            if hit == WEST and not falling and 851 <= x // 16 <= 861:
                stops.append(x)
        return tuple(continuing), tuple(stops)

    @cache
    def recover(positions, suffix):
        active = {(x - 16, 0, EAST_MOVEMENT, False): (16, WEST, x - 16) for x in positions}
        terminal = set()
        last_deep = max(k for k, (y, falling) in enumerate(suffix, 1) if falling and 117 <= y <= 127)
        for elapsed, (y, falling) in enumerate(suffix, 1):
            following = {}
            for (x, raw, moving, inward), (timer, last_probe, last_x) in active.items():
                if timer == 1 or falling and y > 135:
                    if inward:
                        terminal.add((elapsed - 1, x, raw, timer, last_probe, last_x))
                    continue
                for next_raw in range(max(-40, raw - 2), min(40, raw + 2) + 1):
                    advance()
                    moved = x + next_raw
                    if not 832 * 16 <= moved < 898 * 16:
                        counts["corridor_exclusions"] += 1
                        continue
                    direction = WEST_MOVEMENT if next_raw < 0 else EAST_MOVEMENT if next_raw > 0 else moving
                    hit = probe(moved // 16, y, falling)
                    if hit in (LAND, HEAD):
                        counts["vertical_changes"] += 1
                        continue
                    next_inward = inward or hit == DEEP and direction == WEST_MOVEMENT
                    if hit == DEEP:
                        response = EAST if direction == WEST_MOVEMENT else WEST
                    else:
                        response = hit
                    contact = (timer - 1, last_probe, last_x)
                    if response == EAST and next_raw <= 0 or response == WEST and next_raw >= 0:
                        moved += 16 if response == EAST else -16
                        next_raw = 0
                        contact = (16, hit, moved)
                    if not next_inward and (elapsed >= last_deep or moved + 40 * (last_deep - elapsed) < 852 * 16):
                        continue
                    key = moved, next_raw, direction, next_inward
                    if contact > following.get(key, (0, AIR, 0)):
                        following[key] = contact
            active = following
            counts["peak_states"] = max(counts["peak_states"], len(active))
            if len(active) > MAX_STATES:
                raise LimitReached("layer cap")
            if not active:
                break
        return tuple(sorted(terminal))

    def rank(row):
        offset, pace = row["held_offset_ticks"], row["bridge_x_ticks"]
        return min(offset - CAMERA_GATE, pace - PACE_GATE), offset, pace

    partitions = defaultdict(lambda: {"planned": 0, "completed": 0})
    all_profiles = profiles()
    for cls, launch, _, _ in all_profiles:
        partitions[cls, launch]["planned"] += 1

    leaders, stop_states = [], set()
    current, last_finished, interruption = None, None, None
    try:
        for cls, launch, arc, holds in all_profiles:
            current = dict(launch_class=cls, launch=launch, a_hold=holds)
            cap = 40 if cls == 25 else 24
            positions = tuple(range(approach.START_X, approach.START_X + 40 * (launch - approach.FIRST - 1) + 1))
            for index, (y, falling) in enumerate(arc):
                if not positions or falling and y > 127:
                    break
                positions, stops = first_approach(positions, cap, y, falling)
                suffix = arc[index + 1:]
                if not stops or not any(f and 117 <= h <= 127 for h, f in suffix):
                    continue
                frame = launch + index
                by_camera = defaultdict(list)
                for x in stops:
                    camera = max(698, x // 16 - 112)
                    by_camera[camera].append(x)
                    stop_states.add((frame, x, y))
                for camera, xs in by_camera.items():
                    best = None
                    for age, x, raw, timer, last_probe, last_x in recover(tuple(xs), suffix):
                        terminal_frame = frame + age
                        assert terminal_frame < BRIDGE
                        offset, pace = project(x, camera, raw, timer, terminal_frame)
                        row = dict(**current, stop_frame=frame, stop_y=y, camera=camera,
                                   pre_stop_range=[xs[0] / 16, xs[-1] / 16], frame=terminal_frame,
                                   x=x / 16, raw=raw, timer=timer, last_contact_frame=terminal_frame - (16 - timer),
                                   last_contact_x=last_x / 16, last_contact=PROBE_NAMES[last_probe],
                                   held_offset_ticks=offset, bridge_x_ticks=pace)
                        if best is None or rank(row) > rank(best):
                            best = row
                    if best is not None:
                        leaders.append(best)
            last_finished = current
            partitions[cls, launch]["completed"] += 1
    except LimitReached as error:
        interruption = dict(reason=str(error), **current)

    leaders.sort(key=rank, reverse=True)
    qualifiers = [row for row in leaders if rank(row)[0] >= 0]
    return dict(**counts, profile_partitions=[dict(launch_class=k[0], launch=k[1], **v)
                                                  for k, v in partitions.items()],
                completed=sum(r["completed"] for r in partitions.values()), total=len(all_profiles),
                previous_projections=previous_projections(), distinct_side_stops=len(stop_states),
                scored_groups=len(leaders), last_finished=last_finished, interruption=interruption,
                qualifying_groups=len(qualifiers), qualifiers=qualifiers[:12], leaders=leaders[:12])


if __name__ == "__main__":
    controls, tiles = controls_and_terrain()
    print(json.dumps(dict(controls=controls, screen=screen(tiles)), sort_keys=True, indent=2))
