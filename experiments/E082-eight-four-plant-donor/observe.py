#!/usr/bin/env python3
"""Observe two unchanged original-start movies in pinned FCEUX."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIRST, LAST = 15000, 17200
DONOR = ROOT / "local/reference/asumeh-zero-coins-49264598218034495.fm2"
DONOR_SHA256 = "c48ed443117a484fb065fa450a5a2a8b247c28f6558560d51a20dc72b8e9abb3"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("r000", "asumeh"))
    parser.add_argument("--run", type=int, default=1)
    args = parser.parse_args()
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    fceux, baseline = toolchain["fceux"], toolchain["baseline"]
    emulator = Path(fceux["binary_path"])
    rom = ROOT / baseline["local_rom_path"]
    movie = ROOT / baseline["movie_path"] if args.case == "r000" else DONOR
    expected_movie = baseline["movie_sha256"] if args.case == "r000" else DONOR_SHA256
    observer = HERE / "observe.lua"
    files = dict(movie=movie, rom=rom, emulator=emulator, observer=observer, driver=Path(__file__))
    hashes = {name: sha256(path) for name, path in files.items()}
    assert hashes["movie"] == expected_movie
    assert hashes["rom"] == baseline["rom_file_sha256"]
    assert hashes["emulator"] == fceux["binary_sha256"]
    out = ROOT / "local/experiments/E082" / f"{args.case}-{args.run:03}"
    config, qt = out / "config", out / "qt-config/TasEmulators.org"
    config.mkdir(parents=True, exist_ok=False)
    qt.mkdir(parents=True)
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    command = [str(emulator), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(observer), str(rom)]
    env = dict(os.environ, SMB1_E082_OUT=str(out), SMB1_E082_FIRST=str(FIRST),
               SMB1_E082_LAST=str(LAST), FCEUX_CONFIG_DIR=str(config),
               XDG_CONFIG_HOME=str(qt.parent))
    with (out / "run.log").open("w") as log:
        subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, check=True,
                       timeout=180)
    assert (out / "complete.txt").read_text() == "ok\n"
    with (out / "trace.csv").open() as stream:
        assert [int(row["frame"]) for row in csv.DictReader(stream)] == list(range(FIRST, LAST + 1))
    validation = dict(case=args.case, emulator_version=fceux["version"], command=command,
                      original_start=True, first=FIRST, last=LAST, input_interventions=0,
                      file_sha256=hashes, output_sha256={
                          name: sha256(out / name) for name in ("trace.csv", "events.csv")})
    (out / "validation.json").write_text(json.dumps(validation, indent=2) + "\n")
    print(out.relative_to(ROOT))


if __name__ == "__main__":
    main()
