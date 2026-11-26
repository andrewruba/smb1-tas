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
                ("task", 3), ("engine", 8), ("y_high", 1)])


def collect():
    cases, points, instructions = {}, [], []
    for spec in json.loads((HERE / "verification-cases.json").read_text()):
        name = spec["name"]
        out = LOCAL / spec["directory"]
        native_out = LOCAL / spec["native_run"]
        manifest = json.loads((out / "validation.json").read_text())
        native_manifest = json.loads((native_out / "run.json").read_text())
        assert manifest["status"] == native_manifest["status"] == "complete"
        assert manifest["settings"] == {"PAL": 0, "NewPPU": 0}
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
        assert len(native) == len(rows)
        pairs = [(k, ALIASES.get(k, k)) for k in rows[0]
                 if k != "frame" and ALIASES.get(k, k) in native[0]]
        for r in native:
            f = int(r["frame"])
            assert all(at[f][a] == r[b] for a, b in pairs), (name, f)
        events = []
        keep = set(spec.get("checkpoints", []))
        for a, b in zip(rows, rows[1:]):
            if same(a) and same(b) and int(a["x_page"]) > 8 and int(b["x_page"]) <= 8:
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
                           corrections=events, flag_or_axe_hooks=0)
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
