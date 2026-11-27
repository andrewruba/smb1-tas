#!/usr/bin/env python3
"""Observe the power-on replay of a selected 1-2 warp-room turn."""

import argparse
from csv import DictReader
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess

from release import ROOT


HERE = Path(__file__).resolve().parent
ROMSHA = "f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de"
MOVIES = {
    "early-warp-control": "45cbeacc3cb95b14476ecf71f1c07181233ca66a96e353dab5d8e8533c18c788",
    "closest-return": "f52a918d56066acce0cf44a356b7f6ec89f27cd98eb72b201fb72892f1ce409f",
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def replay(movie, expected_digest, out, first, last):
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    binary = Path(toolchain["fceux"]["binary_path"])
    rom = ROOT / toolchain["baseline"]["local_rom_path"]
    observer = ROOT / "experiments/E025-next-route-tests/roof/map.lua"
    assert digest(movie) == expected_digest
    assert digest(rom) == ROMSHA and digest(binary) == toolchain["fceux"]["binary_sha256"]

    out.mkdir(parents=True)
    config = out / "config"
    config.mkdir()
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    qt = out / "qt-config/TasEmulators.org"
    qt.mkdir(parents=True)
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    job = out / "job.lua"
    job.write_text(f"return {{first={first}, last={last}, out={json.dumps(str(out))}}}\n")
    command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(observer), str(rom)]
    env = dict(os.environ, E025_ROOF_JOB=str(job), FCEUX_CONFIG_DIR=str(config),
               XDG_CONFIG_HOME=str(out / "qt-config"))
    with (out / "run.log").open("w") as log:
        subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                       timeout=55, check=True)

    assert (out / "complete.txt").read_text() == "ok\n"
    trace = out / "trace.csv"
    with trace.open() as stream:
        rows = list(DictReader(stream))
    assert [int(row["frame"]) for row in rows] == list(range(first, last + 1))
    evidence = dict(status="complete", start_frame=first, end_frame=last,
                    hashes={label: digest(path) for label, path in
                            dict(movie=movie, rom=rom, emulator=binary, observer=observer, trace=trace).items()})
    (out / "validation.json").write_text(json.dumps(evidence, indent=2) + "\n")
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", choices=MOVIES)
    parser.add_argument("--attempt", type=int, default=1)
    args = parser.parse_args()
    movie = HERE / f"candidates/{args.movie}.fm2"
    out = ROOT / f"local/experiments/E097/fceux-{args.movie}-{args.attempt:03d}"
    print(json.dumps(replay(movie, MOVIES[args.movie], out, 3694, 3758), indent=2))


if __name__ == "__main__":
    main()
