#!/usr/bin/env python3
"""Reproduce the archived five-slot/offset-13 4-2 source-pipe comparison."""

import csv
from hashlib import file_digest
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
SOURCE = ROOT / "external/smb1-disassembly"
TOOLCHAIN = json.loads((ROOT / "toolchain.json").read_text())
ROM = TOOLCHAIN["baseline"]["rom_file_sha256"]
FCEUX = TOOLCHAIN["fceux"]["binary_sha256"]
MOVIES = ROOT / "experiments"
E128 = MOVIES / "E128-four-two-clip-steering/candidates"
E130 = MOVIES / "E130-four-two-shelf-descent/candidates"
E218 = MOVIES / "E218-four-two-first-strip-coast/candidates"
E320 = MOVIES / "E320-four-two-fast-release-source/candidates"
NATIVE = LOCAL / "E128/agent-opening"


def digest(path):
    with path.open("rb") as handle:
        return file_digest(handle, "sha256").hexdigest()


def read(folder, episode="baseline"):
    result = {}
    with (folder / "trace.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            if row.get("episode_id", "baseline") != episode:
                continue
            frame, ram = int(row["frame"]), bytes.fromhex(row["ram_hex"])
            assert len(ram) == 2048 and frame not in result
            result[frame] = ram
    assert result
    return result


def pinned(folder, movie):
    receipt = json.loads((folder / "validation.json").read_text())
    hashes = receipt["hashes"]
    assert receipt["status"] == "complete" and hashes["rom"] == ROM and hashes["emulator"] == FCEUX
    assert digest(movie) == hashes["movie"] and digest(folder / "trace.csv") == receipt["trace_sha256"]
    rows = read(folder)
    assert list(rows) == list(range(receipt["start_frame"], receipt["end_frame"] + 1))
    return rows, dict(kind="pinned FCEUX", movie=str(movie.relative_to(ROOT)), movie_sha256=hashes["movie"],
                      trace_sha256=receipt["trace_sha256"], updates=len(rows))


def native(folder, episode, parent):
    receipt = json.loads((folder / "run.json").read_text())
    assert receipt["status"] == "complete" and receipt["hashes_sha256"]["rom"] == ROM
    assert receipt["hashes_sha256"]["movie"] == digest(parent)
    assert receipt["counters"]["control_replays"] == 1
    trace_hash = receipt["outputs_sha256"]["trace.csv"]
    assert digest(folder / "trace.csv") == trace_hash
    source = folder / "candidates" / f"{episode}.fm2"
    assert digest(source) == receipt["candidate_sha256"][source.name]
    rows = read(folder, episode)
    return rows, dict(kind="selected native history", movie=str(source.relative_to(ROOT)),
                      movie_sha256=digest(source), trace_sha256=trace_hash, updates=len(rows))


def camera(ram):
    return 256 * ram[0x71A] + ram[0x71C]


def actor_x(ram, slot):
    return 256 * ram[0x6E + slot] + ram[0x87 + slot]


def renderer(ram):
    return 256 * ram[0x725] + 16 * ram[0x726]


def position(frame, ram):
    flags = list(ram[0x0F:0x15])
    actors = [dict(slot=slot, id=ram[0x16 + slot], x=actor_x(ram, slot), y=ram[0xCF + slot],
                   state=ram[0x1E + slot], box=ram[0x49A + slot]) for slot, flag in enumerate(flags) if flag]
    return dict(frame=frame, x=256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256, y=ram[0xCE],
                camera=camera(ram), scroll=ram[0x775], saved_scroll=ram[0x6FF],
                renderer=renderer(ram), render_task=ram[0x71F], scroll_counter=ram[0x73D],
                engine=ram[0x0E], enemy_offset=ram[0x739], destination=list(ram[0x750:0x752]),
                flags=flags, actors=actors)


def snapshot(rows, frames):
    return [position(frame, rows[frame]) for frame in frames]


def bytes_for(path, label):
    start = path.read_text().split(f"{label}:\n", 1)[1]
    lines = []
    for line in start.splitlines():
        code = line.split(";", 1)[0].strip()
        if not code:
            continue
        if not code.startswith(".db"):
            break
        lines.append(code)
    return [int(value, 16) for value in re.findall(r"\$([a-f0-9]{2})", " ".join(lines))]


def area_objects(encoded):
    assert encoded[:2] == [0x48, 0x0F] and encoded[-1] == 0xFD
    page = 0
    for offset in range(2, len(encoded) - 1, 2):
        coord, kind = encoded[offset:offset + 2]
        row = coord & 15
        if kind & 128:
            page += 1
        elif row == 13 and not kind & 64:
            page = kind & 31
            continue
        x = 256 * page + (coord & 240)
        yield x, row, kind & 127


def source_data(stopped):
    recorded = TOOLCHAIN["game_disassembly"]["verification"]
    assert recorded["status"] == "byte_identical" and recorded["generated_rom_sha256"] == ROM
    prg, ram = SOURCE / "src/prg.asm", SOURCE / "src/ram.asm"
    for source in (prg, ram):
        assert digest(source) == recorded["source_files_sha256"][str(source.relative_to(SOURCE))]
    enemy_file, object_file = SOURCE / "src/levels/enemies.asm", SOURCE / "src/levels/objects.asm"
    enemy = bytes_for(enemy_file, "E_UndergroundArea2")
    assert enemy[2:5] == [0x1E, 0x2F, 0x60]
    assert enemy[11:18] == [0x3B, 0x82, 0x8B, 0x02, 0xFE, 0x42, 0x68]
    buzzy, wrong_record = [5 * 256 + (enemy[i] & 240) for i in (13, 15)]
    assert (buzzy, wrong_record) == (1408, 1520)
    right_width, extension = 255, 48
    spawn_min, spawn_max = buzzy - right_width - extension, buzzy - right_width
    wrong_camera = wrong_record - right_width - extension
    assert (spawn_min, spawn_max, wrong_camera) == (1105, 1153, 1217)
    objects = list(area_objects(bytes_for(object_file, "L_UndergroundArea2")))
    pipes = [x for x, row, kind in objects if row < 12 and kind & 0x70 == 0x70]
    corridor_pipes = [x for x in pipes if 1152 <= x <= 1712]
    assert corridor_pipes == [1152, 1248, 1344, 1424, 1712]
    items = {0: "power-up question block", 3: "hidden 1-up", 4: "power-up brick", 5: "vine",
             6: "star", 8: "1-up brick", 11: "spring"}
    candidates = [dict(x=x, y=16 * row + 32, object=items[kind]) for x, row, kind in objects
                  if 880 <= x < 1712 and row < 12 and kind in items]
    assert [(row["x"], row["object"]) for row in candidates] == [
        (880, "power-up question block"), (1024, "vine"), (1296, "star"),
    ]
    assert not any(880 <= x < 1712 and row == 13 and kind in (0x48, 0x49, 0x4A) for x, row, kind in objects)
    next_pipe = min(x for x in pipes if x >= stopped["renderer"])
    # An idle renderer needs a new 32-pixel batch per two 16-pixel columns.
    batches = (next_pipe - stopped["renderer"]) // 32 + 1
    needed_scroll = 32 * batches - stopped["scroll_counter"]
    shape = dict(buzzy_x=buzzy, second_buzzy_offset=13, buzzy_camera_window=[spawn_min, spawn_max],
                 wrong_record_offset=15, wrong_record_x=wrong_record, wrong_record_camera=wrong_camera,
                 original_destination_offset=2, old_plant_left_margin=16, old_plant_erase_camera=1160 + 17,
                 vertical_pipes_through_next=corridor_pipes, next_vertical_pipe=next_pipe,
                 next_plant_x=next_pipe + 8, renderer_x_at_rest=stopped["renderer"],
                 more_parser_batches=batches, additional_scroll_pixels=needed_scroll,
                 next_pipe_earliest_camera=stopped["camera"] + needed_scroll,
                 other_item_writers=candidates, star_first_head_x=1296 - 8,
                 star_min_gap_before_buzzy_window_ends=1296 - 8 - spawn_max)
    source_hashes = {str(p.relative_to(SOURCE)): digest(p) for p in (prg, ram, enemy_file, object_file)}
    return shape, source_hashes


def audit():
    pins = {
        "e128_plant_free": (LOCAL / "E128/fceux-plant-free-approach-001", E128 / "plant-free-approach.fm2", (7079, 7095, 7139, 7140, 7141, 7152)),
        "e128_early": (LOCAL / "E128/fceux-early-latch-wrong-destination-001", E128 / "early-latch-wrong-destination.fm2", (7158, 7159, 7160, 7207)),
        "e128_stationary": (LOCAL / "E128/fceux-zero-scroll-wrong-destination-001", LOCAL / "E128/zero.fm2", (7159, 7160, 7161, 7168, 7208)),
        "e218_transfer": (LOCAL / "E218/fceux-transfer-001", E218 / "running-transfer-coast.fm2", (6938, 6982)),
        "e320_early": (LOCAL / "E320/fceux-earliest-distinct-entry-001", E320 / "earliest-distinct-entry.fm2", (7157, 7158, 7160, 7206)),
        "e320_camera": (LOCAL / "E320/fceux-closest-camera-001", E320 / "closest-camera.fm2", (7159, 7160)),
        "e130_early_plant": (LOCAL / "E130/fceux-near-pipe-interior-001", E130 / "near-pipe-interior.fm2", (7038, 7039, 7048)),
    }
    results, archived = {}, {}
    for name, (folder, movie, frames) in pins.items():
        rows, proof = pinned(folder, movie)
        archived[name] = rows
        results[name] = dict(proof, frames=snapshot(rows, frames))
    approach = "p7063-h27-q7101-h20"
    rows, proof = native(NATIVE / "late-transfer-001", approach, NATIVE / "gap-cross-001/candidates/j6978-h9-k7011-h7.fm2")
    results["bearing_approach"] = dict(proof, frames=snapshot(rows, (7147, 7148, 7152)))
    bearing_movie = NATIVE / "late-transfer-001/candidates" / f"{approach}.fm2"
    for name, episode in (("bearing_early", "d7159-from1347-x21568-n11"),
                          ("bearing_stationary", "d7160-from1348-x21581-n15")):
        bearing, proof = native(NATIVE / "cam1217-001", episode, bearing_movie)
        results[name] = dict(proof, frames=snapshot(bearing, (7155, 7159, 7160)))
        assert all(bearing[frame][0x0E] == 11 for frame in range(7155, 7161))

    plant_free = archived["e128_plant_free"]
    assert camera(plant_free[7139]) <= 1176 and camera(plant_free[7140]) == 1178
    assert plant_free[7139][0x0F] and plant_free[7139][0x16] == 13 and actor_x(plant_free[7139], 0) == 1160
    assert not plant_free[7140][0x0F] and [plant_free[f][0x739] for f in (7139, 7140, 7141)] == [13, 13, 15]
    assert camera(plant_free[7141]) == 1181 and sum(bool(flag) for flag in plant_free[7141][0x0F:0x14]) == 4
    assert (camera(plant_free[7095]), plant_free[7095][0x16 + 1], actor_x(plant_free[7095], 1)) == (1066, 13, 1432)

    zero = archived["e128_stationary"]
    assert zero[7159][0x739] == 15 and zero[7160][0x739] == 18 and zero[7160][0x0E] == 3
    assert zero[7159][0x750:0x752] == bytes((47, 0)) and zero[7160][0x750:0x752] == bytes((66, 8))
    assert all(camera(zero[frame]) == 1217 and zero[frame][0x6FF] == zero[frame][0x775] == 0
               and zero[frame][0x0F:0x15] == bytes((0, 1, 1, 1, 1, 0)) for frame in range(7160, 7209))
    assert max(renderer(zero[f]) for f in range(7160, 7209)) == 1600
    holder = position(7208, zero[7208])
    assert holder["renderer"] == 1600 and holder["render_task"] == 0 and holder["scroll_counter"] == 1
    shape, source_hashes = source_data(holder)
    assert shape["next_pipe_earliest_camera"] == 1344
    early_plant = archived["e130_early_plant"]
    assert not early_plant[7038][0x13] and early_plant[7039][0x13] == 1
    assert (camera(early_plant[7039]), actor_x(early_plant[7039], 4), early_plant[7039][0xD3],
            early_plant[7048][0xD3]) == (993, 1352, 160, 155)
    return dict(observations=results, source=shape, source_sha256=source_hashes,
                new_emulator_runs=0, new_controller_histories=0)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
