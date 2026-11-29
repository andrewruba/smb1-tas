#!/usr/bin/env python3
"""Run and reproduce the bounded first-clip comparison in stock SMB1."""

import argparse
import csv
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E308"
CLIP = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates"
ARCHIVE = ROOT / "local/experiments/E122"
WORKER = HERE / "search.lua"
VERIFY = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
LAST, WIDTH = 6843, 384
ACTIONS = sorted(sum(buttons) for buttons in product((0, 1), (0, 2), (0, 64), (0, 128)))
CASES = {
    "phase3": (6770, CLIP / "phase3-approach.fm2", ARCHIVE / "fceux-phase3-approach-001",
               "342e374c143dfa8c57dd7c23220b49261f54c5f84de87c5a64f53d03964cd50c"),
    "wider": (6772, CLIP / "wider-approach.fm2", ARCHIVE / "fceux-ranked-approach-001",
              "04c0675cf256eea27f2bae0f416cf8427ef5d6005ffbdfe5186c6653a8d103bd"),
}
TOOLCHAIN = json.loads((ROOT / "toolchain.json").read_text())
sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs import BUTTONS, edited_movie, lua_value, read_movie


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def archived(folder, movie):
    trace = folder / "trace.csv"
    receipt = json.loads((folder / "validation.json").read_text())
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == digest(trace)
    assert receipt["hashes"]["movie"] == digest(movie)
    assert receipt["hashes"]["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == TOOLCHAIN["fceux"]["binary_sha256"]
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}


def setup_case(case):
    first, movie, folder, checksum = case
    assert digest(movie) == checksum
    anchor = archived(folder, movie)
    anchor = {frame: anchor[frame] for frame in range(first, LAST + 1)}
    assert all(len(ram) == 2048 for ram in anchor.values())
    _, lines, indexes, inputs = read_movie(movie)
    assert all(row[0] == 0 for row in inputs[first:LAST])
    assert all(not (row[1] & (8 | 4)) for row in inputs[first:LAST])
    assert anchor[first][0x57] == 40 and anchor[first][0xCE] == 176
    return first, anchor, lines, indexes, inputs


def setup(name):
    return setup_case(CASES[name])


def run_case(folder, first, anchor, inputs):
    rom = ROOT / TOOLCHAIN["baseline"]["local_rom_path"]
    runner = ROOT / TOOLCHAIN["nesl"]["executable_path"]
    assert digest(rom) == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert digest(runner) == "efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71"
    folder.mkdir(parents=True)
    job = dict(rom=str(rom), out=str(folder), branch=first, last=LAST, width=WIDTH,
               expansion_limit=(LAST - first) * WIDTH * len(ACTIONS), actions=ACTIONS,
               inputs=inputs[:LAST], anchor={frame: value.hex() for frame, value in anchor.items()})
    config = folder / "job.lua"
    config.write_text("return " + lua_value(job) + "\n")
    with (folder / "runner.log").open("w") as log:
        subprocess.run([str(runner), str(WORKER)], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                       env=dict(os.environ, SMB1_CLIP_JOB=str(config)), check=True, timeout=420)


def search(name):
    first, anchor, _, _, inputs = setup(name)
    run_case(OUT / name, first, anchor, inputs)


def pose(row):
    keys = ("frame", "rank", "y", "speed", "vy", "state", "facing", "moving", "force", "timer", "camera", "separation")
    state = {key: int(row[key]) for key in keys}
    state["x"] = float(row["x"])
    assert int(state["x"]) - state["camera"] == state["separation"]
    return state


def qualifies(state):
    return state["x"] >= 564.125 and state["speed"] == 40 and state["separation"] >= 132


def inspect_case(folder, movie_hash, first, anchor):
    expanded, restored = map(int, (folder / "complete.txt").read_text().split())
    layers = rows(folder / "layers.csv")
    assert restored == LAST - first and expanded <= restored * WIDTH * len(ACTIONS)
    assert [int(layer["frame"]) for layer in layers] == list(range(first + 1, LAST + 1))
    assert expanded == int(layers[-1]["expanded"])
    assert all(int(layer["protected"]) == 1 and int(layer["retained"]) <= WIDTH for layer in layers)
    checkpoints = (6786, 6789, 6796, 6814, LAST)
    all_paths = {frame: [] for frame in checkpoints}
    for row in rows(folder / "paths.csv"):
        state = pose(row)
        all_paths[state["frame"]].append((state, row))
    for frame in checkpoints:
        assert all_paths[frame][0][1]["ram_hex"] == anchor[frame].hex()

    actual = all_paths[LAST]
    hold = [item for item in actual if item[0]["separation"] >= 132 and item[0]["speed"] == 40]
    ground = [item for item in all_paths[6796] if (item[0]["y"], item[0]["state"]) == (128, 0)
              and item[0]["camera"] <= 362]
    upper = [item for item in all_paths[6814] if (item[0]["y"], item[0]["state"]) == (112, 0)
             and item[0]["separation"] >= 132]
    key = lambda item: (item[0]["x"], item[0]["speed"], item[0]["separation"], -item[0]["rank"])
    strongest = dict(overall=max(actual, key=key), hold=max(hold, key=key, default=None),
                     floor=max(ground, key=key, default=None), shelf=max(upper, key=key, default=None))
    result = dict(movie_sha256=movie_hash, root_sha256=sha256(anchor[first]).hexdigest(),
                  restored_updates=restored, pinned_control_frames=len(anchor), expansions=expanded,
                  finalists=len(actual), full_speed_with_separation=len(hold),
                  qualified=sum(qualifies(state) for state, _ in actual),
                  controls={frame: all_paths[frame][0][0] for frame in checkpoints},
                  strongest={label: item[0] if item else None for label, item in strongest.items()},
                  output_hashes={label: digest(folder / label) for label in ("paths.csv", "layers.csv")})
    return result, strongest


def inspect(name):
    first, anchor, _, _, _ = setup(name)
    return inspect_case(OUT / name, CASES[name][3], first, anchor)


def candidate_bytes(first, lines, indexes, row):
    masks = bytes.fromhex(row["masks_hex"])
    assert len(masks) == int(row["frame"]) - first and all(mask in ACTIONS for mask in masks)
    edits = [dict(frame=frame, length=1, buttons="".join(button if mask & (128 >> index) else "."
                                                         for index, button in enumerate(BUTTONS)))
             for frame, mask in enumerate(masks, first + 1)]
    data = edited_movie(lines, indexes, {"edits": edits})
    changed = data.splitlines(keepends=True)
    lo, hi = indexes[first], indexes[int(row["frame"]) - 1] + 1
    assert changed[:lo] == lines[:lo] and changed[hi:] == lines[hi:]
    for prior, current in zip(lines[lo:hi], changed[lo:hi], strict=True):
        a, b = prior.split(b"|"), current.split(b"|")
        assert a[:2] == b[:2] and a[3:] == b[3:]
    return data


def export(name, label, row):
    first, _, lines, indexes, _ = setup(name)
    data = candidate_bytes(first, lines, indexes, row)
    path = OUT / f"{name}-{label}.fm2"
    if path.exists():
        assert path.read_bytes() == data
    else:
        path.write_bytes(data)
    return path


def verify(name, label):
    _, strongest = inspect(name)
    state, row = strongest[label]
    assert state["rank"] != 1, "The uncropped movie is already a pinned comparison"
    movie = export(name, label, row)
    receipt = OUT / f"pin-{name}-{label}"
    first = CASES[name][0]
    subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(receipt),
                    "--start", str(first), "--end", str(LAST)], cwd=ROOT,
                   env=dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy"), check=True)


def report():
    result = {}
    for name in CASES:
        case, strongest = inspect(name)
        pins = {}
        for label, item in strongest.items():
            receipt = OUT / f"pin-{name}-{label}"
            if item is None or not receipt.is_dir():
                continue
            state, row = item
            movie = export(name, label, row)
            trace = archived(receipt, movie)
            assert trace[state["frame"]].hex() == row["ram_hex"]
            assert trace[CASES[name][0]] == setup(name)[1][CASES[name][0]]
            pins[label] = dict(movie_sha256=digest(movie), trace_sha256=digest(receipt / "trace.csv"),
                               matched_frame=state["frame"])
        case["original_start_pins"] = pins
        result[name] = case
    print(json.dumps(dict(worker_sha256=digest(WORKER), cases=result), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "run", "verify", "report"))
    parser.add_argument("name", nargs="?", choices=CASES)
    parser.add_argument("label", nargs="?", choices=("overall", "hold", "floor", "shelf"))
    args = parser.parse_args()
    if args.stage == "check":
        for label in CASES:
            first, anchor, *_ = setup(label)
            print(f"{label} matches the pinned input and has {len(anchor)} saved RAM states, starting on {first}.")
    elif args.stage == "report":
        report()
    elif args.stage == "run" and args.name:
        search(args.name)
    elif args.stage == "verify" and args.name and args.label:
        verify(args.name, args.label)
    else:
        parser.error("Supply a case for a run and a checkpoint label for verification")
