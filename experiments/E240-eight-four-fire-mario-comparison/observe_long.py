#!/usr/bin/env python3
"""Repeat the unchanged 3728M movie with a RAM-only FCEUX observer."""

import json
import os
from pathlib import Path
import subprocess

from observe import HERE, OUT, ROOT, checked, digest, load, rows, window


WORKER = HERE / "read_window.lua"


def run(movie, folder, first, last):
    runtime = load(ROOT / "toolchain.json")
    binary = Path(runtime["fceux"]["binary_path"])
    rom = ROOT / runtime["baseline"]["local_rom_path"]
    assert digest(binary) == runtime["fceux"]["binary_sha256"]
    assert digest(rom) == runtime["baseline"]["rom_file_sha256"]
    folder.mkdir(parents=True, exist_ok=False)
    config, qt = folder / "config", folder / "qt-config/TasEmulators.org"
    config.mkdir()
    qt.mkdir(parents=True)
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    job = folder / "job.lua"
    job.write_text(f"return {{first={first},last={last},out={json.dumps(str(folder))}}}\n")
    command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(WORKER), str(rom)]
    env = dict(os.environ, E240_REPLAY_JOB=str(job), FCEUX_CONFIG_DIR=str(config), XDG_CONFIG_HOME=str(qt.parent))
    paths = dict(rom=rom, emulator=binary, movie=movie, worker=WORKER, driver=Path(__file__))
    receipt = dict(status="running", start_frame=first, end_frame=last, command=command,
                   hashes={name: digest(path) for name, path in paths.items()})
    try:
        with (folder / "run.log").open("w") as stream:
            subprocess.run(command, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT,
                           check=True, timeout=145)
        path = folder / "trace.csv"
        assert (folder / "complete.txt").read_text() == "ok\n"
        samples = [(int(row["frame"]), len(row["ram_hex"])) for row in rows(path)]
        assert samples == [(f, 4096) for f in range(first, last + 1)]
        receipt.update(status="complete", trace_sha256=digest(path))
        print(f"FCEUX replay completed through {last}.")
    except Exception as error:
        receipt.update(status="failed", error=str(error))
        raise
    finally:
        (folder / "validation.json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    data, _ = checked("3728M")
    original = OUT / "source/3728M.fm2"
    assert original.read_bytes() == data
    failed = OUT / "3728M-001"
    assert load(failed / "validation.json")["status"] == "failed"
    assert (failed / "trace.csv").stat().st_size == 0
    run(original, OUT / "3728M-002", *window("3728M"))
