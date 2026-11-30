#!/usr/bin/env python3
"""Bound ordinary camera holds at the saved NES 4-2 descending lift."""

import csv
from hashlib import file_digest
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E317-four-two-variable-corner-jump"))
import jump


PIXEL, CAP, FRICTION = 16, 40, 456
START, PACE_FRAME, PACE_X = 6939, 7152, 21386
HOLD, SEPARATION = 15, 132
SIDE, FIRST_FOOT = (977, 985), 996
RIGHTMOST_STOP = (SIDE[1] + 2) * PIXEL - 1
MAX_ADVANCES = 100_000
SCOUTS = {
    "fast": ("E130-four-two-shelf-descent/candidates/fast-far-floor.fm2", "E130/fceux-fast-far-floor-001", 6939, 7044),
    "top": ("E128-four-two-clip-steering/candidates/early-lift-crossing.fm2", "E128/fceux-early-lift-crossing-001", 6978, 7025),
}


def digest(path):
    with path.open("rb") as handle:
        return file_digest(handle, "sha256").hexdigest()


def lift_slot(ram):
    slot, = (i for i in range(6) if ram[0x0F + i] and ram[0x16 + i] == 0x27)
    return slot


def lift_box(ram):
    slot = lift_slot(ram)
    assert (ram[0x6E + slot] * 256 + ram[0x87 + slot], ram[0x49A + slot], ram[0x3A1]) == (940, 6, 0)
    box = 0x4AC + 4 * (slot + 1)
    left, top, right, bottom = ram[box:box + 4]
    camera = ram[0x71A] * 256 + ram[0x71C]
    assert left == max(0, 940 - camera)
    assert (right + camera, bottom - top) == (988, 13)
    player_left, player_top, player_right, player_bottom = ram[0x4AC:0x4B0]
    assert player_left == ram[0x3AD] + 3 and player_right == ram[0x3AD] + 13
    assert player_bottom - player_top == 12
    # The bounding box may precede a background or platform landing snap.
    assert player_top - ram[0xCE] in (19, 20, 22)
    return top


def trace_controls():
    local = ROOT / "local/experiments"
    controls, samples = {}, {}
    for name, (movie_name, folder_name, first, last) in SCOUTS.items():
        movie, folder = ROOT / "experiments" / movie_name, local / folder_name
        samples[name] = jump.corner.pinned(folder, movie, first, last)
        controls[name] = dict(movie_sha256=digest(movie), trace_sha256=digest(folder / "trace.csv"))
    fast, walking = samples["fast"], samples["top"]
    first = jump.corner.state(fast[START])[0]
    assert first.x16 == 13689 and first.speed == first.cache == 40
    assert lift_slot(fast[START]) >= 0
    assert all(jump.corner.state(ram)[0].x16 == first.x16 + CAP * (f - START) for f, ram in fast.items())
    assert all(ram[0x3A1] == 0 and ram[0x785] == 0 and ram[0x755] == 112 for ram in fast.values())
    latest = 7025
    tops = {f: lift_box(fast[f]) for f in range(6978, latest + 1)}
    assert tops == {f: lift_box(walking[f]) for f in tops}
    assert all(0 <= tops[f] - tops[f - 1] <= 1 for f in range(6979, latest + 1))
    for f in range(6978, latest + 1):
        assert fast[f][0x754] == walking[f][0x754] == 1
    far_floor = fast[7001]
    assert [far_floor[i] for i in (0x1D, 0xCE, 0x57)] == [0, 176, 40]
    controls["lift"] = dict(shared_boxes=len(tops), active_at_root=START, first_frame=6978, last_frame=latest,
                            x=940, right_edge=988, horizontal_carry=0)
    return controls, fast, tops


def tile(ram, x, y):
    index = x // 16 % 32
    base = 0x500 if index < 16 else 0x5D0
    return ram[base + index % 16 + y - 32]


def shore(fast):
    folder = ROOT / "local/experiments/E025/fresh-r000-001"
    path = folder / "columns.csv"
    receipt = json.loads((folder / "validation.json").read_text())
    assert receipt["status"] == "complete" and receipt["output_sha256"][path.name] == digest(path)
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert receipt["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    with path.open(newline="") as handle:
        columns = {16 * int(r["world_column"]): bytes.fromhex(r["tiles_hex"]) for r in csv.DictReader(handle)
                   if r["visit"] == "9" and 896 <= 16 * int(r["world_column"]) <= 1008}
    for x in range(896, 1009, 16):
        if x in (896, 1008):
            assert tuple(columns[x][(y - 32) // 16] for y in (208, 224)) == (0x54, 0x54)
        else:
            assert not any(columns[x])
        for frame in range(6990, 7003):
            assert all(tile(fast[frame], x, y) == columns[x][(y - 32) // 16] for y in range(32, 225, 16))
    support_y = [y for y in range(114, 207) if y % 16 < 5 and tile(fast[7001], 1008, (y + 32) & ~15)]
    assert support_y == list(range(176, 181)) + list(range(192, 197))
    return dict(columns_sha256=digest(path), first_foot=FIRST_FOOT, support_y=support_y,
                last_solid_left=911, checked_columns=len(columns))


def free_acceleration(frames):
    speeds = (min(CAP, (255 + FRICTION * update) // 256) for update in range(1, frames + 1))
    return sum(speeds)


def vertical_arrivals(tops):
    # Reaching even X977 from last legal takeoff X909.9375 takes
    # 27 running or 45 walking updates before granting any brake.
    span = (SIDE[0] - 910) * PIXEL + 1
    ages = {0: -(-span // 24), 16: -(-span // 24), 25: -(-span // CAP)}
    checked, slow = 0, []
    for ground in (112, 176):
        for speed, earliest in ages.items():
            for held in range(34):
                if held:
                    arc = (ground, *jump.gravity.leap(speed)[1:])
                else:
                    _, _, _, _, _, fall, _ = jump.gravity.leap(speed)
                    arc = ground, 0, 0, 0, fall, fall, 2
                for age in range(1, 81):
                    arc = jump.gravity.fall(arc, age <= held)
                    checked += 1
                    y, vy, *_ = arc
                    # Rising overlap can use the side branch even in the
                    # otherwise shallow top-contact band.
                    distance_to_top = 32 if vy < 0 else 26
                    if age >= earliest and vy < 4 and any(top - distance_to_top <= y <= top - 7 for top in tops):
                        slow.append(dict(ground=ground, speed_class=speed, held=held, age=age, y=y, vy=vy))
                    if y >= 208:
                        break
    return dict(minimum_ages=ages, profile_updates=checked, slow_side_support_options=slow)


def contact_windows(tops, initial, brake_loss, limit, max_camera):
    first, rows = None, []
    for frame, top in tops.items():
        if frame > limit:
            break
        cap_x = initial + (frame - START) * CAP
        first_pre = min((SIDE[1] + 1) * PIXEL - 1, cap_x - brake_loss)
        if max_camera is not None:
            first_pre = min(first_pre, (max_camera + 113) * PIXEL - 1)
        if first_pre < SIDE[0] * PIXEL:
            continue
        first = frame if first is None else first
        # Credit one pixel east on any later update; actual corrections
        # can end sooner as the player falls under the lift.
        repeated = rows[-1]["post_ticks"] + PIXEL if rows else 0
        post = min(RIGHTMOST_STOP, max(first_pre + PIXEL, repeated))
        shore_age = next(age for age in range(1, 25) if post + free_acceleration(age) >= FIRST_FOOT * PIXEL)
        rows.append(dict(frame=frame, lift_top=top, post_ticks=post, shore_age=shore_age,
                         best_shore_y=top - 26 + 4 * shore_age))
    return dict(first_possible=first, rows=rows, best_shore_y=min(row["best_shore_y"] for row in rows))


def medium_tail(earliest_side_y):
    # The medium jump starts at -4, with ascent force 30. Holding past
    # ceil(4*256 / 30) = 35 cannot keep the rising force once vy is zero.
    rows, checked = [], 0
    for held in (34, 35):
        arc = (176, *jump.gravity.leap(16)[1:])
        for age in range(1, 80):
            arc = jump.gravity.fall(arc, age <= held)
            checked += 1
            if age == 35:
                assert arc[1] == 0
            if age >= 45 and arc[0] >= earliest_side_y:
                assert arc[1] == 4
                rows.append(dict(held=held, first_side_height_age=age, height=arc[0], vertical_speed=arc[1]))
                break
    assert len(rows) == 2
    return dict(earliest_side_y=earliest_side_y, updates=checked, profiles=rows)


def verify():
    pins, fast, tops = trace_controls()
    terrain = shore(fast)
    initial = jump.corner.state(fast[START])[0].x16
    ceiling = initial + (PACE_FRAME - START) * CAP
    margin = ceiling - PACE_X
    assert margin == 823
    worst_brake = (24, 22, 20, 18, 16, 14, 12, 10, 0)
    brake_loss = sum(CAP - speed for speed in worst_brake)
    recovery = 22 * CAP - free_acceleration(22)
    assert recovery == 418 and free_acceleration(23) - free_acceleration(22) == CAP
    reach = free_acceleration(HOLD)
    west_gap = ((111 + 1) * PIXEL - 1 + reach) // PIXEL
    assert west_gap < SEPARATION
    # West-face to right-face distance is beyond the first 22 updates
    # even granting an arbitrary chain of free east nudges before running.
    optimistic_distance = max(n * PIXEL + free_acceleration(22 - n) for n in range(23))
    assert (SIDE[0] - 934) * PIXEL + 1 > optimistic_distance
    two_stop_loss = 2 * recovery  # First shove west; grant the second a free pixel east.
    assert two_stop_loss > margin
    required_after_stop = PACE_X - RIGHTMOST_STOP + recovery
    latest = PACE_FRAME - (required_after_stop + CAP - 1) // CAP
    maximum_camera = (RIGHTMOST_STOP + reach) // PIXEL - SEPARATION
    assert (latest, maximum_camera) == (7001, 868)
    timing = vertical_arrivals(tops.values())
    assert not timing["slow_side_support_options"]
    favorable = contact_windows(tops, initial, brake_loss, latest, maximum_camera)
    expanded = contact_windows(tops, initial, brake_loss, latest, None)
    assert favorable["best_shore_y"] == 202 and expanded["best_shore_y"] == 199
    assert expanded["best_shore_y"] > max(terrain["support_y"])
    tail = medium_tail(tops[expanded["first_possible"]] - 26)
    advances = timing["profile_updates"] + len(favorable["rows"]) + len(expanded["rows"]) + tail["updates"]
    assert advances < MAX_ADVANCES
    source = ROOT / "external/smb1-disassembly/src/prg.asm"
    return dict(controls=pins, terrain=terrain, arithmetic_checks=advances, launch_timing=timing,
                disassembly_sha256=digest(source), longer_medium_holds=tail,
                cap_projection=ceiling / PIXEL, pace_margin=margin / PIXEL, minimum_first_east_brake=brake_loss / PIXEL,
                recovery_loss=recovery / PIXEL, west_hold_gap=west_gap, minimum_two_separated_stop_loss=two_stop_loss / PIXEL,
                max_right_stop_x=RIGHTMOST_STOP / PIXEL, maximum_camera=maximum_camera, latest_stop=latest,
                one_stop_favorable=favorable, relax_camera_for_shore=expanded,
                walk_off_east_minimum_camera=(SIDE[1] + 1) - 112, native_qualifiers=0)


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
