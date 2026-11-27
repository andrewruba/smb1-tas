#!/usr/bin/env python3
"""Replay a selected E105 FM2 from power-on with the pinned read-only FCEUX observer."""
import argparse
import csv
from hashlib import file_digest
import json
import os
from pathlib import Path
import subprocess

from fish import ROOT


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--movie", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--end", type=int, required=True)
    args = parser.parse_args()
    movie, out = args.movie.resolve(), args.out.resolve()
    assert 0 < args.start <= args.end
    assert movie.read_bytes().splitlines()[0] == b"version 3"
    assert not any(row.startswith(b"savestate ") for row in movie.read_bytes().splitlines())
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / runtime["baseline"]["local_rom_path"]
    binary = Path(runtime["fceux"]["binary_path"])
    worker = ROOT / "experiments/E028-transition-discovery/replay.lua"
    assert digest(rom) == runtime["baseline"]["rom_file_sha256"]
    assert digest(binary) == runtime["fceux"]["binary_sha256"]
    out.mkdir(parents=True, exist_ok=False)
    config = out / "config"
    config.mkdir()
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    qt = out / "qt-config/TasEmulators.org"
    qt.mkdir(parents=True)
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    job = out / "job.lua"
    job.write_text(f"return {{first={args.start},last={args.end},out={json.dumps(str(out))}}}\n")
    command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0",
               "--no-config", "1", "--playmov", str(movie), "--loadlua", str(worker), str(rom)]
    env = dict(os.environ, E028_REPLAY_JOB=str(job), FCEUX_CONFIG_DIR=str(config),
               XDG_CONFIG_HOME=str(qt.parent))
    record = dict(status="running", start_frame=args.start, end_frame=args.end,
                  command=command, hashes={k: digest(v) for k, v in dict(
                      movie=movie, rom=rom, emulator=binary, worker=worker, driver=Path(__file__)).items()})
    try:
        with (out / "run.log").open("w") as log:
            subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                           check=True, timeout=60)
        assert (out / "complete.txt").read_text() == "ok\n"
        with (out / "trace.csv").open(newline="") as stream:
            observed = list(csv.DictReader(stream))
        assert [int(r["frame"]) for r in observed] == list(range(args.start, args.end + 1))
        assert all(len(bytes.fromhex(row["ram_hex"])) == 2048 for row in observed)
        record.update(status="complete", trace_sha256=digest(out / "trace.csv"))
        print(f"FCEUX replay completed through {args.end}.")
    except Exception as error:
        record.update(status="failed", error=str(error))
        raise
    finally:
        (out / "validation.json").write_text(json.dumps(record, indent=2) + "\n")


if __name__ == "__main__":
    main()
