#!/usr/bin/env python3
"""Replay the exact remake clip with a bounded set of 4-2 jump inputs."""

import argparse
import os
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E237-four-two-remake-clip-phases"))
from remainder import (CHECKPOINT, DEEP, MOVIE, MOVIE_SHA, TARGET, camera, course,
                       digest, exit_job, h, movement, pinned, movie_and_archive,
                       position, relaxed_motion, rows, search)


OUT = ROOT / "local/experiments/E242"
VERIFY = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
WORKER = Path(__file__).with_name("replay.lua")
BATCH = OUT / "single-emulator-002"
ROOT_SHA = "158aa17176ed1a61c2bd1b8834a7de5055d28e5254f612233c32f2f1e6f4ebda"
MODEL_LIMIT = 2_000_000


def setup():
    _, known = movie_and_archive()
    archived = pinned(known)
    start = archived[DEEP]
    assert sha256(start).hexdigest() == ROOT_SHA
    assert tuple(start[i] for i in (0x1D, 0x57, 0x700, 0x705, 0x33, 0x45, 0x490, 0x785)) == (
        0, 0, 2, 96, 2, 2, 253, 16)
    _, lines, indexes, _ = h.read_movie(MOVIE)
    first, last = indexes[DEEP], indexes[6819] + 1
    jobs = {"baseline": MOVIE.read_bytes()}
    for trial in exit_job()["trials"]:
        data = h.edited_movie(lines, indexes, trial)
        edited = data.splitlines(keepends=True)
        assert edited[:first] == lines[:first] and edited[last:] == lines[last:]
        for old, new in zip(lines[first:last], edited[first:last], strict=True):
            original, updated = old.split(b"|"), new.split(b"|")
            assert original[:2] == updated[:2] and original[3:] == updated[3:]
        jobs[trial["id"]] = data
    assert len(jobs) == len({sha256(data).digest() for data in jobs.values()}) == 161
    return archived, jobs


def cold_snapshots(folder, data, runtime):
    result = json.loads((folder / "validation.json").read_text())
    trace = folder / "trace.csv"
    assert result["status"] == "complete" and result["trace_sha256"] == digest(trace)
    assert result["hashes"]["movie"] == sha256(data).hexdigest()
    assert result["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert result["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    ram = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    assert list(ram) == list(range(DEEP, CHECKPOINT + 1))
    return ram, result["trace_sha256"]


def batch_job(archived, jobs):
    _, _, indexes, _ = h.read_movie(MOVIE)
    parts = [f"return {{branch={DEEP},root={json.dumps(archived[DEEP].hex())},",
             f"out={json.dumps(str(BATCH))},trials={{"]
    for name in (*jobs, "repeat"):
        lines = jobs["baseline" if name == "repeat" else name].splitlines()
        parts.append(f"{{name={json.dumps(name)},pads={{")
        for row in indexes[DEEP:CHECKPOINT]:
            _, command, first, second, _, _ = lines[row].decode("ascii").split("|")
            assert command == "0"
            h.button_mask(first, True)
            h.button_mask(second, True)
            parts.append(f"{{{json.dumps(first)},{json.dumps(second)}}},")
        parts.append("}},")
    return "\n".join((*parts, "}}", ""))


def run_batch(archived, jobs):
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / runtime["baseline"]["local_rom_path"]
    emulator = Path(runtime["fceux"]["binary_path"])
    assert digest(rom) == runtime["baseline"]["rom_file_sha256"]
    assert digest(emulator) == runtime["fceux"]["binary_sha256"]
    BATCH.mkdir(parents=True)
    config = BATCH / "config"
    config.mkdir()
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    qt = BATCH / "qt-config/TasEmulators.org"
    qt.mkdir(parents=True)
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    job = BATCH / "job.lua"
    job.write_text(batch_job(archived, jobs))
    command = [str(emulator), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(MOVIE), "--loadlua", str(WORKER), str(rom)]
    env = dict(os.environ, E242_REPLAY_JOB=str(job), FCEUX_CONFIG_DIR=str(config),
               XDG_CONFIG_HOME=str(qt.parent))
    with (BATCH / "run.log").open("w") as log:
        subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                       check=True, timeout=100)
    assert (BATCH / "complete.txt").read_text() == "ok\n"
    hashes = {key: digest(path) for key, path in dict(
        job=job, emulator=emulator, rom=rom, worker=WORKER, movie=MOVIE).items()}
    (BATCH / "validation.json").write_text(json.dumps(
        dict(hashes=hashes, trace_sha256=digest(BATCH / "batch.csv")), indent=2) + "\n")


def read_batch(archived, jobs, runtime):
    validation = json.loads((BATCH / "validation.json").read_text())
    hashes = validation["hashes"]
    assert hashes["job"] == sha256(batch_job(archived, jobs).encode()).hexdigest()
    assert hashes["movie"] == MOVIE_SHA and hashes["worker"] == digest(WORKER)
    assert hashes["emulator"] == runtime["fceux"]["binary_sha256"]
    assert hashes["rom"] == runtime["baseline"]["rom_file_sha256"]
    path = BATCH / "batch.csv"
    assert validation["trace_sha256"] == digest(path)
    observed = {}
    for row in rows(path):
        name, frame = row["trial"], int(row["frame"])
        samples = observed.setdefault(name, {})
        assert frame not in samples
        samples[frame] = bytes.fromhex(row["ram_hex"])
    assert list(observed) == [*jobs, "repeat"]
    expected_frames = list(range(DEEP, CHECKPOINT + 1))
    assert all(list(samples) == expected_frames for samples in observed.values())
    control = {frame: archived[frame] for frame in expected_frames}
    assert observed.pop("repeat") == observed["baseline"] == control
    return observed, validation["trace_sha256"]


def describe(frame, ram):
    x, y, speed, force, cam = course(ram)
    return dict(frame=frame, x=x / 16, y=y, speed=speed, force=force, camera=cam,
                separation=x // 16 - cam, state=ram[0x1D], engine=ram[0x0E],
                side_timer=ram[0x785], collision=ram[0x490])


def collect(archived, jobs):
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    observed, batch_hash = read_batch(archived, jobs, runtime)
    candidates, supports, distinct = [], {}, {}
    cold_matches = 0
    for name, data in jobs.items():
        ram = observed[name]
        trace_hash = sha256(b"".join(ram.values())).hexdigest()
        assert ram[DEEP] == archived[DEEP]
        for attempt in ("replay", "cold"):
            folder = OUT / name / attempt
            manifest = folder / "validation.json"
            if manifest.exists() and json.loads(manifest.read_text())["status"] == "complete":
                original, _ = cold_snapshots(folder, data, runtime)
                assert original == ram, (name, "Cold FM2 differs from restored controller replay")
                cold_matches += 1
        end = describe(CHECKPOINT, ram[CHECKPOINT])
        candidates.append(dict(id=name, pose=end, movie_sha256=sha256(data).hexdigest(),
                               trace_sha256=trace_hash))
        for frame in range(6806, 6821):
            state = ram[frame]
            if (state[0x0E], state[0x1D], state[0xCE], state[0x490], state[0x704]) != (8, 0, 112, 255, 0):
                continue
            x, cam, motion = position(state), camera(state), movement(state)
            support = (frame, x, cam, motion, state[0x785])
            supports.setdefault(support, name)
            remaining = CHECKPOINT - frame
            held = min(remaining, max(0, state[0x785] - 1))
            if x + relaxed_motion(motion[0], remaining) >= TARGET and (
                    x + relaxed_motion(motion[0], held)) // 16 - cam >= 132:
                distinct.setdefault(support, name)

    modeled, advances = [], 0
    for (frame, x, cam, motion, timer), name in distinct.items():
        item = dict(id=name, frame=frame, x=x / 16, camera=cam, motion=motion, side_timer=timer)
        if advances >= MODEL_LIMIT:
            modeled.append(dict(item, status="incomplete"))
            continue
        allowance = MODEL_LIMIT - advances
        try:
            best, count = search(frame, x, motion, allowance)
        except AssertionError:
            advances = MODEL_LIMIT
            modeled.append(dict(item, status="incomplete"))
        else:
            advances += count
            modeled.append(dict(item, status="complete", maximum_x=best / 16, advances=count))
    ranked = sorted((c for c in candidates if c["pose"]["engine"] == 8),
                    key=lambda c: (-c["pose"]["x"], -c["pose"]["separation"]))
    credible = [c for c in ranked if c["pose"]["separation"] >= 132]
    return dict(parent_sha256=MOVIE_SHA, start_ram_sha256=ROOT_SHA, replays=len(candidates),
                batch_trace_sha256=batch_hash, cold_matches=cold_matches,
                distinct_open_supports=len(supports), relaxed_supports=modeled,
                best_position=ranked[:4], best_with_offset=credible[:6],
                actual_qualifiers=[c for c in credible if c["pose"]["x"] * 16 >= TARGET],
                all_candidates_sha256=sha256(json.dumps(candidates, sort_keys=True).encode()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "run", "report", "cold"))
    parser.add_argument("trial", nargs="?")
    args = parser.parse_args()
    archived, jobs = setup()
    if args.stage == "check":
        print(f"Checked {len(jobs) - 1} changed movies and exact force-96 root.")
    elif args.stage == "run":
        run_batch(archived, jobs)
    elif args.stage == "cold":
        if args.trial not in jobs:
            parser.error("Choose a trial name for the cold movie replay.")
        folder = OUT / args.trial
        folder.mkdir(parents=True, exist_ok=True)
        movie = folder / "trial.fm2"
        if movie.exists():
            assert movie.read_bytes() == jobs[args.trial]
        else:
            movie.write_bytes(jobs[args.trial])
        subprocess.run([sys.executable, str(VERIFY), "--movie", str(movie), "--out", str(folder / "cold"),
                        "--start", str(DEEP), "--end", str(CHECKPOINT)], cwd=ROOT, check=True)
    else:
        print(json.dumps(collect(archived, jobs), indent=2))


if __name__ == "__main__":
    main()
