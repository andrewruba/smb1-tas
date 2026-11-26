#!/usr/bin/env python3
"""Read-only original-start FCEUX frame/instruction trace for E023.

Adapted from E020's verified trace driver. No savestate is loaded and no game
memory is written. Every output directory must be new.
"""
import argparse
import csv
import hashlib
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ROM_SHA256 = "f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--movie", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, default=17868)
    parser.add_argument("--capture-all", action="store_true")
    args = parser.parse_args()
    if not 0 < args.start < args.end:
        parser.error("require 0 < start < end")
    if args.capture_all and args.end - args.start > 300:
        parser.error("capture-all is limited to a 300-frame span")

    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    binary = Path(toolchain["fceux"]["binary_path"])
    rom = ROOT / toolchain["baseline"]["local_rom_path"]
    worker = Path(__file__).with_suffix(".lua")
    movie = args.movie.resolve()
    assert sha(binary) == toolchain["fceux"]["binary_sha256"]
    assert sha(rom) == ROM_SHA256
    movie_lines = movie.read_text().splitlines()
    assert not any(line.startswith("savestate ") for line in movie_lines), "savestate movie rejected"
    first_input = next(line for line in movie_lines if line.startswith("|"))
    assert int(first_input.split("|")[1]) & 3, "movie must begin with reset/power"

    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    config = out / "config"
    config.mkdir()
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    qt = out / "qt-config/TasEmulators.org"
    qt.mkdir(parents=True)
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0",
               "--no-config", "1", "--playmov", str(movie), "--loadlua", str(worker), str(rom)]
    manifest = dict(
        status="running", movie=str(movie), start_frame=args.start, end_frame=args.end,
        hashes={name: sha(path) for name, path in dict(
            movie=movie, rom=rom, emulator=binary, worker=worker, driver=Path(__file__)).items()},
        command=command, settings={"PAL": 0, "NewPPU": 0}, capture_all=args.capture_all,
        playback="original reset/power; no savestate; movie inputs unchanged",
        added_hooks={"scroll_entry": "0xAF93", "bg_collision": "0xDC64",
                     "platform_test": "0xDB5F", "platform_collision": "0xDBBC",
                     "platform_top_check": "0xDBCF", "platform_land": "0xDBEB",
                     "platform_position": "0xDC21", "jump_check": "0xB479",
                     "proc_jump": "0xB48B", "jump_start": "0xB4A0",
                     "foot_check": "0xDCF6", "foot_tiles": "0xDD1D", "ground_land": "0xDD44"},
    )
    try:
        with (out / "run.log").open("w") as log:
            subprocess.run(
                command,
                env=dict(os.environ, SMB1_E023_OUT=str(out), SMB1_E023_START=str(args.start),
                         SMB1_E023_END=str(args.end),
                         SMB1_E023_CAPTURE_ALL="1" if args.capture_all else "0",
                         FCEUX_CONFIG_DIR=str(config), XDG_CONFIG_HOME=str(out / "qt-config")),
                stdout=log, stderr=subprocess.STDOUT, check=True, timeout=55,
            )
        assert (out / "complete.txt").read_text() == "ok\n"
        with (out / "trace.csv").open() as stream:
            rows = [{key: int(value) for key, value in row.items()} for row in csv.DictReader(stream)]
        assert [row["frame"] for row in rows] == list(range(args.start, args.end + 1))
        victory = next((row["frame"] for row in rows
                        if row["world"] == 7 and row["level"] == 3 and row["mode"] == 2), None)
        manifest.update(status="complete", trace_sha256=sha(out / "trace.csv"),
                        internal_victory=victory, hooks_sha256=sha(out / "hooks.csv"),
                        screenshots_sha256={path.name: sha(path) for path in out.glob("*.png")})
    except Exception as error:
        manifest.update(status="failed", error=str(error))
        raise
    finally:
        (out / "validation.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({key: manifest[key]
                      for key in ["status", "internal_victory", "trace_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
