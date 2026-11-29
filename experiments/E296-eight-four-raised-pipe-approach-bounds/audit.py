#!/usr/bin/env python3
"""Reproduce the room-two decorative support and late Paratroopa bounds."""

import csv
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
LOCAL = ROOT / "local/experiments"
sys.path.insert(0, str(EXPERIMENTS / "E240-eight-four-fire-mario-comparison"))
from catalog import capture, observe_long, room  # noqa: E402
from observe import OUT, SOURCES, digest, load  # noqa: E402


ROOM_START, DEADLINE = 15917, 16183
ENVELOPE = EXPERIMENTS / "E129-eight-four-raised-side-clearance/entrance-evidence.json"
APEX = EXPERIMENTS / "E055-alternate-contact-routes/shell-pipe-route/facts.json"
BASELINE = LOCAL / "E025/fresh-r000-001"
DECORATIVE = EXPERIMENTS / "E089-eight-four-first-floor-jumps/candidates/early-decorative-pipe.fm2"
NEAR_MISS = EXPERIMENTS / "E129-eight-four-raised-side-clearance/candidates/three-update-arc.fm2"


def csv_rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def replay_hashes(runtime):
    return dict(rom=runtime["baseline"]["rom_file_sha256"], emulator=runtime["fceux"]["binary_sha256"])


def baseline_observations(runtime):
    report = load(BASELINE / "validation.json")
    expected = replay_hashes(runtime) | {"movie": runtime["baseline"]["movie_sha256"]}
    assert report["status"] == "complete" and report["input_interventions"] == 0
    assert all(report["hashes"][name] == value for name, value in expected.items())
    paths = {name: digest(BASELINE / name) for name in ("columns.csv", "trace.csv")}
    assert all(report["output_sha256"][name] == value for name, value in paths.items())
    columns = {int(row["world_column"]) * 16: bytes.fromhex(row["tiles_hex"]) for row in csv_rows(BASELINE / "columns.csv")
               if row["visit"] == "15" and 142 <= int(row["world_column"]) <= 153}
    assert sorted(columns) == list(range(2272, 2449, 16)) and all(tiles[0] == 0x62 for tiles in columns.values())
    assert (columns[2272][8], columns[2288][8]) == (0x12, 0x13)
    assert (columns[2432][4], columns[2448][4]) == (0x10, 0x11)
    assert columns[2400][7] == 0x5F and columns[2432][7] == columns[2448][7] == 0x62
    birth = next(row for row in csv_rows(BASELINE / "trace.csv")
                 if ROOM_START <= int(row["frame"]) <= DEADLINE and row["enemy_flag2"] != "0" and row["enemy_id2"] == "14")
    x = int(birth["enemy_page2"]) * 256 + int(birth["enemy_x2"])
    camera = int(birth["camera_page"]) * 256 + int(birth["camera_x"])
    observed = dict(frame=int(birth["frame"]), x=x, y=int(birth["enemy_y2"]), camera=camera)
    assert observed == dict(frame=16112, x=2480, y=184, camera=2181) and int(birth["enemy_speed2"]) == 248
    return observed, paths


def decorative_contact(runtime):
    folder = LOCAL / "E089/fceux-decorative-001"
    report = load(folder / "validation.json")
    hashes = replay_hashes(runtime) | {"movie": digest(DECORATIVE)}
    assert report["status"] == "complete" and report["trace_sha256"] == digest(folder / "trace.csv")
    assert all(report["hashes"][name] == value for name, value in hashes.items())
    rows = {int(row["frame"]): row for row in csv_rows(folder / "trace.csv") if 16098 <= int(row["frame"]) <= 16099}
    contact = rows[16099]
    assert int(rows[16098]["state"]) != 0 and int(contact["state"]) == 0
    x = 256 * int(contact["x_page"]) + int(contact["x"]) + int(contact["x_sub"]) / 256
    result = dict(frame=16099, x=x, y=int(contact["y"]), raw_speed=int(contact["x_speed"]))
    assert result == dict(frame=16099, x=2261.0625, y=128, raw_speed=40)
    return result | {"trace_sha256": report["trace_sha256"], "movie_sha256": hashes["movie"]}


def collision_counters(runtime, first, last):
    cases = {
        "E129": (LOCAL / "E129/fceux-three-update-arc-001", digest(NEAR_MISS), ROOM_START, {}),
        "3665M": (OUT / "3665M-001", SOURCES["3665M"]["movie_sha256"], 65208, {}),
        "3728M": (OUT / "3728M-002", SOURCES["3728M"]["movie_sha256"], 65166,
                  dict(worker=observe_long.WORKER, driver=Path(observe_long.__file__))),
    }
    out = {}
    for name, (path, pin, start, obs) in cases.items():
        report, frames = capture(path, pin, runtime, **obs)
        if start in frames:
            assert room(frames[start], 3, 1848)
        counters = [frames[start + f - ROOM_START][9] for f in range(first, last + 1)]
        out[name] = dict(trace_sha256=report["trace_sha256"], movie_sha256=pin, room_start=start,
                         first_frame=start + first - ROOM_START, counters=counters)
    return out


def descending_bound(updates):
    gravity = [30] * updates
    remaining = 4 * 256 - sum(gravity)
    for age in reversed(range(updates)):
        extra = min(144 - 30, remaining)
        gravity[age] += extra
        remaining -= extra
    assert remaining == 0
    # Acceleration on the last update contributes to final speed without moving Mario that update.
    offset = -4 * 256 * updates + sum((updates - 1 - age) * step for age, step in enumerate(gravity))
    return offset, gravity


def audit():
    runtime = load(ROOT / "toolchain.json")
    asm = ROOT / "external/smb1-disassembly/src/prg.asm"
    source = digest(asm)
    assert source == runtime["game_disassembly"]["verification"]["source_files_sha256"]["src/prg.asm"]
    actor, baseline = baseline_observations(runtime)
    observed = decorative_contact(runtime)
    data = load(ENVELOPE)
    cap_frame = data["cap_frame"]
    cap_x = data["collision_mask_relaxation"]["x_at_cap_frame"]
    assert (cap_frame, cap_x) == (15949, 1887.3125)

    def player_x(frame):
        return cap_x + 2.5 * (frame - cap_frame)

    required_foot_x = 2272 - 12
    first_pipe = next(f for f in range(cap_frame, DEADLINE) if int(player_x(f)) >= required_foot_x)
    last_pipe_support = 2304 - 3 - 1 / 16
    updates_to_raised_pipe = next(age for age in range(1, 60) if int(last_pipe_support + 2.5 * age) >= 2432 - 12)
    apex_y = min(128 - 5 * age + 40 * age * (age - 1) / 512 for age in range(34))
    assert (first_pipe, player_x(first_pipe - 1), int(apex_y)) == (16099, 2259.8125, 45)
    decorative = dict(measured_contact=observed, first_horizontal_foot_frame=first_pipe,
                      previous_frame_x_bound=player_x(first_pipe - 1), required_foot_x=required_foot_x,
                      side_contact_x=2272 - 13, side_contact_y=160 - 24, last_supported_x=last_pipe_support,
                      minimum_updates_to_raised_foot=updates_to_raised_pipe,
                      running_jump_apex_y=apex_y, standing_head_min_integer_y=int(apex_y) + 4, ceiling_bottom_y=47)

    needed_camera = actor["x"] - 303
    prior_near = needed_camera - 2 + 80
    prior_far = needed_camera - 3 + 112
    birth = next(f for f in range(cap_frame + 1, actor["frame"] + 1) if int(player_x(f - 1)) >= prior_near)

    def edges(frame):
        return (int(player_x(frame)) + 14, int(actor["x"] - 0.5 * (frame - birth + 1)) + 2)

    overlap = next(f for f in range(birth, DEADLINE + 1) if edges(f)[0] >= edges(f)[1])
    counters = collision_counters(runtime, overlap - 1, overlap + 1)
    assert all(case["counters"] == [114, 115, 116] for case in counters.values())
    stomp = overlap + 1
    updates = DEADLINE - stomp
    offset, gravity = descending_bound(updates)
    natural_enemy_apex = min(map(int, load(APEX)["source_apex_by_dummy_phase"]))
    stomp_player_y = natural_enemy_apex + 9 - 32
    best_y = stomp_player_y + offset / 256
    max_enemy_y = (69 * 256 - 1 - offset) // 256 + 32 - 9
    assert (birth, overlap, stomp, best_y, max_enemy_y) == (16098, 16168, 16169, 77.78125, 132)
    paratroopa = dict(measured_birth=actor, needed_camera_x=needed_camera, minimum_prior_x_near=prior_near,
                     minimum_prior_x_far=prior_far, earliest_birth=birth, first_box_overlap=overlap,
                     one_update_earlier_edges=edges(overlap - 1), counter_observations=counters,
                     first_collision_update=stomp, last_pipe_update=DEADLINE, remaining_motion_updates=updates,
                     gravity_schedule=gravity, floor_enemy_apex_y=natural_enemy_apex,
                     floor_enemy_apex_foot_y=natural_enemy_apex + 24, highest_granted_stomp_player_y=stomp_player_y,
                     best_descending_y=best_y, largest_enemy_y_that_can_supply_height=max_enemy_y)
    return dict(new_gameplay_trials=0, source_sha256=source, baseline_sha256=baseline,
                entrance_evidence_sha256=digest(ENVELOPE), actor_apex_evidence_sha256=digest(APEX),
                decorative_pipe=decorative, later_paratroopa=paratroopa)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
