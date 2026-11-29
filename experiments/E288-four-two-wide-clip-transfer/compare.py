#!/usr/bin/env python3
"""Check retained 4-2 clip movies through the intended World 8 split."""

import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E288"
FIRST, LAST = 6843, 7940
SEEDS = {
    "remake": (ROOT / "local/experiments/E236/remake.fm2", LOCAL / "E237/fceux-source-001",
               "5f437dd1c008536c4d2ca2a1d1a6589851c9621706de9cadd51736a8407e3f29"),
    "parent": (ROOT / "experiments/E265-four-two-late-clip-steering/candidates/remake-wide-exit.fm2",
               LOCAL / "E265/remake/direct-input-0012",
               "d9ccb91f0e42b7aeccf2ab96b0958b7d8f18eabd893bfbb2934535f254b3dc41"),
    "wide": (ROOT / "experiments/E286-four-two-airborne-clip-recovery/candidates/wider-shelf-force.fm2",
             LOCAL / "E286/wide/direct-a01-6813-rr",
             "858009da56516f497f6eec3519ce610737a3d8c5cf7e7ebc36f083b4ddb89be0"),
}

sys.path.insert(0, str(ROOT / "experiments/E265-four-two-late-clip-steering"))
from steer import TOOLCHAIN, VERIFY, digest, pose, saved_samples


def changes(first, second):
    differences = []
    frame = 0
    for left, right in zip(first.read_bytes().splitlines(keepends=True),
                           second.read_bytes().splitlines(keepends=True), strict=True):
        frame += left.startswith(b"|")
        if left != right:
            assert left.startswith(b"|") and right.startswith(b"|")
            first_row, second_row = left.split(b"|"), right.split(b"|")
            assert len(first_row) == len(second_row) and first_row[1] == second_row[1] == b"0"
            assert first_row[3:] == second_row[3:]
            differences.append([frame, first_row[2].decode("ascii"), second_row[2].decode("ascii")])
    return differences


def check():
    roots = {}
    for name, (movie, archive, movie_hash) in SEEDS.items():
        assert digest(movie) == movie_hash
        samples, trace_hash = saved_samples(archive, movie_hash)
        roots[name] = (samples[FIRST], trace_hash)
    assert changes(SEEDS["remake"][0], SEEDS["parent"][0]) == [[6798, "R.....BA", "......BA"]]
    assert changes(SEEDS["parent"][0], SEEDS["wide"][0]) == [[6814, "......B.", "R.....B."]]
    return roots


def run(name):
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy")
    subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(SEEDS[name][0]),
                    "--out", str(OUT / name), "--start", str(FIRST), "--end", str(LAST)],
                   cwd=ROOT, env=env, check=True)


def samples(name, root):
    folder = OUT / name
    validation = json.loads((folder / "validation.json").read_text())
    trace = folder / "trace.csv"
    assert validation["status"] == "complete" and validation["trace_sha256"] == digest(trace)
    assert validation["hashes"]["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == TOOLCHAIN["fceux"]["binary_sha256"]
    assert validation["hashes"]["movie"] == SEEDS[name][2]
    with trace.open(newline="") as stream:
        data = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    assert list(data) == list(range(FIRST, LAST + 1))
    assert all(len(ram) == 2048 for ram in data.values())
    assert data[FIRST] == root
    return data, validation["trace_sha256"]


def game_state(ram):
    return tuple(ram[address] for address in (0x75F, 0x75C, 0x770, 0x772, 0xE, 0x74E, 0x750, 0x751))


def position(ram):
    return 256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256


def read_point(frame, ram):
    return dict(**pose(frame, ram), saved_scroll=int.from_bytes(ram[0x6FF:0x700], signed=True),
                world=ram[0x75F] + 1, level=ram[0x75C] + 1, area_type=ram[0x74E],
                destination=list(ram[0x750:0x752]), counter=ram[0x77F])


def summarize(name, data, trace_hash, anchor_hash, parent):
    source = next((frame for frame, ram in data.items()
                   if game_state(ram)[:6] == (3, 1, 1, 3, 3, 2)), None)
    warp_room = next((frame for frame, ram in data.items()
                      if game_state(ram) == (3, 1, 1, 3, 8, 1, 47, 0)), None)
    world_eight = next((frame for frame, ram in data.items()
                        if game_state(ram) == (7, 0, 1, 3, 3, 1, 48, 0)), None)
    playable = next((frame for frame, ram in data.items()
                     if game_state(ram) == (7, 0, 1, 3, 8, 1, 48, 0)), None)
    lead = position(data[FIRST]) - position(parent[FIRST])
    first_different_lead = next((frame for frame in range(FIRST + 1, 7162)
                                 if position(data[frame]) - position(parent[frame]) != lead), None)
    descent = {frame: ram for frame, ram in data.items()
               if source is not None and source <= frame <= source + 48 and ram[0xE] == 3}
    rewrite = next((frame for frame, ram in descent.items() if ram[0x750:0x752] != bytes((47, 0))), None)
    release = next((frame for frame, ram in data.items()
                    if source is not None and frame > source and ram[0xE] == 7), None)
    return dict(movie_sha256=SEEDS[name][2], trace_sha256=trace_hash, anchor_sha256=anchor_hash,
                source=read_point(source, data[source]) if source else None,
                descent_destinations=sorted({tuple(ram[0x750:0x752]) for ram in descent.values()}),
                first_rewrite=read_point(rewrite, data[rewrite]) if rewrite else None,
                first_room_appearance=read_point(release, data[release]) if release else None,
                warp_room=warp_room, world_eight_pipe=world_eight, playable_eight_one=playable,
                lead_over_wide_parent=lead, first_lead_change=first_different_lead,
                checkpoints=[read_point(frame, data[frame]) for frame in
                             (FIRST, 6903, 6982, 7069, 7151, 7152, 7159, 7160, 7161, LAST)])


def report(roots):
    observed = {name: samples(name, root) for name, (root, _) in roots.items()}
    result = {name: summarize(name, data, trace_hash, roots[name][1], observed["parent"][0])
              for name, (data, trace_hash) in observed.items()}
    control = result["remake"]
    assert (control["source"]["frame"], control["warp_room"],
            control["world_eight_pipe"], control["playable_eight_one"]) == (7161, 7236, 7711, 7933)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "play", "report"))
    parser.add_argument("--seed", choices=SEEDS)
    args = parser.parse_args()
    roots = check()
    if args.action == "check":
        print(json.dumps({name: pose(FIRST, ram) for name, (ram, _) in roots.items()}, indent=2))
    elif args.action == "play":
        if args.seed is None:
            parser.error("Select one movie.")
        run(args.seed)
    else:
        print(json.dumps(report(roots), indent=2))


if __name__ == "__main__":
    main()
