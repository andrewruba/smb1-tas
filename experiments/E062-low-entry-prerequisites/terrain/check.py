#!/usr/bin/env python3
"""Reconstruct the retained terrain audit from existing files; never run gameplay."""

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
TRACE = "local/experiments/E025/fresh-r000-001/trace.csv"
COLUMNS = "local/experiments/E025/fresh-r000-001/columns.csv"
FRAMES = (5131, 5132, 5133, 10196, 10197, 10215, 10217, 10218, 10219, 10241)
FIELDS = (
    "frame visit world level mode task engine state x_page x x_sub speed force "
    "y y_high y_speed y_force facing collision side_timer player_size "
    "player_status saved_pad"
).split()
RANGES = (
    (4, "1-1", 2560, 3167),
    (7, "4-1", 2784, 3599),
    (11, "8-1", 5504, 6015),
)
EXTRA_RAM = {
    "moving_direction": 0x45,
    "cached_absolute_speed": 0x700,
    "vertical_force": 0x709,
    "fall_force": 0x70A,
    "y_fraction": 0x416,
    "y_move_force": 0x433,
    "running_timer": 0x783,
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with (ROOT / path).open(newline="") as stream:
        return list(csv.DictReader(stream))


def db_table(source, label):
    lines = source.split(label + ":\n", 1)[1].splitlines()
    values = []
    for line in lines:
        if not line.strip().startswith(".db "):
            break
        values.extend(int(item.strip()[1:], 16)
                      for item in line.split(".db ", 1)[1].split(";", 1)[0].split(","))
    return values


def reconstruct():
    trace = read_csv(TRACE)
    frames = []
    for row in trace:
        if int(row["frame"]) not in FRAMES:
            continue
        item = {field: int(row[field]) for field in FIELDS}
        item["world_x"] = item["x_page"] * 256 + item["x"] + item["x_sub"] / 256
        item["active_enemy_slots_0_to_4"] = [
            {"slot": slot, "id": int(row[f"enemy_id{slot}"]),
             "x": int(row[f"enemy_page{slot}"]) * 256 + int(row[f"enemy_x{slot}"]),
             "y": int(row[f"enemy_y{slot}"])}
            for slot in range(5) if int(row[f"enemy_flag{slot}"])
        ]
        frames.append(item)
    assert [row["frame"] for row in frames] == list(FRAMES)

    columns = read_csv(COLUMNS)
    terrain = []
    for visit, level, start, end in RANGES:
        selected = {}
        for row in columns:
            x = int(row["world_column"]) * 16
            if int(row["visit"]) == visit and start <= x <= end:
                assert x not in selected, f"duplicate loaded column: visit {visit}, X{x}"
                tiles = bytes.fromhex(row["tiles_hex"])
                assert len(tiles) == 13
                selected[x] = (int(row["frame"]), row["tiles_hex"],
                               [32 + 16 * index for index, tile in enumerate(tiles) if tile])
        assert sorted(selected) == list(range(start, end + 1, 16))
        spans = []
        for x, (frame, tiles, nonzero_y) in sorted(selected.items()):
            if not spans or spans[-1]["nonzero_tile_y"] != nonzero_y:
                spans.append({"x_start": x, "x_end": x + 15,
                              "nonzero_tile_y": nonzero_y,
                              "column_count": 0, "first_loaded_frame": frame,
                              "last_loaded_frame": frame, "tile_vectors": []})
            span = spans[-1]
            span["x_end"] = x + 15
            span["column_count"] += 1
            span["last_loaded_frame"] = frame
            if tiles not in span["tile_vectors"]:
                span["tile_vectors"].append(tiles)
        terrain.append({"visit": visit, "level": level, "spans": spans})

    full_ram = None
    for row in read_csv("local/experiments/E060/r000-001/trace.csv"):
        if int(row["frame"]) == 5132:
            ram = bytes.fromhex(row["ram_hex"])
            assert int(row["owner"]) == 5132 and len(ram) == 2048
            full_ram = {"frame": 5132, "fields": {
                name: {"address": f"0x{address:04x}", "value": ram[address]}
                for name, address in EXTRA_RAM.items()}}
            original = next(row for row in frames if row["frame"] == 5132)
            for field, address in {"x_page": 0x6D, "x": 0x86, "x_sub": 0x400,
                                   "y": 0xCE, "speed": 0x57, "state": 0x1D}.items():
                assert ram[address] == original[field], f"E025/E060 disagree: {field}"
    assert full_ram is not None

    source = (ROOT / "external/smb1-disassembly/src/prg.asm").read_text()
    x_adders = db_table(source, "BlockBuffer_X_Adder")
    y_adders = db_table(source, "BlockBuffer_Y_Adder")
    offsets = [{"probe": name, "x": x_adders[index], "y": y_adders[index]}
               for name, index in (("head", 14), ("left_foot", 15),
                                   ("right_foot", 16), ("left_side", 17),
                                   ("right_side", 19))]
    assert [(row["x"], row["y"]) for row in offsets] == [
        (8, 18), (3, 32), (12, 32), (2, 24), (13, 24)]
    geometry = {"small_player_probes": offsets, "thresholds": []}
    for level, edge, pit_start in (("4-1", 2912, 2880), ("8-1", 5760, 5744)):
        geometry["thresholds"].append({
            "level": level, "terrain_left_edge": edge,
            "right_side_first_overlap_x": edge - 13,
            "right_foot_first_overlap_x": edge - 12,
            "head_first_overlap_x": edge - 8,
            "left_side_first_overlap_x": edge - 2,
            "last_floor_lost_at_x": pit_start - 3,
            "distance_from_lost_floor_to_right_foot": edge - 12 - (pit_start - 3),
        })
    return {"baseline_after_frame_states": frames, "frame_5132_extra_ram": full_ram,
            "loaded_terrain": terrain, "source_derived_geometry": geometry}


def main():
    evidence = json.loads((HERE / "evidence.json").read_text())
    assert evidence["new_input_histories"] == evidence["new_emulator_runs"] == 0
    for path, expected in evidence["inputs_sha256"].items():
        assert sha256(ROOT / path) == expected, f"input hash mismatch: {path}"
    validation = json.loads((ROOT / "local/experiments/E025/fresh-r000-001/validation.json").read_text())
    for name in ("trace.csv", "columns.csv"):
        assert validation["output_sha256"][name] == sha256(ROOT / Path(TRACE).parent / name)
    assert validation["status"] == "complete" and validation["input_interventions"] == 0
    assert validation["hashes"]["movie"] == sha256(ROOT / "movies/reference/happylee-smb-warps-1715M.fm2")
    assert validation["hashes"]["game_source"] == sha256(ROOT / "external/smb1-disassembly/src/prg.asm")
    run = json.loads((ROOT / "local/experiments/E060/r000-001/run.json").read_text())
    assert run["status"] == "complete" and run["original_start"] and run["new_input_histories"] == 0
    assert run["outputs_sha256"]["trace.csv"] == sha256(ROOT / "local/experiments/E060/r000-001/trace.csv")
    assert evidence["observations"] == reconstruct(), "retained observations differ from inputs"
    print("E062 terrain audit verified: archived states, loaded columns, source geometry; zero gameplay")


if __name__ == "__main__":
    main()
