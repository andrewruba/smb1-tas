#!/usr/bin/env python3
"""Replay two frozen movies from power-on with the established E028 observer."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIRST, LAST, TIMEOUT = 540, 2650, 180
WORKER = ROOT / "experiments/E028-transition-discovery/replay.lua"
DONOR = ROOT / "local/reference/asumeh-minimal-9437S.fm2"
ARCHIVE = ROOT / "local/reference/asumeh-minimal-9437S.zip"
BASELINE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MODES = {"donor": DONOR, "baseline": BASELINE}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check():
    definition = json.loads((HERE / "definition.json").read_text())
    assert definition["bounds"] == {
        "first_trace": FIRST, "last_completed": LAST, "wall_seconds": TIMEOUT,
        "unchanged_replays": len(MODES), "changed_histories": 0,
    }
    for path, digest in definition["sha256"].items():
        assert sha(ROOT / path) == digest, path
    with zipfile.ZipFile(ARCHIVE) as archive:
        assert archive.namelist() == ["LowPercent_TAS.fm2"]
        assert archive.read("LowPercent_TAS.fm2") == DONOR.read_bytes()
    movie = DONOR.read_text().splitlines()
    assert len([row for row in movie if row.startswith("|0|")]) == 68780
    assert "port1 0" in movie and "palFlag 0" in movie and "NewPPU 0" in movie
    assert not any(row.lower().startswith("savestate") for row in movie)
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / runtime["baseline"]["local_rom_path"]
    binary = Path(runtime["fceux"]["binary_path"])
    assert sha(binary) == runtime["fceux"]["binary_sha256"]
    assert sha(rom) == runtime["baseline"]["rom_file_sha256"]
    return rom, binary


def verify(out):
    assert (out / "complete.txt").read_text() == "ok\n"
    with (out / "trace.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert [int(row["frame"]) for row in rows] == list(range(FIRST, LAST + 1))
    assert all(len(bytes.fromhex(row["ram_hex"])) == 2048 for row in rows)
    with (out / "hooks.csv").open() as stream:
        hooks = list(csv.DictReader(stream))
    frames = [int(row["frame"]) for row in hooks]
    assert frames == sorted(frames) and FIRST <= frames[0] <= frames[-1] <= LAST
    return dict(completed_frames=LAST, trace_rows=len(rows), hook_rows=len(hooks))


def observe(kind, rom, binary):
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    definition = (HERE / "definition.json").relative_to(ROOT)
    subprocess.run(["git", "cat-file", "-e", f"{commit}:{definition}"], cwd=ROOT, check=True)
    subprocess.run(["git", "diff", "--quiet", "HEAD", "--", str(HERE)], cwd=ROOT, check=True)
    out = ROOT / "local" / "experiments" / "E069" / f"{kind}-001"
    out.mkdir(parents=True, exist_ok=False)
    config = out / "config"
    config.mkdir()
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    qt = out / "qt-config" / "TasEmulators.org"
    qt.mkdir(parents=True)
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    job = out / "job.lua"
    job.write_text(f"return {{first={FIRST},last={LAST},out={json.dumps(str(out))}}}\n")
    movie = MODES[kind]
    env = dict(os.environ, E028_REPLAY_JOB=str(job), FCEUX_CONFIG_DIR=str(config),
               XDG_CONFIG_HOME=str(qt.parent))
    command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(WORKER), str(rom)]
    report = dict(status="running", parent=kind, original_start=True, changed_histories=0,
                  definition_commit=commit, movie_sha256=sha(movie), command=command)
    try:
        with (out / "run.log").open("w") as log:
            subprocess.run(command, env=env, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                           check=True, timeout=TIMEOUT)
        report.update(verify(out))
        check()
        report["status"] = "complete"
    except Exception as error:
        report.update(status="failed", error=str(error))
        raise
    finally:
        report["output_sha256"] = {path.name: sha(path) for path in out.iterdir() if path.is_file()}
        (out / "run.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", nargs="?", choices=MODES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check == (args.movie is not None):
        parser.error("Choose one movie or --check")
    toolchain = check()
    if args.check:
        print("E069 original archive, two movie pins and observation bounds checked.")
    else:
        observe(args.movie, *toolchain)
