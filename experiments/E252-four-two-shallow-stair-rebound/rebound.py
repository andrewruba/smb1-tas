#!/usr/bin/env python3
"""Search SMB1 controller inputs around two measured 4-2 stair poses."""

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
OUT = ROOT / "local/experiments/E252"
MOVIE = ROOT / "experiments/E113-four-two-shallow-stair-apex/candidates/shallow-stair-contact.fm2"
ARCHIVE = ROOT / "local/experiments/E113/fceux-contact-001"
WORKER = ROOT / "experiments/E099-one-two-wall-contact-search/search.lua"
VERIFY = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
MOVIE_HASH = "743a957faeb770274b93ba35e29fca200589e6e97ceb3beb5927386dedac05c2"
TRACE_HASH = "55d7b383da37caa14dde5b2bcc4a985e5213e41a73a1454e1f1d9a6312a76914"
WORKER_HASH = "773451cff0e1c5d8c86929cac0f9b79c864e2dc7a5d004b733a3808d4810e405"
WIDTH, LENGTH = 256, 50
SEEDS = {
    "descent": (7554, "478f872d1d4b824bc019d84800393ffff9515f8df53a05e25dc90e08dc94ebee"),
    "ground": (7560, "49b033a99592c1c9034e50439ff18335c924f41abed0ee9048535bd624e84d89"),
}
ACTIONS = sorted(sum(bits) for bits in product((0, 128), (0, 64), (0, 2), (0, 1)))
sys.path.insert(0, str(ROOT / "scripts"))
import try_inputs as harness


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline="") as source:
        yield from csv.DictReader(source)


def trace(folder, expected_movie):
    report = json.loads((folder / "validation.json").read_text())
    run_trace = folder / "trace.csv"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == digest(run_trace)
    assert report["hashes"]["movie"] == expected_movie
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(run_trace)}


def point(ram):
    return dict(x=ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256, y=ram[0xCE], state=ram[0x1D],
                speed=(ram[0x57] + 128) % 256 - 128, cache=ram[0x700], facing=ram[0x33], moving=ram[0x45],
                timer=ram[0x785], sides=ram[0x490], camera=ram[0x71A] * 256 + ram[0x71C],
                warp=ram[0x6D6])


def check():
    assert digest(MOVIE) == MOVIE_HASH and digest(WORKER) == WORKER_HASH
    assert digest(ARCHIVE / "trace.csv") == TRACE_HASH
    states = trace(ARCHIVE, MOVIE_HASH)
    for frame, expected in SEEDS.values():
        assert sha256(states[frame]).hexdigest() == expected
    return states


def run(label):
    branch, _ = SEEDS[label]
    last = branch + LENGTH
    _, _, _, inputs = harness.read_movie(MOVIE)
    assert all(command == 0 and pad in ACTIONS for command, pad, _ in inputs[branch:last])
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / runtime["baseline"]["local_rom_path"]
    runner = ROOT / runtime["nesl"]["executable_path"]
    assert digest(rom) == runtime["baseline"]["rom_file_sha256"]
    assert digest(runner) == "efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71"
    folder = OUT / label
    folder.mkdir(parents=True)
    job = dict(rom=str(rom), out=str(folder), inputs=inputs, branch=branch, last=last, tail=last,
               width=WIDTH, actions=ACTIONS, expansion_limit=LENGTH * WIDTH * len(ACTIONS), target_chamber=1)
    config = folder / "job.lua"
    config.write_text("return " + harness.lua_value(job) + "\n")
    with (folder / "run.log").open("w") as log:
        subprocess.run([str(runner), str(WORKER)], cwd=ROOT, env=dict(os.environ, E099_INPUT_JOB=str(config)),
                       stdout=log, stderr=subprocess.STDOUT, timeout=420, check=True)
    advances, controls = map(int, (folder / "complete.txt").read_text().split())
    assert advances <= job["expansion_limit"] and controls == LENGTH
    print(f"{label} completed {advances} advances", flush=True)


def leaders(folder):
    candidates = list(rows(folder / "paths.csv"))
    result = {}
    for kind in ("depth", "top", "chamber"):
        selected = [row for row in candidates if row["kind"] == kind]
        if not selected:
            continue
        if kind == "chamber":
            key = lambda row: (int(row["frame"]), -float(row["x"]), int(row["rank"]))
        else:
            key = lambda row: (-float(row["x"]), int(row["frame"]), int(row["rank"]))
        result[kind] = min(selected, key=key)
    return result


def export(row, branch):
    _, lines, indices, _ = harness.read_movie(MOVIE)
    masks = bytes.fromhex(row["masks_hex"])
    assert len(masks) == int(row["frame"]) - branch and all(mask in ACTIONS for mask in masks)
    edits = [dict(frame=frame, length=1, buttons="".join(
        button if mask & (1 << (7 - i)) else "." for i, button in enumerate(harness.BUTTONS)))
        for frame, mask in enumerate(masks, branch + 1)]
    return harness.edited_movie(lines, indices, dict(edits=edits))


def verify(label, row, *, replay):
    branch, expected = SEEDS[label]
    frame = int(row["frame"])
    name = f"{label}-{row['kind']}"
    movie = OUT / f"{name}.fm2"
    folder = OUT / f"{name}-fceux"
    if replay and not folder.exists():
        movie.write_bytes(export(row, branch))
        subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                        "--start", str(branch), "--end", str(frame + 2)], cwd=ROOT, check=True)
    movie_hash = digest(movie)
    assert movie.read_bytes() == export(row, branch)
    retained = HERE / "candidates" / movie.name
    if retained.exists():
        assert digest(retained) == movie_hash
    captured = trace(folder, movie_hash)
    assert sha256(captured[branch]).hexdigest() == expected
    actual = point(captured[frame])
    assert all(actual[key] == float(row[key]) for key in ("x", "y", "speed", "state", "timer", "camera"))
    return dict(frame=frame, **actual, movie_sha256=movie_hash, trace_sha256=digest(folder / "trace.csv"),
                controller_masks=row["masks_hex"])


def report(label, states, *, replay):
    branch, root_hash = SEEDS[label]
    folder = OUT / label
    selected = leaders(folder)
    layers = list(rows(folder / "layers.csv"))
    advances, controls = map(int, (folder / "complete.txt").read_text().split())
    assert len(layers) == controls == LENGTH and int(layers[-1]["expanded"]) == advances
    assert all(int(row["protected"]) == 1 for row in layers)
    shots = {kind: verify(label, row, replay=replay) for kind, row in selected.items()}
    return dict(branch=branch, starting_ram_sha256=root_hash, starting_pose=point(states[branch]), advances=advances,
                restored_frames=controls, largest_layer=max(int(row["retained"]) for row in layers),
                chamber_states=sum(int(row["chamber_states"]) for row in layers),
                layers_sha256=digest(folder / "layers.csv"), paths_sha256=digest(folder / "paths.csv"), pinned=shots)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run", "verify", "report"))
    args = parser.parse_args()
    states = check()
    if args.action == "check":
        print("Checked both archived branch states and the exact controller movie.")
    elif args.action == "run":
        for label in SEEDS:
            run(label)
    else:
        result = {label: report(label, states, replay=args.action == "verify") for label in SEEDS}
        if args.action == "report":
            print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
