#!/usr/bin/env python3
"""Compare independent late clip steering from two pinned 4-2 starts."""

import argparse
from collections import Counter
import csv
from hashlib import file_digest, sha256
from itertools import groupby, product
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E265"
TOOLCHAIN = json.loads((ROOT / "toolchain.json").read_text())
VERIFY = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
BRANCH, LAST_EDIT, END = 6793, 6798, 6843
CHECKPOINTS = (*range(6794, 6800), *range(6812, 6817), END)
SEEDS = {
    "remake": (
        "local/experiments/E236/remake.fm2",
        "local/experiments/E237/fceux-source-001",
        "5f437dd1c008536c4d2ca2a1d1a6589851c9621706de9cadd51736a8407e3f29",
        476.5625, 96,
    ),
    "force252": (
        "experiments/E254-four-two-compensated-clip-approach/candidates/late-phase-4.fm2",
        "local/experiments/E254/late-phase-4-fceux",
        "c934c4797c90de41ef278e6240d3c4125f2ca51fa7b2603b8ec8a922ca0e09f8",
        476.3125, 252,
    ),
}
WITNESSES = {"remake": "input-0012", "force252": "input-0074"}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def saved_samples(folder, movie_hash):
    validation = json.loads((folder / "validation.json").read_text())
    trace = folder / "trace.csv"
    assert validation["status"] == "complete" and validation["trace_sha256"] == digest(trace)
    assert validation["hashes"]["movie"] == movie_hash
    assert validation["hashes"]["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == TOOLCHAIN["fceux"]["binary_sha256"]
    with trace.open(newline="") as stream:
        samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                   if BRANCH <= int(row["frame"]) <= END}
    assert list(samples) == list(range(BRANCH, END + 1))
    assert all(len(ram) == 2048 for ram in samples.values())
    return samples, validation["trace_sha256"]


def pose(frame, ram):
    x = 256 * ram[0x6D] + ram[0x86]
    camera = 256 * ram[0x71A] + ram[0x71C]
    return dict(frame=frame, x=x + ram[0x400] / 256, y=ram[0xCE],
                speed=int.from_bytes(ram[0x57:0x58], signed=True), force=ram[0x705],
                facing=ram[0x33], moving=ram[0x45], side_timer=ram[0x785],
                collision=ram[0x490], camera=camera, separation=x - camera,
                state=ram[0x1D], engine=ram[0x0E])


def load_seed(name):
    path, archive, movie_hash, x, force = SEEDS[name]
    movie = ROOT / path
    assert digest(movie) == movie_hash
    lines = movie.read_bytes().splitlines(keepends=True)
    assert lines[0].strip() == b"version 3" and not any(line.startswith(b"savestate ") for line in lines)
    indexes = [i for i, line in enumerate(lines) if line.startswith(b"|")]
    pads = []
    for index in indexes[BRANCH:END]:
        fields = lines[index].split(b"|")
        assert fields[1] == b"0"
        assert all(len(pad) == 8 and all(column in (46, 32, letter)
                                        for column, letter in zip(pad, b"RLDUTSBA", strict=True))
                   for pad in fields[2:4])
        pads.append(tuple(pad.decode("ascii") for pad in fields[2:4]))
    assert len(pads) == END - BRANCH
    samples, trace_hash = saved_samples(ROOT / archive, movie_hash)
    start = pose(BRANCH, samples[BRANCH])
    assert (start["x"], start["y"], start["force"], start["camera"], start["speed"],
            start["side_timer"], start["collision"], start["engine"]) == (x, 122, force, 361, 0, 16, 253, 8)
    return movie, lines, indexes, pads, samples, trace_hash


def schedules(pads):
    original = tuple(p1 for p1, _ in pads[:LAST_EDIT - BRANCH])
    variants = []
    for frame, mask in enumerate(original, BRANCH + 1):
        tails = [mask[2:]]
        if frame == 6796:
            tails.append(mask[2:6] + ("." if mask[6] == "B" else "B") + mask[7])
        variants.append([prefix + tail for prefix, tail in product(("..", ".L", "R.", "RL"), tails)])
    changed = {f"input-{i:04}": edits for i, edits in enumerate(product(*variants)) if edits != original}
    assert len(changed) == 2047
    return {"control": original, **changed, "restore": original}


def lua_pads(pads):
    return "{" + ",".join(map(json.dumps, pads)) + "}"


def make_job(folder, pads, samples, trials):
    lines = [f"return {{branch={BRANCH},root={json.dumps(samples[BRANCH].hex())},",
             f"out={json.dumps(str(folder))},checkpoints={{",
             ",".join(f"[{frame}]=true" for frame in CHECKPOINTS), "},pads={"]
    lines.extend(lua_pads(pair) + "," for pair in pads)
    lines.append("},trials={")
    for name, edits in trials.items():
        control = "true" if name in ("control", "restore") else "false"
        lines.append(f"{{name={json.dumps(name)},control={control},edits={lua_pads(edits)}}},")
    return "\n".join((*lines, "}}", ""))


def run(name):
    movie, _, _, pads, samples, _ = load_seed(name)
    folder = OUT / name
    config, qt = folder / "config", folder / "qt-config/TasEmulators.org"
    config.mkdir(parents=True)
    qt.mkdir(parents=True)
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    job = folder / "job.lua"
    job.write_text(make_job(folder, pads, samples, schedules(pads)))
    rom = ROOT / TOOLCHAIN["baseline"]["local_rom_path"]
    emulator = Path(TOOLCHAIN["fceux"]["binary_path"])
    assert digest(rom) == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert digest(emulator) == TOOLCHAIN["fceux"]["binary_sha256"]
    env = dict(os.environ, E265_REPLAY_JOB=str(job), FCEUX_CONFIG_DIR=str(config),
               XDG_CONFIG_HOME=str(qt.parent))
    command = [str(emulator), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(HERE / "replay.lua"), str(rom)]
    with (folder / "run.log").open("w") as log:
        subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                       check=True, timeout=240)
    assert (folder / "complete.txt").read_text() == "ok\n"


def changed_movie(lines, indexes, edits):
    result = lines.copy()
    for i, mask in zip(indexes[BRANCH:LAST_EDIT], edits, strict=True):
        fields = result[i].split(b"|")
        fields[2] = mask.encode("ascii")
        result[i] = b"|".join(fields)
    return b"".join(result)


def batch_samples(name, pads, original):
    folder = OUT / name
    trials = schedules(pads)
    assert (folder / "complete.txt").read_text() == "ok\n"
    assert (folder / "job.lua").read_text() == make_job(folder, pads, original, trials)
    with (folder / "batch.csv").open(newline="") as stream:
        batches = groupby(csv.DictReader(stream), key=lambda row: row["trial"])
        for (trial, rows), expected in zip(batches, trials, strict=True):
            assert trial == expected
            frames = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows}
            if trial in ("control", "restore"):
                assert frames == {frame: data for frame, data in original.items() if frame > BRANCH}
            else:
                assert list(frames) == list(CHECKPOINTS)
                assert all(len(ram) == 2048 for ram in frames.values())
            yield trial, frames


def report(name):
    sys.path.insert(0, str(ROOT / "experiments/E200-four-two-clip-jump-edge"))
    import bound

    _, _, _, pads, original, anchor_hash = load_seed(name)
    trials = schedules(pads)
    endpoints, supports, contact_counts = {}, {}, Counter()
    for trial, frames in batch_samples(name, pads, original):
        if trial == "restore":
            continue
        end = pose(END, frames[END])
        endpoints.setdefault(tuple(end.values()), (end, trial))
        landing = pose(6796, frames[6796])
        positive = landing["state"] == 0 and landing["y"] == 128 and landing["speed"] > 0
        contact_counts["positive_landing" if positive else "other_landing"] += 1
        for frame in range(6812, 6817):
            ram = frames[frame]
            if (ram[0x0E], ram[0x1D], ram[0xCE]) != (8, 0, 112) or (ram[0x490], ram[0x704]) != (255, 0):
                continue
            start_x, camera, state = bound.position(ram), bound.camera(ram), bound.movement(ram)
            timer = ram[0x785]
            held_reach = start_x + bound.relaxed_motion(state[0], max(0, timer - 1))
            ceiling = start_x + bound.relaxed_motion(state[0], END - frame)
            supports.setdefault((frame, start_x, camera, state, timer), (trial, held_reach // 16 - camera, ceiling))

    pairs = endpoints.values()
    held = [entry for entry in pairs if entry[0]["separation"] >= 132]
    best_held = max(held, key=lambda entry: entry[0]["x"], default=None)
    best_changed_held = max((entry for entry in held if entry[1] != "control"),
                            key=lambda entry: entry[0]["x"], default=None)
    best_any = max(pairs, key=lambda entry: (entry[0]["x"], entry[0]["separation"]))
    support_rows = sorted(((value[2], value[1], -key[0], key, value[0]) for key, value in supports.items()),
                          reverse=True)
    qualified = [row for row in support_rows if row[1] >= 132 and row[0] >= bound.TARGET]
    projected, explored = [], 0
    for ceiling, offset, _, (frame, x, camera, state, timer), trial in qualified:
        best, transitions = bound.search(frame, x, state, 2_000_000 - explored)
        explored += transitions
        projected.append(dict(trial=trial, frame=frame, x=x / 16, camera=camera, speed=state[0],
                              side_timer=timer, optimistic_x=ceiling / 16, potential_offset=offset,
                              relaxed_x=best / 16, qualifies=best >= bound.TARGET))
    folder = OUT / name
    return dict(seed=name, archive_sha256=anchor_hash, changed=len(trials) - 2,
                trace_sha256=digest(folder / "batch.csv"),
                distinct_end_poses=len(endpoints), distinct_upper_supports=len(supports),
                contact_counts=contact_counts, root=pose(BRANCH, original[BRANCH]),
                control=pose(END, original[END]), best_any=best_any, best_held=best_held,
                best_changed_held=best_changed_held,
                best_changed_inputs=trials[best_changed_held[1]] if best_changed_held else None,
                optimistic_held_x=max((ceiling / 16 for ceiling, offset, *_ in support_rows
                                       if offset >= 132), default=None),
                relaxed_transitions=explored, projected=projected)


def direct(name, trial):
    _, lines, indexes, pads, _, _ = load_seed(name)
    edits = schedules(pads)[trial]
    folder = OUT / name
    movie = folder / f"{trial}.fm2"
    movie.write_bytes(changed_movie(lines, indexes, edits))
    destination = folder / f"direct-{trial}"
    subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(destination),
                    "--start", str(BRANCH), "--end", str(END)], cwd=ROOT, check=True, stdout=sys.stderr)
    return verify_witness(name, trial)


def verify_witness(name, trial):
    _, lines, indexes, pads, original, _ = load_seed(name)
    edits = schedules(pads)[trial]
    folder = OUT / name
    movie = folder / f"{trial}.fm2"
    expected = sha256(changed_movie(lines, indexes, edits)).hexdigest()
    assert digest(movie) == expected
    samples, trace_hash = saved_samples(folder / f"direct-{trial}", expected)
    batched = next(frames for label, frames in batch_samples(name, pads, original) if label == trial)
    assert samples[BRANCH] == original[BRANCH]
    assert batched == {frame: samples[frame] for frame in batched}
    return dict(seed=name, trial=trial, controller_1=edits, movie_sha256=expected,
                trace_sha256=trace_hash, matched_frames=len(batched) + 1,
                landing=pose(6796, samples[6796]), end=pose(END, samples[END]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=(*SEEDS, "all"))
    subcommands = parser.add_subparsers(dest="action", required=True)
    for name in ("check", "run", "report"):
        subcommands.add_parser(name)
    subcommands.add_parser("direct").add_argument("trial")
    args = parser.parse_args()
    if args.seed == "all":
        if args.action != "report":
            parser.error("Select one seed for input checks or replays.")
        evidence = dict(worker_sha256=digest(HERE / "replay.lua"),
                        rom_sha256=TOOLCHAIN["baseline"]["rom_file_sha256"],
                        emulator_sha256=TOOLCHAIN["fceux"]["binary_sha256"],
                        batches=[report(name) for name in SEEDS],
                        direct=[verify_witness(name, trial) for name, trial in WITNESSES.items()])
        print(json.dumps(evidence, indent=2))
    elif args.action == "check":
        _, _, _, pads, samples, _ = load_seed(args.seed)
        print(f"{args.seed}: {len(schedules(pads)) - 2} changed movies from {pose(BRANCH, samples[BRANCH])}")
    elif args.action == "run":
        run(args.seed)
    elif args.action == "report":
        print(json.dumps(report(args.seed), indent=2))
    else:
        print(json.dumps(direct(args.seed, args.trial), indent=2))


if __name__ == "__main__":
    main()
