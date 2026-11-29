#!/usr/bin/env python3
"""Compare the first 4-2 clip jump from two pinned controller histories."""

import argparse
import csv
from itertools import groupby, product
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
OUT = ROOT / "local/experiments/E286"
EARLIER = EXPERIMENTS / "E265-four-two-late-clip-steering"
WORKER = EARLIER / "replay.lua"
BRANCH, END = 6798, 6843
CHECKPOINTS = (*range(6799, 6803), *range(6809, 6820), END)
SEEDS = {
    "remake": (
        ROOT / "local/experiments/E236/remake.fm2",
        ROOT / "local/experiments/E237/fceux-source-001",
        "5f437dd1c008536c4d2ca2a1d1a6589851c9621706de9cadd51736a8407e3f29",
        (480.6875, 2, 15),
    ),
    "wide": (
        EARLIER / "candidates/remake-wide-exit.fm2",
        ROOT / "local/experiments/E265/remake/direct-input-0012",
        "d9ccb91f0e42b7aeccf2ab96b0958b7d8f18eabd893bfbb2934535f254b3dc41",
        (481.5625, 0, 16),
    ),
}
CONTROLS = ("control", "restored")
WITNESSES = {"remake": "a01-rise-rrb", "wide": "a01-6813-rr"}

sys.path.insert(0, str(EARLIER))
from steer import TOOLCHAIN, VERIFY, digest, lua_pads, pose, saved_samples

sys.path.insert(0, str(EXPERIMENTS / "E200-four-two-clip-jump-edge"))
import bound


def load(name):
    movie, archive, movie_hash, expected_start = SEEDS[name]
    assert digest(movie) == movie_hash
    lines = movie.read_bytes().splitlines(keepends=True)
    indexes = [index for index, line in enumerate(lines) if line.startswith(b"|")]
    pads = []
    for index in indexes[BRANCH:END]:
        fields = lines[index].split(b"|")
        assert fields[1] == b"0"
        assert all(len(pad) == 8 for pad in fields[2:4])
        pads.append(tuple(pad.decode("ascii") for pad in fields[2:4]))
    assert len(pads) == END - BRANCH
    samples, trace_hash = saved_samples(archive, movie_hash)
    reference = {frame: samples[frame] for frame in range(BRANCH, END + 1)}
    start = pose(BRANCH, reference[BRANCH])
    assert (start["x"], start["speed"], start["side_timer"]) == expected_start
    assert (start["y"], start["state"], start["engine"], start["camera"]) == (124, 1, 8, 361)
    assert lines[indexes[BRANCH - 1]].split(b"|")[2].endswith(b"A")
    return movie, lines, indexes, pads, reference, trace_hash


def schedules(pads):
    original = tuple(first for first, _ in pads)
    unique = {original: "control"}
    approaches = {"rise": (6799, 6800, 6801),
                  "6811": (6811, 6812), "6812": (6812, 6813), "6813": (6813, 6814)}
    for hold in range(1, 13):
        held = list(original)
        for index in range(hold - 1):
            held[index] = held[index][:7] + "A"
        for label, frames in approaches.items():
            for directions in product(("n", "l", "r", "b"), repeat=len(frames)):
                trial = held.copy()
                for frame, direction in zip(frames, directions, strict=True):
                    index = frame - BRANCH - 1
                    prefix = {"n": "..", "l": ".L", "r": "R.", "b": "RL"}[direction]
                    trial[index] = prefix + trial[index][2:6] + "B" + trial[index][7]
                unique.setdefault(tuple(trial), f"a{hold:02}-{label}-{''.join(directions)}")
    assert len(unique) <= 1344
    return {name: inputs for inputs, name in unique.items()} | {"restored": original}


def job_text(folder, pads, reference):
    checkpoints = ",".join(f"[{frame}]=true" for frame in CHECKPOINTS)
    lines = [f"return {{branch={BRANCH},root={json.dumps(reference[BRANCH].hex())},",
             f"out={json.dumps(str(folder))},checkpoints={{{checkpoints}}},pads={{"]
    lines.extend(lua_pads(ports) + "," for ports in pads)
    lines.append("},trials={")
    for name, inputs in schedules(pads).items():
        control = "true" if name in CONTROLS else "false"
        lines.append(f"{{name={json.dumps(name)},control={control},edits={lua_pads(inputs)}}},")
    return "\n".join((*lines, "}}", ""))


def run(name, seed):
    movie, _, _, pads, reference, _ = seed
    folder = OUT / name
    config = folder / "config"
    qt = folder / "qt-config/TasEmulators.org"
    config.mkdir(parents=True)
    qt.mkdir(parents=True)
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    job = folder / "job.lua"
    job.write_text(job_text(folder, pads, reference))
    rom = ROOT / TOOLCHAIN["baseline"]["local_rom_path"]
    emulator = Path(TOOLCHAIN["fceux"]["binary_path"])
    assert digest(rom) == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert digest(emulator) == TOOLCHAIN["fceux"]["binary_sha256"]
    env = dict(os.environ, E265_REPLAY_JOB=str(job), FCEUX_CONFIG_DIR=str(config),
               XDG_CONFIG_HOME=str(qt.parent), QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy")
    command = [str(emulator), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(WORKER), str(rom)]
    with (folder / "run.log").open("w") as log:
        subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                       check=True, timeout=240)
    assert (folder / "complete.txt").read_text() == "ok\n"
    artifacts = (movie, WORKER, job, folder / "batch.csv", rom, emulator)
    (folder / "hashes.json").write_text(json.dumps({path.name: digest(path) for path in artifacts}) + "\n")


def batch(name, seed):
    movie, _, _, pads, reference, _ = seed
    folder = OUT / name
    trace = folder / "batch.csv"
    job = folder / "job.lua"
    assert (folder / "complete.txt").read_text() == "ok\n"
    assert job.read_text() == job_text(folder, pads, reference)
    hashes = json.loads((folder / "hashes.json").read_text())
    assert all(hashes[path.name] == digest(path) for path in (movie, WORKER, job, trace))
    assert hashes[Path(TOOLCHAIN["baseline"]["local_rom_path"]).name] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert hashes[Path(TOOLCHAIN["fceux"]["binary_path"]).name] == TOOLCHAIN["fceux"]["binary_sha256"]
    with trace.open(newline="") as stream:
        groups = groupby(csv.DictReader(stream), key=lambda row: row["trial"])
        for (label, rows), expected in zip(groups, schedules(pads), strict=True):
            assert label == expected
            samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows}
            if label in CONTROLS:
                assert samples == {frame: reference[frame] for frame in range(BRANCH + 1, END + 1)}
            else:
                assert list(samples) == list(CHECKPOINTS) and all(len(ram) == 2048 for ram in samples.values())
            yield label, samples


def summarize(name, seed):
    _, _, _, pads, reference, trace_hash = seed
    actual = []
    supports = {}
    for label, samples in batch(name, seed):
        if label == "restored":
            continue
        end = pose(END, samples[END])
        first_support = None
        for frame, ram in samples.items():
            if (ram[0x0E], ram[0x1D], ram[0xCE], ram[0x490], ram[0x704]) != (8, 0, 112, 255, 0):
                continue
            if first_support is None:
                first_support = pose(frame, ram)
            x, camera, state, timer = bound.position(ram), bound.camera(ram), bound.movement(ram), ram[0x785]
            offset = (x + bound.relaxed_motion(state[0], max(0, timer - 1))) // 16 - camera
            ceiling = x + bound.relaxed_motion(state[0], END - frame)
            if offset >= 132:
                supports.setdefault((frame, x, camera, state, timer), (label, ceiling))
        actual.append(dict(trial=label, end=end, first_sampled_support=first_support))

    changed = actual[1:]
    live = [trial for trial in changed if trial["end"]["engine"] == 8]
    retained = [trial for trial in live if trial["end"]["separation"] >= 132]
    changed_held = max(retained, key=lambda trial: (trial["end"]["x"], trial["end"]["separation"]), default=None)
    fastest = max(live, key=lambda trial: (trial["end"]["x"], trial["end"]["separation"]))
    earlier_supports = [trial for trial in live if trial["first_sampled_support"]]
    first = min(earlier_supports, key=lambda trial: (trial["first_sampled_support"]["frame"],
                                                   -trial["first_sampled_support"]["x"]))
    projected = []
    steps = 0
    for (frame, x, camera, state, timer), (label, ceiling) in supports.items():
        if ceiling < bound.TARGET:
            continue
        limit, count = bound.search(frame, x, state, 1_000_000 - steps)
        steps += count
        projected.append(dict(trial=label, frame=frame, x=x / 16, camera=camera, speed=state[0],
                              force=state[1], timer=timer, projected_x=limit / 16))
    traces = OUT / name
    return dict(seed=name, parent_trace_sha256=trace_hash, branch_pose=pose(BRANCH, reference[BRANCH]),
                batch_trace_sha256=digest(traces / "batch.csv"), control=actual[0],
                changed=len(changed), held_count=len(retained), earliest_changed_support=first,
                best_changed_held=changed_held, fastest_changed=fastest,
                changed_pace_qualifiers=[trial for trial in retained if trial["end"]["x"] >= bound.TARGET / 16
                                         and trial["end"]["speed"] == 40],
                possible_held_supports=len(supports),
                optimistic_held_x=max((ceiling / 16 for _, ceiling in supports.values()), default=None),
                projected=projected, model_advances=steps, schedules=len(schedules(pads)))


def direct(name, seed, label):
    _, lines, indexes, pads, _, _ = seed
    inputs = schedules(pads)[label]
    assert label not in CONTROLS
    folder = OUT / name
    movie = folder / f"{label}.fm2"
    for index, mask in zip(indexes[BRANCH:END], inputs, strict=True):
        fields = lines[index].split(b"|")
        fields[2] = mask.encode("ascii")
        lines[index] = b"|".join(fields)
    movie.write_bytes(b"".join(lines))
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy")
    subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie),
                    "--out", str(folder / f"direct-{label}"), "--start", "6793",
                    "--end", str(END)], cwd=ROOT, env=env, check=True, stdout=sys.stderr)


def witness(name, seed, label):
    _, _, _, pads, reference, _ = seed
    folder = OUT / name
    movie = folder / f"{label}.fm2"
    inputs = schedules(pads)[label]
    observed, trace_hash = saved_samples(folder / f"direct-{label}", digest(movie))
    assert observed[BRANCH] == reference[BRANCH]
    expected = next(samples for trial, samples in batch(name, seed) if trial == label)
    assert expected == {frame: observed[frame] for frame in expected}
    changed_inputs = {frame: mask for frame, (mask, original) in
                      enumerate(zip(inputs, pads, strict=True), BRANCH + 1) if mask != original[0]}
    return dict(trial=label, matched_samples=len(expected) + 1, inputs=changed_inputs,
                movie_sha256=digest(movie), trace_sha256=trace_hash,
                matches_parent_end=observed[END] == reference[END])


def pipe_scroll():
    folder = ROOT / "local/experiments/E260/remake-early-001"
    trace = folder / "trace.csv"
    report = json.loads((folder / "validation.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["emulator"] == TOOLCHAIN["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert report["hashes"]["movie"] == digest(folder.parent / "remake-early.fm2")
    with trace.open(newline="") as stream:
        samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                   if 7160 <= int(row["frame"]) <= 7208}
    assert list(samples) == list(range(7160, 7209))
    for frame, ram in samples.items():
        assert (ram[0x6FF], ram[0x3A1], ram[0x723], ram[0x785]) == (1, 0, 0, 0)
        assert bound.camera(ram) == 1216 + frame - 7160 and ram[0x755] >= 80
        assert ram[0xF:0x15] == bytes((0, 1, 1, 1, 1, 0))
        assert (ram[0x750], ram[0x751]) == ((47, 0) if frame < 7162 else (66, 8))
    assert [samples[frame][0x71F] for frame in range(7160, 7163)] == [7, 6, 5]
    assert [samples[frame][0x772] for frame in (7207, 7208)] == [3, 0]
    return dict(trace_sha256=digest(trace), verified_updates=len(samples),
                checkpoints=[dict(frame=frame, camera=bound.camera(samples[frame]),
                                  saved_scroll=samples[frame][0x6FF], parser_task=samples[frame][0x71F],
                                  destination=list(samples[frame][0x750:0x752]))
                             for frame in (7160, 7161, 7162, 7207, 7208)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=(*SEEDS, "all"))
    parser.add_argument("action", choices=("check", "run", "report", "direct", "witness"))
    parser.add_argument("trial", nargs="?")
    args = parser.parse_args()
    if args.seed == "all":
        if args.action != "report":
            parser.error("Select one start for a single replay.")
        seeds = {name: load(name) for name in SEEDS}
        report = dict(pipe_scroll=pipe_scroll(),
                      batches={name: summarize(name, seed) for name, seed in seeds.items()},
                      witnesses={name: witness(name, seeds[name], trial) for name, trial in WITNESSES.items()})
        print(json.dumps(report, indent=2))
        return
    seed = load(args.seed)
    if args.action == "check":
        print(f"{args.seed}: {len(schedules(seed[3])) - 2} changes from the pinned anchor; "
              f"ordinary movement verified on {bound.verify_control()[1]} archived updates")
    elif args.action == "run":
        run(args.seed, seed)
    elif args.action == "report":
        print(json.dumps(summarize(args.seed, seed), indent=2))
    else:
        if args.trial is None:
            parser.error("Select a changed trial.")
        if args.action == "direct":
            direct(args.seed, seed, args.trial)
        print(json.dumps(witness(args.seed, seed, args.trial), indent=2))


if __name__ == "__main__":
    main()
