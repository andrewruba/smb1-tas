#!/usr/bin/env python3
"""Bound the earliest stock NES warp path from the observed E495 vine."""

import csv
from fractions import Fraction
import importlib.util
import json
from math import ceil
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPERIMENTS = ROOT / "experiments"
LOCAL = ROOT / "local/experiments"
MOVIE = EXPERIMENTS / "E495-four-two-gap-122-vine/candidates/plant-free-cap.fm2"
E352 = EXPERIMENTS / "E352-four-two-vine-route-bound"
VINE_COUNT, VINE_HEIGHT, VINE_ORIGIN_Y = 0x398, 0x399, 0x39d
VINE_SLOT = 5
RAW_CAP = Fraction(40, 16)
SPAWN, DEADLINE = 7019, 7710

sys.path.insert(0, str(EXPERIMENTS / "E320-four-two-fast-release-source"))
import carry

spec = importlib.util.spec_from_file_location("earlier_vine_route", E352 / "report.py")
known = importlib.util.module_from_spec(spec)
spec.loader.exec_module(known)


def source_samples():
    rows, trace = carry.pin_samples(MOVIE, LOCAL / "E495/fceux-plant-free-cap")
    first = next(f for f, raw in rows.items() if raw[VINE_COUNT])
    last = max(f for f, raw in rows.items() if raw[VINE_COUNT])
    assert (first, last) == (SPAWN, 7070)
    raw = rows[first]
    y, phase = raw[VINE_ORIGIN_Y], raw[0x09]
    x = raw[0x6e + VINE_SLOT] * 256 + raw[0x87 + VINE_SLOT]
    assert (raw[0x0f + VINE_SLOT], raw[0x16 + VINE_SLOT]) == (1, 47)
    assert (x, y, phase, raw[VINE_HEIGHT], raw[VINE_COUNT], raw[0x754]) == (1024, 80, 220, 0, 2, 1)
    growth = 0
    for f in range(first + 1, last + 1):
        growth += bool((phase + f - first) & 2)
        current = rows[f]
        assert (current[VINE_HEIGHT], current[0xcf + VINE_SLOT]) == (growth, y - growth)
        assert current[0x09] == (phase + f - first) % 256
    assert growth == 26
    assert rows[last + 1][VINE_HEIGHT] == rows[last + 1][VINE_COUNT] == 0
    column = 0x500 + x // 16 % 16
    assert all(raw[column + offset] != 0x26 for raw in rows.values() for offset in range(0, 0xd0, 0x10))
    return dict(movie_sha256=carry.digest(MOVIE), trace_sha256=trace, x=x, origin_y=y,
                spawn=first, spawn_phase=phase, growth_updates_checked=last - first, last_visible=last,
                last_height=growth, first_removed=last + 1, removal_camera=carry.camera(rows[last + 1]))


def possible_attachments(source):
    rows, growth = {}, 0
    for delay in range(1, 4 * 48 + 1):
        growth += bool((source["spawn_phase"] + delay) & 2)
        if not 32 <= growth <= 96:
            continue
        # The vine writer uses Y+16, aligns down to a tile, and
        # rejects unsigned buffer offsets outside the loaded 13 rows.
        tile_y = (source["origin_y"] - growth + 16) // 16 * 16
        if not 32 <= tile_y < 240:
            continue
        # High attachment skips the upper side check at Y<32.
        # Its lower side checks Y+24 beginning at player Y8.
        player_y = max(8, tile_y - 24)
        if player_y >= 32 or player_y + 24 >= tile_y + 16:
            continue
        write = source["spawn"] + delay
        contact = write + 1
        ascent = player_y + 29
        rows.setdefault(tile_y, dict(tile_y=tile_y, height=growth, earliest_write=write,
                                     earliest_contact=contact, granted_player_y=player_y,
                                     granted_climb_updates=ascent, earliest_transition=contact + ascent))
    assert set(rows) == {32, 48}
    return sorted(rows.values(), key=lambda row: row["earliest_transition"])


def fixed_entrance():
    high, high_hashes = known.replay("high-001", known.HIGH_MOVIE)
    place, place_hashes = known.replay("teleport-001", known.TELEPORT_MOVIE)
    prior = carry.load(E352 / "evidence.json")
    toolchain = carry.load(ROOT / "toolchain.json")
    for label, hashes in (("high", high_hashes), ("teleport", place_hashes)):
        assert hashes == prior["replays"][label]["hashes"]
        assert hashes["emulator"] == toolchain["fceux"]["binary_sha256"]
        assert hashes["rom"] == toolchain["baseline"]["rom_file_sha256"]
    climb = known.first(high, area_type=2, engine=1)
    change = known.first(high, climb, task=0)
    entry = known.first(high, change, area_type=1, engine=7, vine_height=0)
    tall = known.first(high, entry, vine_height=96)
    release = known.first(high, tall, y=152)
    ready = known.first(high, release, engine=8)
    assert (climb, change, entry, tall, release, ready) == (7497, 7543, 7569, 7760, 7860, 7885)
    assert (high[climb]["y"], high[climb]["y_high"], high[change]["y"], high[change]["y_high"]) == (10, 1, 227, 0)
    assert all(high[f]["saved_pad"] == 8 for f in range(climb + 1, change))
    assert (high[entry]["x"], high[entry]["y"], high[ready]["x"]) == (56, 240, 75)
    assert all(high[f]["x"] == 71 and high[f]["climb_timer"] == ready - f for f in range(release + 1, ready))
    assert (place[7895]["x"], place[7895]["x_sub"], place[7896]["x"]) == (202, 192, 202)
    setup, growth, vertical, side = entry - change, 4 * (96 // 2 - 1) + 1, release - tall, ready - release
    assert 99 - 99 // 8 < 88 <= 100 - 100 // 8 and vertical == 100
    assert (setup, growth, vertical, side) == (26, 189, 100, 25)
    return dict(entrance_trace_sha256=high_hashes["trace_sha256"],
                placed_trace_sha256=place_hashes["trace_sha256"], measured_source_climb=change - climb,
                measured_entrance=ready - change, fixed_room_setup=setup, min_entrance_growth=growth,
                forced_up=vertical, forced_side_exit=side, minimum=setup + growth + vertical + side,
                measured_exit_x=high[ready]["x"], placed_x=202.75)


def bound(area_change, entrance):
    map_path = ROOT / known.MAP
    assert carry.digest(map_path) == carry.load(E352 / "evidence.json")["bound"]["terrain_sha256"]
    with map_path.open(newline="") as stream:
        tiles = {(int(row["world_x"]), int(row["screen_y"])): int(row["metatile"]) for row in csv.DictReader(stream)
                 if int(row["frame"]) == 7598}
    assert (tiles[800, 160], tiles[816, 160]) == (0x10, 0x11)
    assert all(tiles[x, 64] == 0x61 for x in range(768, 960, 16)) and tiles[960, 64] == 0
    mouth = [x for x in range(790, 830) if (x + 3) // 16 == 50 and (x + 12) // 16 == 51]
    assert mouth == list(range(804, 813))
    left, right = mouth[0], Fraction(mouth[-1] * 16 + 15, 16)
    room_x, shaft = 203, 957
    ready = area_change + entrance
    direct = ceil((left - room_x) / RAW_CAP)
    east = ceil((shaft - room_x) / RAW_CAP)
    west = ceil((shaft - right) / RAW_CAP)
    available = DEADLINE - ready
    return dict(map_sha256=carry.digest(map_path), earliest_area_change=area_change, earliest_room_control=ready,
                required_latch=DEADLINE, granted_room_x=room_x, mouth_min_x=left, mouth_max_x=float(right),
                direct_no_terrain_steps=direct, direct_no_terrain_latch=ready + direct,
                direct_shortfall_updates=ready + direct - DEADLINE,
                east_shaft_east_steps=east, east_shaft_west_steps=west, east_shaft_latch=ready + east + west,
                east_shaft_shortfall_updates=ready + east + west - DEADLINE,
                required_direct_x=float(left - available * RAW_CAP),
                required_east_shaft_x=float(shaft - (available - west) * RAW_CAP))


def main():
    runtime = carry.load(ROOT / "toolchain.json")
    source_path = "src/prg.asm"
    verified = runtime["game_disassembly"]["verification"]["source_files_sha256"][source_path]
    assert carry.digest(ROOT / runtime["game_disassembly"]["source_path"] / source_path) == verified
    source = source_samples()
    attachments = possible_attachments(source)
    entrance = fixed_entrance()
    limits = bound(attachments[0]["earliest_transition"], entrance["minimum"])
    assert limits["direct_no_terrain_latch"] == 7720 and limits["east_shaft_latch"] == 7839
    print(json.dumps(dict(prg_sha256=verified, source=source, attachments=attachments,
                          entrance=entrance, limits=limits), indent=2))


if __name__ == "__main__":
    main()
