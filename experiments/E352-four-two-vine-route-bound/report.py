#!/usr/bin/env python3
"""Check the fixed vine replays and the favorable timing calculation."""
import csv
import json
from fractions import Fraction
from hashlib import file_digest
from math import ceil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments/E352"
HIGH_MOVIE = "experiments/E019-code-inconsistencies/vine/candidates/facing3-high.fm2"
TELEPORT_MOVIE = "experiments/E020-teleport-control/continuation/candidates/teleport-to-8-1.fm2"
MAP = "experiments/E025-next-route-tests/roof/evidence/map-tiles.csv"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def replay(folder, movie):
    directory = LOCAL / folder
    validation = json.loads((directory / "validation.json").read_text())
    trace = directory / "trace.csv"
    assert validation["status"] == "complete"
    assert validation["trace_sha256"] == digest(trace)
    assert validation["hashes"]["movie"] == digest(ROOT / movie)
    with trace.open(newline="") as stream:
        rows = {
            int(row["frame"]): {key: int(value) for key, value in row.items() if key != "ram_hex"}
            for row in csv.DictReader(stream)
        }
    assert list(rows) == list(range(validation["start_frame"], validation["end_frame"] + 1))
    return rows, {"trace_sha256": digest(trace), **validation["hashes"]}


def first(rows, at_least=0, **fields):
    return next(
        frame for frame, row in rows.items()
        if frame >= at_least and all(row[key] == value for key, value in fields.items())
    )


def main():
    high, high_hashes = replay("high-001", HIGH_MOVIE)
    teleport, teleport_hashes = replay("teleport-001", TELEPORT_MOVIE)
    assert high_hashes["rom"] == teleport_hashes["rom"]
    assert high_hashes["emulator"] == teleport_hashes["emulator"]
    spawn = first(high, area_type=2, vine_count=2)
    auto_climb = first(high, area_type=2, engine=1)
    area_change = first(high, auto_climb, task=0)
    entry_setup = first(high, area_change, area_type=1, engine=7, vine_height=0)
    fully_grown = first(high, entry_setup, vine_height=96)
    release_height = first(high, fully_grown, y=152)
    room_ready = first(high, release_height, engine=8)
    assert (spawn, auto_climb, area_change, entry_setup, fully_grown, release_height, room_ready) == (
        7039, 7497, 7543, 7569, 7760, 7860, 7885
    )
    assert (high[entry_setup]["x"], high[entry_setup]["y"]) == (56, 240)
    for frame in range(release_height + 1, room_ready):
        assert high[frame]["x"] == 71
        assert high[frame]["climb_timer"] == room_ready - frame
    assert high[room_ready]["x"] == 75

    displacement = first(teleport, x_page=0, x=202)
    assert displacement == 7895 and teleport[displacement]["x_sub"] == 192
    assert teleport[displacement + 1]["x"] == 202
    assert first(teleport, displacement, state=0, y=176) == 7914
    latch = first(teleport, world=7, level=0, engine=3, pointer=48, warp_control=6)
    playable = first(teleport, latch, world=7, level=0, engine=8, pointer=48, entrance=0)
    assert (latch, playable) == (8390, 8605)

    with (ROOT / MAP).open(newline="") as stream:
        roof = {
            int(row["world_x"]): int(row["metatile"])
            for row in csv.DictReader(stream)
            if int(row["frame"]) == 7598 and int(row["screen_y"]) == 64
        }
    assert all(roof[x] == 97 for x in range(768, 960, 16))
    assert roof[960] == roof[976] == 0 and roof[992] == 97

    cap = Fraction(40, 16)
    earliest_spawn = 6584 + ceil((1016 - 56) / cap)
    first_growth_minimum = 4 * (32 // 2 - 1) + 1
    entrance_growth_minimum = 4 * (96 // 2 - 1) + 1
    # Up moves one pixel except on updates that carry the 32/256 fraction.
    assert 99 - 99 // 8 < 88 <= 100 - 100 // 8
    screen_setup = entry_setup - area_change
    side_switch = room_ready - release_height
    entrance_minimum = screen_setup + entrance_growth_minimum + 100 + side_switch
    shaft_x = 960 - 3
    east = ceil((shaft_x - 203) / cap)
    west = ceil((shaft_x - Fraction(812 * 16 + 15, 16)) / cap)
    earliest_latch = earliest_spawn + first_growth_minimum + entrance_minimum + east + west
    assert earliest_latch == 7729

    print(json.dumps({
        "replays": {
            "high": {
                "hashes": high_hashes, "source_spawn": spawn, "source_auto_climb": auto_climb,
                "source_area_change": area_change, "entrance_setup": entry_setup,
                "entrance_growth_complete": fully_grown, "entrance_climb_complete": release_height,
                "room_ready": room_ready, "room_ready_interval": high[room_ready]["interval"],
            },
            "teleport": {
                "hashes": teleport_hashes, "persistent_x202_displacement": displacement,
                "grounded_after_displacement": 7914, "world_eight_latch": latch, "playable_eight_one": playable,
            },
        },
        "bound": {
            "terrain_sha256": digest(ROOT / MAP), "earliest_source_spawn": earliest_spawn,
            "earliest_source_growth_delta": first_growth_minimum, "granted_source_climb_delta": 0,
            "entrance_phase_adjusted_minimum": entrance_minimum, "entrance_setup_delta": screen_setup,
            "entrance_release_delta": side_switch, "granted_room_x": 203,
            "east_steps": east, "west_steps": west, "earliest_latch": earliest_latch,
            "required_latch": 7710, "updates_past_required_latch": earliest_latch - 7710,
        },
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
