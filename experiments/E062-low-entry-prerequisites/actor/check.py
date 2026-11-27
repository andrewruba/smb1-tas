#!/usr/bin/env python3
"""Reproduce the actor audit from retained files and arithmetic; never emulate."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "external/smb1-disassembly/src/prg.asm"
E015 = "local/experiments/E015/fceux-slot0-completed-001"
R000 = "local/experiments/E025/fresh-r000-001"
MOVIE = "experiments/E015-bill-route-rebuild/double-stomp/candidates/slot0-completed.fm2"
BASELINE = "movies/reference/happylee-smb-warps-1715M.fm2"
VALIDATION = "experiments/E015-bill-route-rebuild/milestones/slot0-completion-validation.json"
PINS = [
    SOURCE, MOVIE, BASELINE, VALIDATION,
    E015 + "/trace.csv", E015 + "/validation.json", E015 + "/complete.txt",
    R000 + "/trace.csv", R000 + "/columns.csv", R000 + "/validation.json",
    R000 + "/complete.txt",
    "experiments/E013-bill-direction/inspect_fceux.lua",
    "experiments/E025-next-route-tests/fresh/observe.lua",
]


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def rows(path):
    with (ROOT / path).open() as f:
        return list(csv.DictReader(f))


def table(source, label):
    lines = source.split(label + ":", 1)[1].splitlines()[1:]
    values = []
    for line in lines:
        code = line.split(";", 1)[0]
        if ".db" not in code:
            break
        values.extend(int(v, 16) for v in re.findall(r"\$([0-9a-f]{2})", code))
    return values


def state(row, slot, prefix):
    def e(name):
        return int(row[f"{prefix}{name}{slot}"])
    speed = int(row["speed" if prefix else "x_speed"])
    enemy = {
        "slot": slot, "flag": e("flag"), "id": e("id"), "state": e("state"),
        "x_integer": e("page") * 256 + e("x"), "y_low": e("y"),
        "direction": e("dir"),
    }
    if prefix:
        enemy["y_high"] = e("y_high")
        enemy["raw_vx"] = e("speed")
    else:
        enemy["x_fraction"] = e("fraction")
        enemy["x"] = enemy["x_integer"] + e("fraction") / 256
    return {
        "trace_frame": int(row["frame"]), "world_index": int(row["world"]),
        "level_index": int(row["level"]), "engine": int(row["engine"]),
        "mario": {
            "x": int(row["x_page"]) * 256 + int(row["x"]) + int(row["x_sub"]) / 256,
            "y": int(row["y"]), "y_high": int(row["y_high"]),
            "state": int(row["state"]), "raw_vx": speed,
            "signed_vx": speed if speed < 128 else speed - 256,
        },
        "enemy": enemy,
    }


def derive():
    pins = {path: digest(path) for path in PINS}
    validation = json.loads((ROOT / VALIDATION).read_text())
    old_run = next(r for r in validation["runs"] if r["local_run"] == E015)
    assert validation["canonical_movie"] == MOVIE
    assert validation["movie_sha256"] == pins[MOVIE] == old_run["hashes"]["movie"]
    assert old_run["status"] == "complete" and old_run["settings"] == {"PAL": 0, "NewPPU": 0}
    assert old_run["trace_sha256"] == pins[E015 + "/trace.csv"]
    assert json.loads((ROOT / (E015 + "/validation.json")).read_text())["hashes"] == old_run["hashes"]
    assert (ROOT / (E015 + "/complete.txt")).read_text().strip() == "ok"
    baseline_validation = json.loads((ROOT / (R000 + "/validation.json")).read_text())
    assert baseline_validation["status"] == "complete"
    assert baseline_validation["input_interventions"] == 0
    assert baseline_validation["hashes"]["movie"] == pins[BASELINE]
    assert baseline_validation["hashes"]["game_source"] == pins[SOURCE]
    for name in ("trace.csv", "columns.csv"):
        assert baseline_validation["output_sha256"][name] == pins[R000 + "/" + name]

    e015_rows = {int(r["frame"]): r for r in rows(E015 + "/trace.csv")}
    r000_rows = {int(r["frame"]): r for r in rows(R000 + "/trace.csv")}
    e015_frames = [12292, 12293, 12308, 12324, 12330, 12331, 12332, 12334, 12338, 12340]
    r000_frames = [12208, 12243, 12268, 12272, 12273]
    e015_states = [state(e015_rows[f], 0, "") for f in e015_frames]
    r000_states = [state(r000_rows[f], 1, "enemy_") for f in r000_frames]
    assert e015_states[0]["enemy"]["id"] == 14
    assert e015_states[1]["enemy"]["id"] == 0
    assert e015_states[1]["enemy"]["direction"] == 1
    assert e015_states[1]["mario"]["x"] == 3212.375
    assert e015_states[1]["enemy"]["x_integer"] == 3217
    deep = [state(e015_rows[f], 0, "") for f in range(12324, 12341)
            if 194 <= int(e015_rows[f]["y0"]) <= 224]
    assert deep and all(s["enemy"]["flag"] == 1 and s["enemy"]["id"] == 0
                        and s["enemy"]["state"] == 1 for s in deep)
    assert max(s["enemy"]["x"] for s in deep) == 3231.5
    assert deep[0]["trace_frame"] == 12331
    assert all(s["engine"] == 8 and s["mario"]["y_high"] == 1 for s in e015_states)
    apex = r000_states[1]
    assert apex["mario"]["x"] == 3148.9375
    assert (apex["enemy"]["x_integer"], apex["enemy"]["y_low"]) == (3231, 62)

    terrain = {}
    for row in rows(R000 + "/columns.csv"):
        x = int(row["world_column"]) * 16
        if int(row["visit"]) == 12 and x in (3216, 3232, 3248, 3264, 3280, 3296, 3312):
            tiles = bytes.fromhex(row["tiles_hex"])
            assert len(tiles) == 13
            terrain[str(x)] = {
                "trace_frame": int(row["frame"]), "tiles_hex": row["tiles_hex"],
                "nonzero_rows": [[32 + 16 * i, t] for i, t in enumerate(tiles) if t],
            }
    assert not terrain["3232"]["nonzero_rows"]
    assert not terrain["3264"]["nonzero_rows"] and not terrain["3280"]["nonzero_rows"]
    assert terrain["3248"]["nonzero_rows"][0] == [128, 0x61]
    assert terrain["3296"]["nonzero_rows"][0] == [80, 0x61]

    source = (ROOT / SOURCE).read_text()
    bbox = table(source, "BoundBoxCtrlData")
    player_box, koopa_box = bbox[4:8], bbox[12:16]
    assert player_box == [3, 20, 13, 32] and koopa_box == [2, 9, 14, 21]
    shell_speed = table(source, "KickedShellXSpdData")[0] / 16
    player_speed = table(source, "MaxRightXSpdData")[0] / 16
    assert (shell_speed, player_speed) == (3, 2.5)
    margin = player_box[2] - koopa_box[0]
    # Even t preserves the kick's collision-test parity. At integer equal-X
    # kickoff, both coordinate displacements are integral at these offsets.
    chase = []
    for t in (0, 20, 22, 24):
        shell_x = 3232 + shell_speed * t
        player_x = 3232 + player_speed * t
        chase.append({
            "offset_from_kick": t, "shell_collision_x": shell_x,
            "shell_post_update_x": shell_x + shell_speed,
            "mario_x_granting_full_speed": player_x,
            "coordinate_gap": shell_x - player_x,
            "horizontal_overlap": shell_x + koopa_box[0] <= player_x + player_box[2],
        })
    assert margin == 11 and chase[2]["horizontal_overlap"] and not chase[3]["horizontal_overlap"]
    assert chase[2]["shell_collision_x"] == 3298
    probes = table(source, "BlockBuffer_X_Adder")
    assert (probes[14], probes[16], probes[19]) == (8, 12, 13)
    labels = ["RunNormalEnemies", "MoveNormalEnemy", "PlayerEnemyCollision",
              "HandlePECollisions", "ChkForDemoteKoopa", "HandleStompedShellE",
              "EnemyFacePlayer", "PlayerBGCollision", "ImpedePlayerMove",
              "EnemyToBGCollisionDet", "PlayerEnemyDiff", "SubtEnemyYPos",
              "BoundBoxCtrlData", "SprObjectCollisionCore", "BlockBuffer_X_Adder"]
    source_lines = source.splitlines()
    anchors = {label: source_lines.index(label + ":") + 1 for label in labels}
    return {
        "scope": "Retained FCEUX traces and source arithmetic only; no new input history, replay, or timing gain.",
        "pins_sha256": pins,
        "provenance": {
            "e015_movie": MOVIE, "e015_archive": E015,
            "original_provisional_movie_name": "slot0-completed-ordinary.fm2",
            "canonical_movie_is_same_bytes": True,
            "e015_old_replay_8_3_ready": old_run["world8_3_ready"],
            "r000_archive": R000,
            "frame_convention": "Existing CSV frame labels from the pinned after-frame observers; no new callback ownership calibration.",
            "e015_limit": "Selected-byte trace omits enemy Y-high, vertical forces, stored boxes and collision bits; no full-RAM recontact proof is inferred.",
        },
        "e015_selected_states": e015_states,
        "r000_selected_states": r000_states,
        "retained_deep_actor_window": {
            "first_trace_frame": deep[0]["trace_frame"], "last_trace_frame": deep[-1]["trace_frame"],
            "count": len(deep), "enemy_y_low_range": [194, 224],
            "maximum_enemy_x": max(s["enemy"]["x"] for s in deep),
            "stopped_shell_observed": False, "low_actor_at_or_beyond_3264_observed": False,
        },
        "terrain_from_r000": terrain,
        "source_label_lines": anchors,
        "right_kick_necessary_condition": {
            "expression": "floor(MarioX) <= floor(stationaryShellX), for nearby same-area objects",
            "conservative_hypothetical_shell_integer_x_upper_bound": 3232,
            "island_head_overlap_threshold": 3248 - probes[14],
            "right_kick_from_island_head_overlap_possible_for_this_shell": False,
        },
        "optimistic_chase": {
            "assumptions": [
                "A new deep stop and right kick are granted, not observed in this E015 suffix.",
                "Kick collision-time shell integer X=3232 and Mario integer X=3232; equal subpixels used for the displayed examples.",
                "Mario makes uninterrupted 2.5px/update progress; shell makes3px/update with no turn, pause or other position writer.",
                "Enemy boxes precede that update's enemy movement; even offsets preserve player/enemy collision-test parity.",
                "Only horizontal overlap is granted; vertical return and collision-bit clearing remain separate unproved prerequisites.",
            ],
            "small_player_bbox": player_box, "koopa_bbox": koopa_box,
            "shell_pixels_per_update": shell_speed, "mario_pixels_per_update": player_speed,
            "maximum_integer_coordinate_gap_for_overlap": margin,
            "last_possible_even_offset_with_equal_integer_kick_x": 22,
            "far_wall_x": 3296, "first_even_offset_reaching_far_wall": 22,
            "selected_offsets": chase,
            "island_side_threshold": 3248 - probes[19],
            "island_right_foot_threshold": 3248 - probes[16],
            "scope_limit": "A hypothetical ordinary same-X chase bound, not a proof excluding all actor transport or position-changing interactions.",
        },
        "early_demotion_comparison": {
            "r000_trace_frame": 12243,
            "enemy_integer_x_minus_mario_x": apex["enemy"]["x_integer"] - apex["mario"]["x"],
            "meaning": "The retained first-apex enemy pose is far ahead of Mario; no reachable early rightward demotion at that pose is established.",
        },
        "missing_prerequisite": "An affordable controller-reachable low actor near/after3264, or a separate demonstrated mechanism that preserves/rebuilds contact after the island.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write this audit's derived evidence only")
    args = parser.parse_args()
    actual = derive()
    path = HERE / "evidence.json"
    if args.write:
        path.write_text(json.dumps(actual, indent=2) + "\n")
    else:
        assert json.loads(path.read_text()) == actual, "Pinned files or derived evidence changed"
    print(f"Verified {len(PINS)} file pins, 15 retained states, 7 terrain columns and the scoped22-update chase bound; no emulation.")


if __name__ == "__main__":
    main()
