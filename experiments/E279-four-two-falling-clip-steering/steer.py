#!/usr/bin/env python3
"""Compare the three falling 4-2 clip steering inputs from the exact remake."""

import argparse
import csv
from hashlib import file_digest, sha256
from itertools import groupby, product
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
MOVIE = LOCAL / "E236/remake.fm2"
ARCHIVE = LOCAL / "E237/fceux-source-001"
OUT = LOCAL / "E279"
NATIVE = OUT / "native-001"
PINNED = OUT / "fceux-001"
PINNED_CHECK = OUT / "fceux-selected-001"
WORKER = ROOT / "experiments/E265-four-two-late-clip-steering/replay.lua"
VERIFY = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
WITNESS = "steer-nnl"
BRANCH, LAST_EDIT, END = 6790, 6793, 6843
MOVIE_SHA = "5f437dd1c008536c4d2ca2a1d1a6589851c9621706de9cadd51736a8407e3f29"
ROOT_SHA = "d3176630a23653f447439365a55272f285312ebacbffb26162814bcbfe8e7334"
TARGET_X = 564 * 256 + 32


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def samples(trace):
    result = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in trace
              if BRANCH <= int(row["frame"]) <= END}
    assert list(result) == list(range(BRANCH, END + 1))
    assert all(len(ram) == 2048 for ram in result.values())
    return result


def pose(frame, ram):
    x = ram[0x6D] * 256 + ram[0x86]
    camera = ram[0x71A] * 256 + ram[0x71C]
    return dict(frame=frame, x256=x * 256 + ram[0x400], y=ram[0xCE], camera=camera,
                separation=x - camera, speed=(ram[0x57] + 128) % 256 - 128,
                speed_cache=ram[0x700], force=ram[0x705], facing=ram[0x33], moving=ram[0x45],
                side_timer=ram[0x785], collision=ram[0x490],
                state=ram[0x1D], engine=ram[0x0E])


def reference():
    validation = json.loads((ARCHIVE / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    trace = ARCHIVE / "trace.csv"
    assert validation["status"] == "complete" and digest(trace) == validation["trace_sha256"]
    assert digest(MOVIE) == validation["hashes"]["movie"] == MOVIE_SHA
    assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    data = samples(rows(trace))
    assert sha256(data[BRANCH]).hexdigest() == ROOT_SHA
    return data, digest(trace)


def config():
    pads = [line.split("|")[2] for line in MOVIE.read_text().splitlines() if line.startswith("|")]
    original = tuple(pads[BRANCH:LAST_EDIT])
    assert original == ("........",) * 3
    directions = {"n": "..", "l": ".L", "r": "R.", "b": "RL"}
    trials = []
    for choice in product(directions, repeat=len(original)):
        edits = [dict(frame=BRANCH + offset, length=1, buttons=directions[direction] + pad[2:])
                 for offset, (direction, pad) in enumerate(zip(choice, original, strict=True), 1)
                 if directions[direction] != pad[:2]]
        if edits:
            trials.append(dict(id="steer-" + "".join(choice), edits=edits))

    assert len(trials) == 63
    floor = dict(id="lower-floor", kind="diagnostic", start_frame=BRANCH + 1, end_frame=6801,
                 when={"0x000e": 8, "0x001d": 0, "0x00ce": 128})
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[floor], references={}, continuations=[],
                trace_windows=[dict(start_frame=BRANCH, end_frame=END)],
                limits=dict(max_episodes=64, max_emulated_frames=BRANCH + 65 * (END - BRANCH)))


def harness(path, *args):
    subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), *args], cwd=ROOT, check=True)


def native_control(original, definition):
    trace = NATIVE / "trace.csv"
    receipt = json.loads((NATIVE / "run.json").read_text())
    assert receipt["status"] == "complete" and receipt["config"] == definition
    assert receipt["outputs_sha256"][trace.name] == digest(trace)
    assert receipt["hashes_sha256"]["movie"] == MOVIE_SHA
    assert receipt["counters"]["comparison_frames"] == END - BRANCH
    control = samples(row for row in rows(trace) if row["episode_id"] == "baseline")
    return dict(trace_sha256=digest(trace), definition_commit=receipt["source"]["commit"],
                exact_root=control[BRANCH] == original[BRANCH],
                branch=pose(BRANCH, control[BRANCH]), pinned_branch=pose(BRANCH, original[BRANCH]))


def jobs(original, definition):
    movie_rows = [line for line in MOVIE.read_bytes().splitlines(keepends=True) if line.startswith(b"|")]
    pads = []
    for row in movie_rows[BRANCH:END]:
        fields = row.decode("ascii").split("|")
        assert fields[1] == "0" and len(fields[2]) == len(fields[3]) == 8
        pads.append(fields[2:4])

    def table(values):
        return "{" + ",".join(json.dumps(value) for value in values) + "}"

    opening = pads[:LAST_EDIT - BRANCH]
    choices = {"baseline": [pad[0] for pad in opening]}
    for trial in definition["trials"]:
        choice = choices["baseline"].copy()
        for edit in trial["edits"]:
            choice[edit["frame"] - BRANCH - 1] = edit["buttons"]
        choices[trial["id"]] = choice
    choices["restore"] = choices["baseline"]
    assert len({tuple(choice) for choice in choices.values()}) == 64

    checkpoints = ",".join(f"[{frame}]=true" for frame in range(BRANCH + 1, END + 1))
    lua = [f"return {{branch={BRANCH},root={json.dumps(original[BRANCH].hex())},",
           f"out={json.dumps(str(PINNED))},checkpoints={{{checkpoints}}},pads={{"]
    lua.extend(table(pair) + "," for pair in pads)
    lua.append("},trials={")
    for name, choice in choices.items():
        lua.append(f"{{name={json.dumps(name)},control=false,edits={table(choice)}}},")
    lua.extend(("}}", ""))
    return "\n".join(lua), list(choices)


def run_pinned(original, definition):
    assert not native_control(original, definition)["exact_root"]
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / toolchain["baseline"]["local_rom_path"]
    emulator = Path(toolchain["fceux"]["binary_path"])
    assert digest(rom) == toolchain["baseline"]["rom_file_sha256"]
    assert digest(emulator) == toolchain["fceux"]["binary_sha256"]
    config = PINNED / "config"
    qt = PINNED / "qt-config/TasEmulators.org"
    PINNED.mkdir()
    config.mkdir()
    qt.mkdir(parents=True)
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    job = PINNED / "job.lua"
    job.write_text(jobs(original, definition)[0])
    env = dict(os.environ, E265_REPLAY_JOB=str(job), FCEUX_CONFIG_DIR=str(config),
               XDG_CONFIG_HOME=str(qt.parent), QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy")
    command = [str(emulator), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(MOVIE), "--loadlua", str(WORKER), str(rom)]
    with (PINNED / "run.log").open("w") as log:
        subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                       check=True, timeout=150)
    assert (PINNED / "complete.txt").read_text() == "ok\n"
    artifacts = dict(movie=MOVIE, rom=rom, emulator=emulator, worker=WORKER,
                     job=job, trace=PINNED / "batch.csv")
    (PINNED / "validation.json").write_text(
        json.dumps({name: digest(path) for name, path in artifacts.items()}, indent=2) + "\n")


def pinned_episodes(original, definition):
    assert (PINNED / "complete.txt").read_text() == "ok\n"
    job, episodes = jobs(original, definition)
    assert (PINNED / "job.lua").read_text() == job
    trace = PINNED / "batch.csv"
    hashes = json.loads((PINNED / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert hashes["trace"] == digest(trace) and hashes["job"] == digest(PINNED / "job.lua")
    assert hashes["movie"] == MOVIE_SHA and hashes["worker"] == digest(WORKER)
    assert hashes["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert hashes["emulator"] == toolchain["fceux"]["binary_sha256"]
    for (trial, trace_rows), expected in zip(groupby(rows(trace), key=lambda row: row["trial"]),
                                            episodes, strict=True):
        sample_rows = [{"frame": str(BRANCH), "ram_hex": original[BRANCH].hex()}, *trace_rows]
        data = samples(sample_rows)
        assert trial == expected
        if trial in ("baseline", "restore"):
            assert data == original
        yield trial, data


def report(original, archive_sha, definition):
    observations = []
    rejoined = {}
    witness = None
    for trial, data in pinned_episodes(original, definition):
        if trial == "restore":
            continue
        if trial != "baseline" and data[END] == original[END]:
            last_difference = max((frame for frame, ram in data.items() if ram != original[frame]),
                                  default=BRANCH - 1)
            rejoined[trial] = last_difference + 1
        if trial == WITNESS and (PINNED_CHECK / "validation.json").exists():
            witness = checked_witness(trial, data)
        movement = [pose(frame, ram) for frame, ram in data.items()]
        positive = next((p for p in movement if p["speed"] > 0), None)
        floor = next((p for p in movement if 6791 <= p["frame"] <= 6801 and
                      (p["engine"], p["state"], p["y"]) == (8, 0, 128)), None)
        shelf = next((p for p in movement if 6812 <= p["frame"] <= 6816 and
                      (p["engine"], p["state"], p["y"], p["collision"]) == (8, 0, 112, 255)), None)
        observations.append(dict(trial=trial, first_positive=positive, floor=floor, shelf=shelf,
                                 edited_end=movement[LAST_EDIT - BRANCH], end=movement[-1]))

    changed = observations[1:]
    ranked = sorted(changed, key=lambda item: (item["end"]["x256"], item["end"]["separation"]),
                    reverse=True)
    held = [item for item in ranked if item["end"]["separation"] >= 132]
    passes = [item for item in held if item["end"]["x256"] >= TARGET_X and
              (item["end"]["speed"], item["end"]["engine"]) == (40, 8)]
    control = observations[0]
    earlier = [item for item in changed if item["first_positive"] is not None and
               item["first_positive"]["frame"] < control["first_positive"]["frame"]]
    right_pressed = [item for item in ranked if set(item["trial"].split("-")[1]) & {"r", "b"}]
    return dict(native_calibration=native_control(original, definition), archive_trace_sha256=archive_sha,
                pinned_hashes=json.loads((PINNED / "validation.json").read_text()), control=control,
                matched_control_frames=len(original), witness=witness,
                changed_count=len(changed), earlier_positive_count=len(earlier),
                floor_count=sum(item["floor"] is not None for item in changed),
                floor_frames=sorted({item["floor"]["frame"] for item in changed if item["floor"]}),
                shelf_count=sum(item["shelf"] is not None for item in changed),
                distinct_edited_poses=len({tuple(item["edited_end"].values()) for item in observations}),
                earliest_positive=min(earlier, key=lambda item: item["first_positive"]["frame"], default=None),
                rejoined=rejoined, right_pressed_count=len(right_pressed),
                smallest_right_loss_x256=control["edited_end"]["x256"] - max(
                    item["edited_end"]["x256"] for item in right_pressed),
                best_right_pressed=right_pressed[0], best_retained_separation=held[0] if held else None,
                qualifiers=passes)


def checked_witness(trial, expected):
    validation = json.loads((PINNED_CHECK / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    movie = NATIVE / "candidates" / (trial + ".fm2")
    trace = PINNED_CHECK / "trace.csv"
    assert validation["status"] == "complete"
    assert validation["hashes"]["movie"] == digest(movie) and validation["trace_sha256"] == digest(trace)
    assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert samples(rows(trace)) == expected
    return dict(trial=trial, movie_sha256=digest(movie), trace_sha256=digest(trace),
                matched_ram_frames=len(expected))


def verify_trial(original, definition, trial):
    expected = next(data for name, data in pinned_episodes(original, definition) if name == trial)
    movie = NATIVE / "candidates" / (trial + ".fm2")
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy")
    subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(PINNED_CHECK),
                    "--start", str(BRANCH), "--end", str(END)], cwd=ROOT, env=env, check=True)
    return checked_witness(trial, expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run", "pinned", "report", "verify"))
    parser.add_argument("trial", nargs="?")
    args = parser.parse_args()
    original, archive_sha = reference()
    definition = config()
    raw = json.dumps(definition, indent=2) + "\n"
    if (args.trial is not None) != (args.action == "verify"):
        parser.error("Pass the selected schedule only with verify.")
    if args.action == "check":
        with TemporaryDirectory(prefix="e279-steering-") as directory:
            path = Path(directory) / "search.json"
            path.write_text(raw)
            harness(path, "--check")
    elif args.action == "run":
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / "search.json"
        with path.open("x") as stream:
            stream.write(raw)
        harness(path, "--out", str(NATIVE))
    elif args.action == "pinned":
        run_pinned(original, definition)
    elif args.action == "report":
        print(json.dumps(report(original, archive_sha, definition), indent=2))
    else:
        print(json.dumps(verify_trial(original, definition, args.trial), indent=2))


if __name__ == "__main__":
    main()
