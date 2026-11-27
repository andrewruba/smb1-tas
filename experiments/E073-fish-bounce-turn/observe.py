#!/usr/bin/env python3
"""Replay the selected 8-4 bounce from power-on using the existing E028 observer."""
import csv
import json
import os
from pathlib import Path
import subprocess

from catalog import HERE, LOCAL, ROOT, check_pins, digest


def main():
    plan = check_pins("definition-return.json")["fceux"]
    movie = HERE / plan["movie"]
    first = plan["comparison_windows"][0][0]
    last = plan["through"]
    worker = ROOT / "experiments/E028-transition-discovery/replay.lua"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / runtime["baseline"]["local_rom_path"]
    binary = Path(runtime["fceux"]["binary_path"])
    assert digest(rom) == runtime["baseline"]["rom_file_sha256"]
    assert digest(binary) == runtime["fceux"]["binary_sha256"]
    out = LOCAL / plan["directory"]
    out.mkdir(parents=True, exist_ok=False)
    config = out / "config"
    config.mkdir()
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    qt = out / "qt-config/TasEmulators.org"
    qt.mkdir(parents=True)
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    job = out / "job.lua"
    job.write_text(f"return {{first={first},last={last},out={json.dumps(str(out))}}}\n")
    command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(worker), str(rom)]
    env = dict(os.environ, E028_REPLAY_JOB=str(job), FCEUX_CONFIG_DIR=str(config),
               XDG_CONFIG_HOME=str(qt.parent))
    report = dict(status="running", movie_sha256=digest(movie), first=first, last=last,
                  original_start=True, settings=dict(PAL=0, NewPPU=0), command=command)
    try:
        with (out / "run.log").open("w") as log:
            subprocess.run(command, env=env, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                           check=True, timeout=plan["timeout_seconds"])
        assert (out / "complete.txt").read_text() == "ok\n"
        with (out / "trace.csv").open() as source:
            observations = list(csv.DictReader(source))
        assert [int(row["frame"]) for row in observations] == list(range(first, last + 1))
        assert all(len(bytes.fromhex(row["ram_hex"])) == 2048 for row in observations)
        report.update(status="complete", trace_sha256=digest(out / "trace.csv"))
    except Exception as error:
        report.update(status="failed", error=str(error))
        raise
    finally:
        (out / "run.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"Original-start FCEUX replay completed through {last}.")


if __name__ == "__main__":
    main()
