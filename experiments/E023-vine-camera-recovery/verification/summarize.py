#!/usr/bin/env python3
"""Check original-start E023 replays and retain compact instruction evidence."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / "local/experiments/E023"
ALIASES = {"x_speed": "speed", "x_force": "force", "area_pointer": "destination",
           "entrance_page": "entrance", "right_page": "screen_right_page",
           "scroll": "player_scroll"}
FIELDS = ["frame", "world", "level", "mode", "task", "engine", "state",
          "x_page", "x", "x_sub", "y", "y_high", "x_speed", "y_speed", "facing",
          "camera_page", "camera_x", "pos_for_scroll", "scroll", "scroll_amount",
          "climb_timer", "previous_ab", "saved_pad", "object_offset",
          "player_bbox_left", "player_bbox_bottom", "enemy_flag3", "enemy_id3",
          "enemy_page3", "enemy_x3", "enemy_y3", "enemy_y_high3",
          "enemy_bbox_right3", "enemy_bbox_top3", "platform_collision3"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def csv_bytes(rows):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode()


def collect():
    specifications = json.loads((HERE / "cases.json").read_text())
    cases, points, hooks_out = {}, [], []
    for case in specifications:
        name = case["name"]
        out = LOCAL / case["directory"]
        manifest = json.loads((out / "validation.json").read_text())
        assert manifest["status"] == "complete"
        assert manifest["settings"] == {"PAL": 0, "NewPPU": 0}
        assert sha(Path(manifest["movie"])) == manifest["hashes"]["movie"]
        assert sha(HERE / "trace.py") == manifest["hashes"]["driver"]
        assert sha(HERE / "trace.lua") == manifest["hashes"]["worker"]
        assert sha(out / "trace.csv") == manifest["trace_sha256"]
        assert sha(out / "hooks.csv") == manifest["hooks_sha256"]
        rows = list(csv.DictReader((out / "trace.csv").open()))
        first, last = manifest["start_frame"], manifest["end_frame"]
        assert [int(row["frame"]) for row in rows] == list(range(first, last + 1))
        at = {int(row["frame"]): row for row in rows}
        native = {}
        for row in csv.DictReader((LOCAL / case["native_run"] / "trace.csv").open()):
            if row["id"] == case["native_trial"] and first <= int(row["frame"]) <= last:
                native[int(row["frame"])] = row
        assert native
        pairs = None
        for frame, other in native.items():
            row = at[frame]
            pairs = [(k, ALIASES.get(k, k)) for k in row
                     if k != "frame" and ALIASES.get(k, k) in other]
            assert all(row[a] == other[b] for a, b in pairs), (name, frame)
        hooks = list(csv.DictReader((out / "hooks.csv").open()))
        events = []
        for row, following in zip(rows, rows[1:]):
            if (int(row["x_page"]) > 8 and row["engine"] == "8"
                    and row["world"] == "3" and row["level"] == "1"):
                events.append({"frame": int(row["frame"]),
                               "x": int(row["x_page"]) * 256 + int(row["x"]),
                               "camera": int(row["camera_page"]) * 256 + int(row["camera_x"]),
                               "following_frame": int(following["frame"]),
                               "following_x": int(following["x_page"]) * 256 + int(following["x"]),
                               "following_camera": int(following["camera_page"]) * 256 + int(following["camera_x"])})
        keep = set(case.get("checkpoint_frames", []))
        for event in events:
            keep.update(range(event["frame"] - 1, event["frame"] + 3))
        for row in hooks:
            if (row["site"] == "jump_start" or
                    row["site"] == "platform_land" and row["object_offset"] == "3"):
                keep.add(int(row["frame"]))
        for frame in sorted(keep):
            if frame in at:
                points.append({"case": name, **{k: at[frame][k] for k in FIELDS}})
        for row in hooks:
            if int(row["frame"]) in keep and row["site"] in (
                    "scroll_entry", "screen_clamp", "vine_offset", "vine_exit",
                    "platform_test", "platform_land", "platform_position",
                    "jump_check", "proc_jump", "jump_start", "ground_land"):
                if row["site"].startswith("platform_") and row["object_offset"] != "3":
                    continue
                hooks_out.append({"case": name, "site": row["site"],
                                  "cpu_a": row["cpu_a"], "cpu_x": row["cpu_x"],
                                  "cpu_y": row["cpu_y"], **{k: row[k] for k in FIELDS}})
        ending = [row for row in hooks if row["site"] in ("flag_contact", "axe_contact")]
        assert not ending
        if name == "late-control":
            assert (at[7513]["state"], at[7513]["y"], at[7513]["enemy_y3"]) == ("0", "80", "112")
            attempt = next(r for r in hooks if r["frame"] == "7604" and r["site"] == "proc_jump")
            assert attempt["state"] == "2"
            assert not any(r["frame"] == "7604" and r["site"] == "jump_start" for r in hooks)
            missed = next(r for r in hooks if r["frame"] == "7618" and
                          r["site"] == "platform_test" and r["object_offset"] == "3")
            assert int(missed["player_bbox_left"]) > int(missed["enemy_bbox_right3"])
        elif name == "lift-to-block":
            assert (at[7590]["state"], at[7590]["y"], at[7590]["platform_collision3"]) == ("0", "152", "3")
            assert any(r["frame"] == "7595" and r["site"] == "jump_start" for r in hooks)
            assert (at[7629]["state"], at[7629]["y"]) == ("0", "112")
        if name in ("second-fast", "second-lift", "repeat-continuation"):
            assert len(events) == 2
            assert [e["following_camera"] - e["camera"] for e in events] == [2, 1]
        if name in ("second-lift", "repeat-continuation"):
            assert (at[7738]["camera_x"], at[7738]["state"], at[7738]["y"],
                    at[7738]["enemy_y3"], at[7738]["platform_collision3"]) == ("211", "0", "35", "67", "3")
        cases[name] = {"manifest": manifest, "native_run": case["native_run"],
                       "native_trial": case["native_trial"], "matching_frames": len(native),
                       "common_fields": pairs, "large_events": events,
                       "flag_or_axe_hooks": len(ending)}
    summary = {"experiment": "E023", "cases": cases,
               "scope": "Original-start section replays; no full-run timing or unlogged-suffix validation."}
    return {"summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
            "checkpoints.csv": csv_bytes(points), "hooks.csv": csv_bytes(hooks_out)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    products = collect()
    destination = HERE / "evidence"
    if args.write:
        destination.mkdir(exist_ok=False)
        for name, data in products.items():
            (destination / name).write_bytes(data)
    else:
        for name, data in products.items():
            assert (destination / name).read_bytes() == data, name
    print("Verified E023 FCEUX evidence and all overlapping native fields.")


if __name__ == "__main__":
    main()
