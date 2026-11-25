#!/usr/bin/env python3
"""Measure SMB event counters in pinned FCEUX; see docs/TIMING.md."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

from try_inputs import ROOT, ROM_SHA256, read_movie, git_provenance


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def measure(movie, out, limit=19000):
    movie, out = movie.resolve(), out.resolve()
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / toolchain["baseline"]["local_rom_path"]
    binary = Path(toolchain["fceux"]["binary_path"])
    worker = Path(__file__).with_suffix(".lua")
    if sha(rom) != ROM_SHA256 or sha(binary) != toolchain["fceux"]["binary_sha256"]:
        raise ValueError("ROM or FCEUX binary does not match the pinned toolchain")
    raw, lines, indices, inputs = read_movie(movie)
    out.mkdir(parents=True, exist_ok=False)
    config = out / "config"
    config.mkdir()
    # Use a known software renderer and isolate configuration from other runs.
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    qt = out / "qt-config" / "TasEmulators.org"
    qt.mkdir(parents=True)
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    cmd = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
           "--playmov", str(movie), "--loadlua", str(worker), str(rom)]
    env = dict(os.environ, SMB1_TIMING_OUT=str(out), SMB1_TIMING_LIMIT=str(limit),
               FCEUX_CONFIG_DIR=str(config), XDG_CONFIG_HOME=str(out / "qt-config"))
    result = {"status": "running", "movie": str(movie), "input_rows": len(inputs),
              "last_active_row": max((i for i,r in enumerate(inputs, 1) if r[1] or r[2]), default=0),
              "hashes": {"movie": sha(movie), "rom": sha(rom), "emulator": sha(binary),
                         "worker": sha(worker), "driver": sha(Path(__file__))},
              "source": git_provenance(), "settings": {"PAL": 0, "NewPPU": 0}, "command": cmd}
    started = time.monotonic()
    try:
        with (out / "run.log").open("w") as log:
            subprocess.run(cmd, env=env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=55)
        marker = out / "complete.txt"
        if not marker.is_file():
            raise ValueError("FCEUX exited without completing the measurement")
        with (out / "events.csv").open() as stream:
            events = {row["event"]: int(row["frame"]) for row in csv.DictReader(stream)}
        with (out / "trace.csv").open() as stream:
            trace = list(csv.DictReader(stream))
        ready = [r for r in trace if all(r[key] == str(value) for key,value in
                 {"world":7,"level":3,"mode":1,"task":3,"engine":8,
                  "area_type":0,"area_pointer":2,"entrance_page":0}.items())]
        axe = events.get("axe_handler")
        victory = events.get("victory_transition")
        result.update(status="complete", events=events, full_completion="late_ending" in events,
                      underwater_ready_frame=int(ready[0]["frame"]) if ready else None,
                      published_convention_frame=axe + 1 if axe is not None and axe == victory else None,
                      note="Published convention is the first display frame after the axe trigger. Check captured images; raw counters and input length are separate.",
                      trace_sha256=sha(out / "trace.csv"))
        return result
    except Exception as exc:
        result.update(status="failed", error=str(exc))
        raise
    finally:
        result["wall_seconds"] = round(time.monotonic() - started, 3)
        (out / "measurement.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--movie", type=Path, default=ROOT / "movies/reference/happylee-smb-warps-1715M.fm2")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=19000)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    try:
        result = measure(args.movie, args.out, args.limit)
        print(json.dumps({k: result[k] for k in ("status", "events", "underwater_ready_frame", "published_convention_frame", "full_completion")}, indent=2))
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Timing measurement failed: {exc}\n")
