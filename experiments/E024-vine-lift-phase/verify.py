#!/usr/bin/env python3
"""Audit original-start E024 FCEUX replays against native frame evidence."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E024"
OBSERVER = ROOT / "experiments/E023-vine-camera-recovery"
ALIASES = {"x_speed": "speed", "x_force": "force", "area_pointer": "destination",
           "entrance_page": "entrance", "right_page": "screen_right_page",
           "scroll": "player_scroll"}
FIELDS = ["frame", "state", "engine", "x_page", "x", "x_sub", "y", "y_high",
          "facing", "x_speed", "scroll", "camera_page", "camera_x", "climb_timer",
          "saved_pad", "previous_ab", "player_bbox_left", "player_bbox_bottom",
          "enemy_flag3", "enemy_id3", "enemy_y3", "enemy_y_dummy3",
          "enemy_bbox_right3", "enemy_bbox_top3", "platform_collision3"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table(rows):
    f = io.StringIO(newline="")
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()


def cam(r):
    return int(r["camera_page"]) * 256 + int(r["camera_x"])


def same(r):
    return all(int(r[k]) == v for k, v in
               [("world", 3), ("level", 1), ("area_type", 2), ("mode", 1),
                ("task", 3), ("engine", 8), ("y_high", 1),
                ("area_pointer", 47), ("entrance_page", 0)])


def collect():
    cases, points, instructions = {}, [], []
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    rom_hash = sha(ROOT / toolchain["baseline"]["local_rom_path"])
    assert rom_hash == toolchain["baseline"]["rom_file_sha256"]
    emulator_hash = sha(Path(toolchain["fceux"]["binary_path"]))
    assert emulator_hash == toolchain["fceux"]["binary_sha256"]
    runner_hash = sha(ROOT / toolchain["nesl"]["executable_path"])
    for spec in json.loads((HERE / "verification-cases.json").read_text()):
        name = spec["name"]
        out = LOCAL / spec["directory"]
        native_out = LOCAL / spec["native_run"]
        manifest = json.loads((out / "validation.json").read_text())
        native_manifest = json.loads((native_out / "run.json").read_text())
        assert manifest["status"] == native_manifest["status"] == "complete"
        assert manifest["settings"] == {"PAL": 0, "NewPPU": 0}
        assert manifest["hashes"]["rom"] == native_manifest["hashes"]["rom"] == rom_hash
        assert manifest["hashes"]["emulator"] == emulator_hash
        assert native_manifest["hashes"]["runner"] == runner_hash
        assert manifest["hashes"]["movie"] == native_manifest["hashes"]["movie"]
        assert sha(Path(manifest["movie"])) == manifest["hashes"]["movie"]
        for label, folder in [("verification", out), ("native", native_out)]:
            m = manifest if label == "verification" else native_manifest
            for key, suffix in [("driver", ".py"), ("worker", ".lua")]:
                assert sha(OBSERVER / label / ("trace" + suffix if label == "verification" else "run" + suffix)) == m["hashes"][key]
            assert sha(folder / "trace.csv") == m["trace_sha256"]
            assert (folder / "complete.txt").read_text() == "ok\n"
        assert sha(out / "hooks.csv") == manifest["hooks_sha256"]
        rows = list(csv.DictReader((out / "trace.csv").open()))
        first, last = manifest["start_frame"], manifest["end_frame"]
        assert [int(r["frame"]) for r in rows] == list(range(first, last + 1))
        at = {int(r["frame"]): r for r in rows}
        native = [r for r in csv.DictReader((native_out / "trace.csv").open())
                  if r["id"] == "baseline" and first <= int(r["frame"]) <= last]
        assert [int(r["frame"]) for r in native] == list(range(first, last + 1))
        pairs = [(k, ALIASES.get(k, k)) for k in rows[0]
                 if k != "frame" and ALIASES.get(k, k) in native[0]]
        assert len(pairs) == 156
        for r in native:
            f = int(r["frame"])
            assert all(at[f][a] == r[b] for a, b in pairs), (name, f)
        events = []
        keep = set(spec.get("checkpoints", []))
        for a, b in zip(rows, rows[1:]):
            if same(a) and same(b) and int(a["x_page"]) > 8 and int(b["x_page"]) <= 8:
                assert (a["state"], a["facing"]) == ("3", "0")
                event = dict(placement_frame=int(a["frame"]), correction_frame=int(b["frame"]),
                             placement_x=int(a["x_page"]) * 256 + int(a["x"]),
                             placement_y=int(a["y"]), before=cam(a), after=cam(b),
                             delta=cam(b) - cam(a))
                events.append(event)
                keep.update(range(int(a["frame"]) - 1, int(b["frame"]) + 2))
            if a["state"] != "0" and b["state"] == "0" and b["platform_collision3"] == "3":
                keep.add(int(b["frame"]))
        assert [[e["correction_frame"], e["delta"]] for e in events] == spec["expected_corrections"]
        hooks = list(csv.DictReader((out / "hooks.csv").open()))
        ending = [r for r in hooks if r["site"] in ("flag_contact", "axe_contact")]
        assert not ending
        causal = {}
        if name == "third-step":
            assert (at[8041]["state"], at[8041]["y"], at[8041]["platform_collision3"]) == ("0", "63", "3")
            jump = next(r for r in hooks if r["frame"] == "8042" and r["site"] == "jump_start")
            assert jump["facing"] == "0"
            causal = {"retimed_lift_landing": 8041, "fresh_jump_preserves_facing_zero": 8042}
        elif name == "camera-chain":
            for f in [8355, 8627, 8901, 9173, 9446, 9719]:
                r = at[f]
                assert (r["state"], r["facing"], r["scroll"], r["climb_timer"]) == ("3", "1", "1", "0")
                assert int(r["x_page"]) * 256 + int(r["x"]) == 1017
            edge = at[9680]
            assert cam(edge) == 985 and edge["state"] == "0" and edge["platform_collision3"] == "3"
            assert edge["player_bbox_left"] == edge["enemy_bbox_right3"] == "3"
            miss = next(r for r in hooks if r["frame"] == "9746" and r["site"] == "platform_test" and r["object_offset"] == "3")
            assert cam(miss) == 986 and miss["state"] == "2"
            assert miss["player_bbox_bottom"] == miss["enemy_bbox_top3"] == "157"
            assert (miss["player_bbox_left"], miss["enemy_bbox_right3"]) == ("3", "2")
            assert not any(r["site"] == "platform_land" and r["object_offset"] == "3" and int(r["frame"]) >= 9722 for r in hooks)
            causal = {"last_edge_overlapping_landing": 9680, "vertical_crossing_without_horizontal_overlap": 9746,
                      "player_left_world": 989, "lift_right_world": 988,
                      "scope": "Direct recovery onto this fixed-X lift; not a bound on every possible route."}
        keep.update(int(r["frame"]) for r in hooks if r["site"] == "jump_start")
        for f in sorted(keep):
            if f in at:
                points.append({"case": name, **{k: at[f][k] for k in FIELDS}})
        for r in hooks:
            if int(r["frame"]) not in keep or r["site"] not in (
                    "scroll_entry", "screen_clamp", "vine_offset", "vine_exit",
                    "platform_test", "platform_land", "platform_position", "jump_start"):
                continue
            if r["site"].startswith("platform_") and r["object_offset"] != "3":
                continue
            instructions.append({"case": name, "site": r["site"],
                                 "cpu_a": r["cpu_a"], "cpu_x": r["cpu_x"], "cpu_y": r["cpu_y"],
                                 **{k: r[k] for k in FIELDS}})
        cases[name] = dict(manifest=manifest, native_manifest=native_manifest,
                           matching_frames=len(native), common_fields=pairs,
                           corrections=events, causal_checks=causal, flag_or_axe_hooks=0)
    summary = dict(experiment="E024", cases=cases,
                   scope="Original-start section replays; no validation of inherited later suffixes or run-time gain.")
    return {"summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
            "checkpoints.csv": table(points), "hooks.csv": table(instructions)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    products = collect()
    out = HERE / "verification"
    if a.write:
        out.mkdir(exist_ok=False)
        for name, data in products.items():
            (out / name).write_bytes(data)
    else:
        for name, data in products.items():
            assert (out / name).read_bytes() == data, name
    print("Verified E024 original-start FCEUX replays and all native overlapping fields.")


if __name__ == "__main__":
    main()
