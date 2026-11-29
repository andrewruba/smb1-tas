#!/usr/bin/env python3
"""Replay and compare input-poll and interval cadence on three warps movies."""

import argparse
import csv
from hashlib import file_digest
import json
import os
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E299"
WORKER = HERE / "observe.lua"
FIRST, END = 196, 17868
FIELDS = ("world", "level", "mode", "task", "engine", "interval")
COLUMNS = {*FIELDS, "frame", "lag", "nmi", "polls", "ticks", "area_init", "screen_reset",
           "pointer", "warp", "screen", "screen_timer", "timer_control", "paused"}
CASES = {
    "r000": ("movies/reference/happylee-smb-warps-1715M.fm2",
             "E025/fresh-r000-001", "validation.json"),
    "e122": ("experiments/E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2",
             "E122/timing-retimed-roof-001", "measurement.json"),
    "e289": ("experiments/E289-four-two-wide-source-brake/candidates/wide-camera-entry.fm2",
             "E289/finish-wide-0", "measurement.json"),
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        return [{key: int(value) for key, value in row.items() if key in COLUMNS}
                for row in csv.DictReader(stream)]


def check(case):
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    binary = Path(toolchain["fceux"]["binary_path"])
    rom = ROOT / toolchain["baseline"]["local_rom_path"]
    movie_path, archive, receipt_file = CASES[case]
    movie = ROOT / movie_path
    trace = LOCAL / archive / "trace.csv"
    receipt = json.loads((LOCAL / archive / receipt_file).read_text())
    hashes = {name: digest(path) for name, path in dict(emulator=binary, rom=rom, movie=movie).items()}
    assert receipt["status"] == "complete"
    assert all(receipt["hashes"][name] == value for name, value in hashes.items())
    assert hashes["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert hashes["emulator"] == toolchain["fceux"]["binary_sha256"]
    trace_hash = digest(trace)
    if case == "r000":
        assert receipt["output_sha256"]["trace.csv"] == trace_hash
    else:
        assert receipt["trace_sha256"] == trace_hash
    return movie, binary, rom, trace, dict(**hashes, archive=trace_hash, worker=digest(WORKER))


def run(case):
    movie, binary, rom, _, _ = check(case)
    directory = OUT / case
    config = directory / "config"
    config.mkdir(parents=True, exist_ok=False)
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    qt = directory / "qt-config/TasEmulators.org"
    qt.mkdir(parents=True)
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(WORKER), str(rom)]
    env = dict(os.environ, SMB1_CADENCE_OUT=str(directory), FCEUX_CONFIG_DIR=str(config),
               XDG_CONFIG_HOME=str(qt.parent), QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy")
    with (directory / "run.log").open("w") as log:
        subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                       check=True, timeout=60)
    print(json.dumps(report(case), indent=2))


def report(case):
    _, _, _, archived, hashes = check(case)
    directory = OUT / case
    assert (directory / "complete.txt").read_text() == "ok\n"
    trace = directory / "trace.csv"
    observed = rows(trace)
    assert [row["frame"] for row in observed] == list(range(1, END + 1))
    expected = {row["frame"]: row for row in rows(archived)}
    play = observed[FIRST - 1:]
    assert all(all(row[key] == expected[row["frame"]][key] for key in FIELDS) for row in play)
    lag = [row["frame"] for row in play if row["lag"]]
    no_poll = [row["frame"] for row in play if not row["polls"]]
    init = [row["frame"] for row in play if row["area_init"]]
    holds = [current["frame"] for previous, current in zip(observed, observed[1:])
             if current["frame"] >= FIRST and current["interval"] != (previous["interval"] - 1) % 21]
    no_nmi = [row["frame"] for row in play if not row["nmi"]]
    no_tick = [row["frame"] for row in play if not row["ticks"]]
    lag_set = set(lag)
    checks = {"polls": no_poll, "nmi": no_nmi, "ticks": no_tick, "interval_hold": holds,
              "after_area_init": [frame + 1 for frame in init]}
    disagreement = {name: sorted(lag_set.symmetric_difference(frames)) for name, frames in checks.items()}
    latch = next(row["frame"] for row in play if row["world"] == 7 and row["level"] == 0 and
                 row["mode"] == 1 and row["task"] == 3 and row["engine"] == 3 and row["warp"] == 6)
    write = next(row for row in observed[latch:] if row["screen"] == 7 and row["screen_reset"])
    decrement = next(row["frame"] for row in observed[write["frame"]:] if row["screen_timer"] == 6)
    ready = next(row["frame"] for row in observed[decrement:] if row["world"] == 7 and row["level"] == 0 and
                 row["mode"] == 1 and row["task"] == 3 and row["engine"] == 8 and row["pointer"] == 48)
    return dict(hashes=hashes, trace_sha256=digest(trace), matched_frames=len(play), lag=lag,
                frames_differing_from_lag_flag=disagreement,
                suppressed=[row["frame"] for row in play if row["timer_control"] or row["paused"] & 1],
                world_eight=dict(latch=latch, timer_write=write["frame"],
                                 timer=write["screen_timer"], interval=write["interval"],
                                 elapsed=write["frame"] - latch, first_decrement=decrement, ready=ready))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "report"))
    parser.add_argument("case", choices=(*CASES, "all"))
    args = parser.parse_args()
    if args.case == "all":
        if args.stage == "run":
            parser.error("run takes one case at a time")
        print(json.dumps({case: report(case) for case in CASES}, indent=2))
    elif args.stage == "run":
        run(args.case)
    else:
        print(json.dumps(report(args.case), indent=2))


if __name__ == "__main__":
    main()
