#!/usr/bin/env python3
"""Observe one official original-start replay through 8-1 in pinned FCEUX."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIRST, LAST, TIMEOUT = 14942, 21440, 180
DONOR = "local/reference/happylee-minimum-a-7094S.fm2"
REPLAYS = {
    "local/experiments/E064/donor-001/trace.csv": (14942, 15000),
    "local/experiments/E065/official-001/trace.csv": (21252, 21440),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check():
    definition = json.loads((HERE / "definition.json").read_text())
    assert (definition["first_retained_frame"], definition["last_completed_frame"],
            definition["wall_seconds"]) == (FIRST, LAST, TIMEOUT)
    assert definition["changed_histories"] == 0 and definition["unchanged_replays"] == 1
    for path, digest in definition["sha256"].items():
        assert sha(ROOT / path) == digest, path
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    binary = Path(toolchain["fceux"]["binary_path"])
    rom = ROOT / toolchain["baseline"]["local_rom_path"]
    assert sha(binary) == toolchain["fceux"]["binary_sha256"]
    assert sha(rom) == toolchain["baseline"]["rom_file_sha256"]
    return binary, rom


def snapshots(path):
    with path.open() as source:
        for row in csv.DictReader(source):
            yield int(row["frame"]), bytes.fromhex(row["ram_hex"])


def verify(out):
    trace = dict(snapshots(out / "trace.csv"))
    assert list(trace) == list(range(FIRST, LAST + 1))
    assert all(len(ram) == 2048 for ram in trace.values())
    comparisons = {}
    for path, (first, last) in REPLAYS.items():
        previous = {frame: ram for frame, ram in snapshots(ROOT / path) if first <= frame <= last}
        assert list(previous) == list(range(first, last + 1))
        assert all(trace[frame] == ram for frame, ram in previous.items()), path
        comparisons[path] = len(previous)
    previous_frame = FIRST
    hook_count = 0
    with (out / "contacts.csv").open() as source:
        for row in csv.DictReader(source):
            frame, counter = int(row["frame"]), int(row["counter"])
            assert previous_frame <= frame <= LAST and counter in (frame, frame - 1)
            assert row["kind"] in ("stomp", "land", "impede", "flag")
            assert len(bytes.fromhex(row["ram_hex"])) == 2048
            previous_frame = frame
            hook_count += 1
    assert (out / "complete.txt").read_text().strip() == f"{LAST},{len(trace)},{hook_count}"
    return dict(completed_frames=LAST, trace_rows=len(trace), hook_rows=hook_count,
                full_ram_overlaps=comparisons)


def observe(out, binary, rom):
    subprocess.run(["git", "diff", "--quiet", "HEAD", "--", str(HERE)], cwd=ROOT, check=True)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    definition = (HERE / "definition.json").relative_to(ROOT)
    subprocess.run(["git", "cat-file", "-e", f"{commit}:{definition}"], cwd=ROOT, check=True)
    out = out.resolve()
    assert out.parent == ROOT / "local/experiments/E068"
    out.mkdir(parents=True, exist_ok=False)
    movie = out / "movie.fm2"
    movie.write_bytes((ROOT / DONOR).read_bytes())
    config = out / "config"
    config.mkdir()
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    qt = out / "qt-config/TasEmulators.org"
    qt.mkdir(parents=True)
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    env = dict(os.environ, SMB1_E068_OUT=str(out), FCEUX_CONFIG_DIR=str(config),
               XDG_CONFIG_HOME=str(qt.parent))
    command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(HERE / "observe.lua"), str(rom)]
    report = dict(status="running", commit=commit, command=command, movie_sha256=sha(movie))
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
        report["output_sha256"] = {
            path.name: sha(path) for path in out.iterdir() if path.is_file()
        }
        (out / "run.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--out", type=Path)
    action.add_argument("--check", action="store_true")
    args = parser.parse_args()
    binary, rom = check()
    if args.check:
        print("E068 replay bounds, movie, evidence and toolchain pins checked.")
    else:
        observe(args.out, binary, rom)
