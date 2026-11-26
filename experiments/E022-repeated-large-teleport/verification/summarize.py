#!/usr/bin/env python3
"""Validate E022 original-start replays and retain compact, immutable evidence."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
LOCAL = ROOT / "local/experiments/E022"
CASES = {
    "camera-step": ("fceux-camera-step-002", "pulse-4-gap-16-jump"),
    "repeated-far": ("fceux-repeated-far-001", "pulse-1-gap-32-jump"),
    "held-lr": ("fceux-held-lr-001", "hold-03"),
}
ALIASES = {"x_speed": "speed", "x_force": "force", "area_pointer": "destination",
           "entrance_page": "entrance", "right_page": "screen_right_page",
           "scroll": "player_scroll"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def csv_bytes(rows):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode()


def collect():
    native = {name: {} for _, name in CASES.values()}
    for row in csv.DictReader((LOCAL / "facing3-001/trace.csv").open()):
        if row["id"] in native:
            native[row["id"]][int(row["frame"])] = row
    points, instructions, cases = [], [], {}
    selected_frames = {7498, 7499, 7500, 7501, 7552, 7553, 7554, 7555,
                       7556, 7579, 7580, 7581, 7582, 7583, 8011}
    field_names = ["frame", "world", "level", "mode", "task", "engine", "state",
                   "x_page", "x", "y", "y_high", "facing", "camera_page",
                   "camera_x", "pos_for_scroll", "scroll", "scroll_amount",
                   "platform_scroll", "climb_timer", "side_timer", "saved_pad"]
    for name, (directory, trial) in CASES.items():
        out = LOCAL / directory
        manifest = json.loads((out / "validation.json").read_text())
        assert manifest["status"] == "complete"
        assert manifest["settings"] == {"PAL": 0, "NewPPU": 0}
        movie = HERE.parent / "candidates" / (name + ".fm2")
        assert sha(movie) == manifest["hashes"]["movie"]
        assert sha(HERE / "trace.py") == manifest["hashes"]["driver"]
        assert sha(HERE / "trace.lua") == manifest["hashes"]["worker"]
        assert sha(out / "trace.csv") == manifest["trace_sha256"]
        assert sha(out / "hooks.csv") == manifest["hooks_sha256"]
        rows = list(csv.DictReader((out / "trace.csv").open()))
        assert [int(row["frame"]) for row in rows] == list(range(7495, 8012))
        overlap, compared = 0, None
        for row in rows:
            frame = int(row["frame"])
            if frame in native[trial]:
                other = native[trial][frame]
                pairs = [(k, ALIASES.get(k, k)) for k in row
                         if k != "frame" and ALIASES.get(k, k) in other]
                assert all(row[a] == other[b] for a, b in pairs), (name, frame)
                compared = pairs
                overlap += 1
            if frame in selected_frames:
                points.append({"case": name, **{k: row[k] for k in field_names}})
        assert overlap == 512
        hooks = list(csv.DictReader((out / "hooks.csv").open()))
        assert not any(row["site"] in ("flag_contact", "axe_contact") for row in hooks)
        for row in hooks:
            if int(row["frame"]) in selected_frames and row["site"] in (
                    "scroll_entry", "screen_clamp", "bg_collision", "vine_offset", "vine_exit"):
                instructions.append({"case": name, "site": row["site"],
                                     "cpu_a": row["cpu_a"], "cpu_x": row["cpu_x"],
                                     "cpu_y": row["cpu_y"],
                                     **{k: row[k] for k in field_names}})
        at = {int(row["frame"]): row for row in rows}
        assert (at[7499]["x_page"], at[7499]["x"]) == ("28", "255")
        assert (at[7500]["x_page"], at[7500]["x"]) == ("3", "183")
        if name == "camera-step":
            assert (at[7580]["x_page"], at[7580]["x"]) == ("11", "138")
            assert (at[7581]["x_page"], at[7581]["x"], at[7581]["camera_x"]) == ("3", "185", "185")
            entry = next(r for r in hooks if r["frame"] == "7581" and r["site"] == "scroll_entry")
            clamp = next(r for r in hooks if r["frame"] == "7581" and r["site"] == "screen_clamp")
            assert (entry["pos_for_scroll"], entry["scroll"], entry["camera_x"]) == ("211", "2", "183")
            assert (clamp["camera_x"], clamp["scroll_amount"], clamp["cpu_y"]) == ("185", "2", "0")
        elif name == "repeated-far":
            assert (at[7553]["x_page"], at[7553]["x"]) == ("28", "255")
            assert (at[7554]["x_page"], at[7554]["x"], at[7554]["camera_x"]) == ("3", "183", "183")
        cases[name] = {"manifest": manifest, "native_trial": trial,
                       "common_fields": compared, "matching_frames": overlap,
                       "flag_or_axe_hook_count": 0}
    summary = {
        "cases": cases, "matching_frames_total": 1536,
        "failed_launch": json.loads((LOCAL / "fceux-camera-step-001/validation.json").read_text()),
        "scope": "Three original-start section replays, not complete-run timing. Initial large placement, repeated placement and two-pixel camera correction verified; no ending contact in logged windows.",
    }
    return {"summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
            "checkpoints.csv": csv_bytes(points), "hooks.csv": csv_bytes(instructions)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    files = collect()
    destination = HERE / "evidence"
    if args.write:
        destination.mkdir(exist_ok=False)
        for name, data in files.items():
            (destination / name).write_bytes(data)
    else:
        for name, data in files.items():
            assert (destination / name).read_bytes() == data, name
    print("Verified three FCEUX replays and 1536 matching native frames.")


if __name__ == "__main__":
    main()
