#!/usr/bin/env python3
"""Bound 8-4 room-two startup using saved stock NES observations and source rules."""

import argparse
import csv
import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODEL = ROOT / "experiments/E108-eight-four-final-acceleration-bound/model.py"
PHYSICS = ROOT / "local/experiments/E017/physics-baseline-001"
GEOMETRY = ROOT / "local/experiments/E025/fresh-r000-001"
ACTORS = ROOT / "local/experiments/E082/r000-001"
SOURCE = ROOT / "external/smb1-disassembly/src/prg.asm"
EVIDENCE = HERE / "entrance-evidence.json"
START, CAP_FRAME, CONTACT_FRAME = 15917, 15949, 16162
FIRST_RELAXED_CONTACT = 15928
TICKS = 16
SPEED_CAP = 40
ARRIVAL_X = 1848
RAISED_PIPE_X = 2432
RIGHT_FOOT_ADDER = 12

SPEC = importlib.util.spec_from_file_location("horizontal", MODEL)
horizontal = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(horizontal)


def input_observations():
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    baseline = toolchain["baseline"]
    pins = {
        "movie": horizontal.digest(ROOT / baseline["movie_path"]),
        "rom": baseline["rom_file_sha256"],
        "emulator": toolchain["fceux"]["binary_sha256"],
    }
    assert pins["movie"] == baseline["movie_sha256"]
    physics = json.loads((PHYSICS / "validation.json").read_text())
    geometry = json.loads((GEOMETRY / "validation.json").read_text())
    actors = json.loads((ACTORS / "validation.json").read_text())
    assert physics["status"] == geometry["status"] == "complete"
    assert physics["start_frame"] == geometry["start_frame"] == 1
    assert physics["settings"] == geometry["settings"] == {"PAL": 0, "NewPPU": 0}
    assert geometry["input_interventions"] == actors["input_interventions"] == 0
    assert actors["original_start"]
    for recorded in (physics["hashes"], geometry["hashes"], actors["file_sha256"]):
        assert all(recorded[key] == value for key, value in pins.items())
    paths = {
        PHYSICS / "trace.csv": physics["trace_sha256"],
        GEOMETRY / "columns.csv": geometry["output_sha256"]["columns.csv"],
        ACTORS / "trace.csv": actors["output_sha256"]["trace.csv"],
        SOURCE: toolchain["game_disassembly"]["verification"]["source_files_sha256"]["src/prg.asm"],
    }
    assert all(horizontal.digest(path) == sha for path, sha in paths.items())
    paths[MODEL] = horizontal.digest(MODEL)
    return pins, {str(path.relative_to(ROOT)): sha for path, sha in paths.items()}


def check_geometry():
    wanted = {115, 116, 152}
    with (GEOMETRY / "columns.csv").open(newline="") as stream:
        columns = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
                   for row in csv.DictReader(stream)
                   if row["visit"] == "15" and int(row["world_column"]) in wanted}
    assert set(columns) == wanted
    assert columns[115] == bytes.fromhex("62000000000000000012141414")
    assert columns[116] == bytes.fromhex("62000000000000000013151515")
    assert columns[152][4] == 0x10
    # Ten updates at +2 raw per update from rest travel at most 6.875 px.
    # The initial feet remain over the decorative pipe and the head is below
    # the Y32 ceiling even if the startup jump gets its full rise.
    initial_travel_ticks = sum(2 * update for update in range(1, 11))
    assert 1840 <= ARRIVAL_X - initial_travel_ticks / TICKS
    assert ARRIVAL_X + initial_travel_ticks / TICKS + 3 < 1872
    with (ACTORS / "trace.csv").open(newline="") as stream:
        rows = [row for row in csv.DictReader(stream)
                if START <= int(row["frame"]) <= CONTACT_FRAME]
    for row in rows[:11]:
        # The centered arrival plant stays down while Mario stays this close.
        assert (row["flag0"], row["id0"], row["page0"], row["x0"], row["y0"]) == (
            "1", "13", "7", "56", "176")
    seen = {int(row[f"id{slot}"]) for row in rows
            for slot in range(6) if row[f"flag{slot}"] != "0"}
    assert seen == {0, 2, 13, 14}
    return sorted(seen)


def read_startup():
    with (PHYSICS / "trace.csv").open(newline="") as stream:
        rows = {int(row["frame"]): {key: int(value) for key, value in row.items()}
                for row in csv.DictReader(stream)
                if START <= int(row["frame"]) <= CAP_FRAME}
    start = rows[START]
    assert horizontal.position(start) == ARRIVAL_X * TICKS
    assert (start["state"], start["y"], start["y_high"]) == (0, 144, 1)
    assert horizontal.key_for(start) == (0, 0, 0, 1, 0, False, 0)
    for frame in range(START, CAP_FRAME + 1):
        row = rows[frame]
        assert (row["world"], row["level"], row["mode"], row["task"],
                row["engine"], row["area_type"], row["swimming"]) == (7, 3, 1, 3, 8, 3, 0)
        assert row["collision"] == 255 and row["side_timer"] == 0
        if frame == START:
            continue
        before = rows[frame - 1]
        raw = row["saved_pad"]
        grounded = before["state"] == 0
        fresh_a = raw & ~before["previous_ab"] & 128
        args = horizontal.input_class(raw, grounded, grounded and not fresh_a)
        after = horizontal.step(horizontal.key_for(before), *args)
        assert after == horizontal.key_for(row), frame
        assert horizontal.position(before) + after[0] == horizontal.position(row), frame
    assert horizontal.key_for(rows[CAP_FRAME])[0] == SPEED_CAP
    return rows


def masked_step(key, args, mask):
    """Extend E108 with separate LR bits for friction and ground facing."""
    if mask == 3:
        return horizontal.step(key, *args)
    raw_lr, lr, non_a, b, ground = args
    speed, force, absolute, facing, moving, running, timer = key
    timer = max(0, timer - 1)
    ground_run = ground and lr == moving
    run_cap = (ground_run and (b or timer)) or (not ground and absolute >= 25)
    if ground_run and b:
        timer = 10
    cap = SPEED_CAP if run_cap else 24
    friction = 228 if run_cap else (208 if running or absolute >= 33 else 152)
    if facing != moving:
        friction *= 2
    if ground:
        if absolute >= 28:
            running = True
        elif non_a:
            if raw_lr == moving:
                running = False
            elif absolute < 11:
                moving = facing
                speed = force = 0
        if lr:
            facing = lr
    if ground or lr:
        effective = lr & mask
        if effective or speed:
            add = effective & 1 if effective else speed < 0
            delta, force = divmod(force + (friction if add else -friction), 256)
            speed = min(cap, speed + delta) if add else max(-cap, speed + delta)
        absolute = abs(speed)
    if speed:
        moving = 1 if speed > 0 else 2
    return speed, force, absolute, facing, moving, running, timer


def relaxed_x(start, allow_masks):
    cache = {}
    states = {horizontal.key_for(start): horizontal.position(start)}
    maxima = {START: horizontal.position(start)}
    transitions, max_frontier = 0, 1
    for frame in range(START + 1, CAP_FRAME + 1):
        following = {}
        can_mask = allow_masks and frame >= FIRST_RELAXED_CONTACT
        for key, x in states.items():
            cache_key = key, can_mask
            outputs = cache.get(cache_key)
            if outputs is None:
                masks = range(4) if can_mask else (3,)
                outputs = tuple({masked_step(key, args, mask) for args in horizontal.CHOICES for mask in masks})
                cache[cache_key] = outputs
            transitions += len(outputs)
            for next_key in outputs:
                next_x = x + next_key[0]
                if next_x > following.get(next_key, -1):
                    following[next_key] = next_x
        states = following
        maxima[frame] = max(states.values())
        max_frontier = max(max_frontier, len(states))
    return maxima, {"frontier_max": max_frontier, "transitions": transitions,
                    "x_at_cap_frame": maxima[CAP_FRAME] / TICKS}


def correction_bound(maxima):
    largest = 0
    for frame in range(FIRST_RELAXED_CONTACT, CAP_FRAME + 1):
        # The first reset can add at most one pixel at nonpositive speed,
        # or keep the cap-sized displacement minus the westward correction.
        x = maxima[frame - 1] + max(TICKS, SPEED_CAP - TICKS)
        recovery = {0: 0}
        for _ in range(frame, CAP_FRAME):
            following = {}
            for speed, delta in recovery.items():
                next_speed = min(SPEED_CAP, speed + 2)
                following[next_speed] = max(following.get(next_speed, -1), delta + next_speed)
                following[0] = max(following.get(0, -1), delta + max(TICKS, next_speed - TICKS))
            recovery = following
        largest = max(largest, x + max(recovery.values()))
    return largest


def evidence():
    pins, hashes = input_observations()
    actor_ids = check_geometry()
    rows = read_startup()
    _, ordinary = relaxed_x(rows[START], False)
    masked, with_collision_masks = relaxed_x(rows[START], True)
    corrected = correction_bound(masked)
    maximum = max(masked[CAP_FRAME], corrected)
    contact = (RAISED_PIPE_X - RIGHT_FOOT_ADDER) * TICKS
    projected = maximum + SPEED_CAP * (CONTACT_FRAME - CAP_FRAME)
    assert projected == contact - 3
    return {
        "scope": "Stock NES SMB room two from the fixed R000 arrival, including ordinary friction and bounded background corrections. The later projection assumes the running cap and excludes new position writers or different contact geometry.",
        "pins": pins,
        "input_sha256": hashes,
        "arrival": {"frame": START, "x": ARRIVAL_X, "y": 144,
                    "horizontal_state": list(horizontal.key_for(rows[START]))},
        "verified_updates": CAP_FRAME - START,
        "observed_actor_ids_through_contact": actor_ids,
        "cap_frame": CAP_FRAME,
        "baseline_x_at_cap_frame": horizontal.position(rows[CAP_FRAME]) / TICKS,
        "ordinary_relaxation": ordinary,
        "collision_mask_relaxation": with_collision_masks,
        "first_relaxed_collision_frame": FIRST_RELAXED_CONTACT,
        "max_x_at_cap_frame_after_correction": corrected / TICKS,
        "contact": {"frame": CONTACT_FRAME, "required_x": contact / TICKS,
                    "max_x": projected / TICKS, "shortfall_ticks": contact - projected,
                    "ticks_per_pixel": TICKS},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check the committed evidence.")
    args = parser.parse_args()
    result = evidence()
    if args.check:
        if result != json.loads(EVIDENCE.read_text()):
            raise SystemExit("Entrance evidence differs from the reproduced bound.")
        print("Entrance evidence matches. The ordinary contact remains 3/16 pixel short.")
    else:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
