#!/usr/bin/env python3
"""Audit root's two original-start FCEUX wall replays; no emulator execution."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import catalog as c

HERE, ROOT = c.HERE, c.ROOT
LOCAL = ROOT / "local/experiments/E025"
OBSERVER = ROOT / "experiments/E023-vine-camera-recovery/verification"
CASES = [
    ("grounded", "f16075-j16133-h26-L", "grounded-approach-walljump-miss.fm2", 16128, 16175,
     [16131, 16132, 16133, 16134, 16162, 16163, 16164, 16165, 16168]),
    ("airborne", "f16074-j16132-h24-L", "airborne-facing-miss.fm2", 16126, 16175,
     [16130, 16131, 16132, 16133, 16149, 16150, 16162, 16163, 16168]),
]
FIELDS = ["frame", "world", "level", "mode", "task", "engine", "state", "x_page", "x", "x_sub",
          "x_speed", "x_force", "x_absolute", "facing", "moving", "y", "y_high", "y_speed",
          "y_fraction", "y_dummy", "collision", "side_timer", "camera_page", "camera_x",
          "saved_pad", "previous_ab", "ab", "lr", "ud", "scratch0", "scratch1", "scratch2",
          "scratch4", "scratch6", "scratch7"]


def addresses(source):
    return {name: int(address, 0) for name, address in re.findall(r"\{'(\w+)',(0x[0-9a-fA-F]+|[0-9]+)\}", source)}


def collect():
    source = (OBSERVER / "trace.lua").read_text()
    fixed = addresses(source.split("for i=0,6 do", 1)[0])
    native_fields = addresses((ROOT / "experiments/E018-transition-gains/wall/observe.lua").read_text())
    fceux_by_address = {address: name for name, address in fixed.items()}
    common = [dict(native=name, fceux=fceux_by_address[address], address=f"0x{address:04x}")
              for name, address in native_fields.items() if address in fceux_by_address]
    assert len({a["native"] for a in common}) == len(common)
    hooks = addresses(source.split("local hooks = {", 1)[1].split("for _,hook", 1)[0])
    assert {k: hooks[k] for k in ("jump_check", "proc_jump", "jump_start", "bg_collision", "ground_land")} == {
        "jump_check": 0xB479, "proc_jump": 0xB48B, "jump_start": 0xB4A0, "bg_collision": 0xDC64, "ground_land": 0xDD44}
    toolchain = c.read_json(ROOT / "toolchain.json")
    native_observation = c.read_json(c.OBS / "observation.json")
    assert c.g.sha(c.OBS / "checkpoints.csv") == native_observation["outputs_sha256"]["checkpoints.csv"]
    native = {}
    for row in c.read_csv(c.OBS / "checkpoints.csv"):
        native.setdefault(row["trial_id"], {})[int(row["frame"])] = row
    cases, selected_hooks, checkpoints = {}, [], []
    for name, trial, movie, first, last, keep in CASES:
        out = LOCAL / ("fceux-wall-" + name + "-001")
        m = c.read_json(out / "validation.json")
        assert m["status"] == "complete" and (m["start_frame"], m["end_frame"]) == (first, last)
        assert m["settings"] == {"PAL": 0, "NewPPU": 0}
        assert m["playback"] == "original reset/power; no savestate; movie inputs unchanged"
        assert Path(m["movie"]) == HERE / "candidates" / movie
        paths = dict(movie=Path(m["movie"]), rom=ROOT / toolchain["baseline"]["local_rom_path"],
                     emulator=Path(toolchain["fceux"]["binary_path"]), worker=OBSERVER / "trace.lua", driver=OBSERVER / "trace.py")
        for key, path in paths.items():
            assert c.g.sha(path) == m["hashes"][key], (name, key)
        assert m["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
        assert m["hashes"]["rom"] == c.g.harness().ROM_SHA256
        assert (out / "complete.txt").read_text() == "ok\n"
        for filename, key in (("trace.csv", "trace_sha256"), ("hooks.csv", "hooks_sha256")):
            assert c.g.sha(out / filename) == m[key]
        for filename, digest in m["screenshots_sha256"].items():
            assert c.g.sha(out / filename) == digest
        rows, events = c.read_csv(out / "trace.csv"), c.read_csv(out / "hooks.csv")
        assert [int(r["frame"]) for r in rows] == list(range(first, last + 1))
        at = {int(r["frame"]): r for r in rows}
        for frame, row in at.items():
            assert frame in native[trial]
            assert all(row[p["fceux"]] == native[trial][frame][p["native"]] for p in common), (name, frame)
        event_at = lambda frame, site: [r for r in events if int(r["frame"]) == frame and r["site"] == site]
        assert not any(r["site"] in ("flag_contact", "axe_contact") for r in events)
        assertions = {}
        if name == "grounded":
            assert at[16132]["state"] == "0" and at[16132]["facing"] == "2"
            launch = event_at(16133, "jump_start")
            assert len(launch) == 1 and launch[0]["state"] == "0"
            assert at[16133]["state"] == "1" and int(at[16133]["y_speed"]) >= 128
            attempt = event_at(16163, "proc_jump")
            assert len(attempt) == 1 and attempt[0]["state"] == "1"
            assert not event_at(16163, "jump_start")
            assert not any(event_at(f, "ground_land") for f in range(16140, 16163))
            bg = event_at(16163, "bg_collision")
            assert len(bg) == 1 and int(bg[0]["x_speed"]) == 38 and at[16163]["x_speed"] == "0"
            xpos = lambda r: 256 * int(r["x_page"]) + int(r["x"]) + int(r["x_sub"]) / 256
            assert xpos(bg[0]) - xpos(at[16163]) == 1
            assertions = dict(grounded_facing_preparation16132=True, accepted_approach_jump16133=True,
                              no_wall_grounding16140_through16162=True, airborne_jump_rejected16163=True,
                              background_collision16163_moves_left_one_pixel_and_zeros_speed=True)
        else:
            prep = event_at(16131, "jump_check")
            assert len(prep) == 1 and prep[0]["state"] == "1"
            assert at[16130]["facing"] == at[16131]["facing"] == "1"
            attempt = event_at(16132, "proc_jump")
            assert len(attempt) == 1 and attempt[0]["state"] == "1"
            assert not event_at(16132, "jump_start")
            assert at[16150]["y_high"] == "2"
            assertions = dict(airborne_facing_pulse16131_does_not_turn=True,
                              airborne_approach_jump_rejected16132=True, below_visible_vertical_page16150=True)
        for frame in keep:
            checkpoints.append(dict(case=name, **{k: at[frame][k] for k in FIELDS}))
        for row in events:
            if int(row["frame"]) in keep and row["site"] in (
                    "jump_check", "proc_jump", "jump_start", "bg_collision", "foot_check", "foot_tiles", "ground_land"):
                selected_hooks.append(dict(case=name, site=row["site"], cpu_a=row["cpu_a"], cpu_x=row["cpu_x"], cpu_y=row["cpu_y"],
                                           **{k: row[k] for k in FIELDS}))
        cases[name] = dict(manifest=m, manifest_sha256=c.g.sha(out / "validation.json"), native_trial=trial,
                           matching_frames=len(rows), matching_fields=len(common), assertions=assertions)
    summary = dict(experiment="E025", arm="wall", original_start_fceux_replays=2,
                   total_matching_frames=sum(case["matching_frames"] for case in cases.values()), common_fields=common,
                   excluded_native_fields=["trial_id", "input_mask", "before_state", "before_engine", "before_y", "before_yspeed"] +
                       [key for key, value in native_fields.items() if value not in fceux_by_address],
                   exclusion_reason="Before-frame observations and external input masks are not after-frame RAM fields; unmatched watches lack a FCEUX counterpart.",
                   instruction_sites={key: f"0x{hooks[key]:04x}" for key in ("jump_check", "proc_jump", "jump_start", "bg_collision", "ground_land")},
                   static_source_sha256=c.g.sha(ROOT / "external/smb1-disassembly/src/prg.asm"),
                   native_observation_manifest_sha256=c.g.sha(c.OBS / "observation.json"), cases=cases,
                   limit="Section-only original-start replays through16175; failed pilot gate, no earlier room/run claim, no validation of inherited later suffix.")
    return {"verification-summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
            "verification-checkpoints.csv": c.data_csv(checkpoints), "verification-hooks.csv": c.data_csv(selected_hooks)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    for name, data in collect().items():
        path = HERE / "evidence" / name
        if a.write:
            with path.open("xb") as f:
                f.write(data)
        else:
            assert path.read_bytes() == data
    print("Verified both original-start FCEUX cases, all common fields and decisive jump/collision hooks.")


if __name__ == "__main__":
    main()
