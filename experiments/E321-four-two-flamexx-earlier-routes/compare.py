#!/usr/bin/env python3
"""Measure earlier public stock NES 4-2 controller movies."""

import argparse
import csv
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local"
OUT = LOCAL / "experiments/E321"
sys.path.insert(0, str(ROOT / "experiments/E182-public-warps-comparison"))
from prepare import adapt


DONORS = {
    "first": ("638629760429116761", 17938, 8150, "32cbfc98c4ee5ba64aac9087239a5da07ec898c773d0c38d4a73c0e42fa82363"),
    "second": ("638633158955810547", 18544, 8150, "b71335e9806fc0865e33c46472e79e707b74592d217973834aa5105ba0f62306"),
    "playaround": ("638785291617034370", 10650, 9500, "ac4dff4e4d7f69b6f19377195776ebfe5346e7368e1aeff4b6037ce7074d2132"),
}
REMAKE = ROOT / "experiments/E311-four-two-native-remake-start/candidates/remake-from-r000.fm2"
REMAKE_ARCHIVE = LOCAL / "experiments/E311/fceux-transfer-001"
MILESTONES = {
    (8, 3, 1, 2, 65, 6): "playable_4_2",
    (3, 3, 1, 2, 47, 0): "source_pipe",
    (8, 3, 1, 1, 47, 0): "warp_room",
    (3, 7, 0, 1, 48, 0): "world_8_pipe",
    (8, 7, 0, 1, 48, 0): "playable_8_1",
}
CHECKPOINTS = (6843, 6982, 7142, 7152)
ALIGNED_START = 6584


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def prepare(name):
    entry, rows, _, checksum = DONORS[name]
    data = (LOCAL / f"reference/flamexx-{entry}.download").read_bytes()
    if data.startswith(b"\x1f\x8b"):
        data = gzip.decompress(data)
    assert sha256(data).hexdigest() == checksum
    target = OUT / f"{name}.fm2"
    adapted = adapt(data, rows)
    before = [line.split(b"|")[1:3] for line in data.splitlines() if line.startswith(b"|")]
    after = [line.split(b"|")[1:4] for line in adapted.splitlines() if line.startswith(b"|")]
    assert len(before) == len(after) == rows
    assert all(a == b[:2] and b[2] == b"........" for a, b in zip(before, after))
    OUT.mkdir(parents=True, exist_ok=True)
    if target.exists():
        assert target.read_bytes() == adapted
    else:
        target.write_bytes(adapted)
    return target


def run(name, movie):
    folder = OUT / f"{name}-001"
    assert not folder.exists()
    worker = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
    env = os.environ | {"QT_QPA_PLATFORM": "offscreen", "SDL_VIDEODRIVER": "dummy"}
    return subprocess.run([sys.executable, "-B", str(worker), "--movie", str(movie),
                           "--out", str(folder), "--start", "6450", "--end", str(DONORS[name][2])],
                          cwd=ROOT, env=env, check=True)


def archive(movie, folder):
    receipt = json.loads((folder / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    path = folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == digest(path)
    assert receipt["hashes"]["movie"] == digest(movie)
    assert receipt["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    with path.open(newline="") as stream:
        states = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    assert list(states) == list(range(receipt["start_frame"], receipt["end_frame"]+1))
    return states, receipt["trace_sha256"]


def position(frame, ram):
    x = 256*ram[0x6D]+ram[0x86]+ram[0x400]/256
    camera = 256*ram[0x71A]+ram[0x71C]
    speed = int.from_bytes(ram[0x57:0x58], signed=True)
    return dict(frame=frame, x=x, camera=camera, separation=int(x)-camera, speed=speed,
                force=ram[0x705], y=ram[0xCE], facing=ram[0x33], state=ram[0x1D],
                destination=list(ram[0x750:0x752]), side_timer=ram[0x785], saved_scroll=ram[0x6FF])


def summarize(states, trace_hash, movie):
    points, entries = {}, []
    for frame, ram in states.items():
        prior = states.get(frame-1)
        if (ram[0x770], ram[0x772]) != (1, 3):
            continue
        shape = tuple(ram[a] for a in (0x0E, 0x75F, 0x75C, 0x74E, 0x750, 0x751))
        if shape in MILESTONES and (prior is None or prior[0x0E] == (7 if ram[0x0E] == 8 else 8)):
            points.setdefault(MILESTONES[shape], position(frame, ram))
        if prior is not None and shape[:4] == (3, 3, 1, 2) and prior[0x0E] == 8:
            entries.append(position(frame, ram))
    start = points.get("playable_4_2", {}).get("frame")
    aligned = {}
    if start is not None:
        aligned = {f: position(f+start-ALIGNED_START, states[f+start-ALIGNED_START])
                   for f in CHECKPOINTS if f+start-ALIGNED_START in states}
    elapsed = {} if start is None else {key: point["frame"]-start for key, point in points.items()}
    return dict(movie_sha256=digest(movie), trace_sha256=trace_hash, observed_through=max(states),
                milestones=points, elapsed_from_4_2=elapsed, source_entries=entries, aligned=aligned)


def report():
    anchor_data, anchor_hash = archive(REMAKE, REMAKE_ARCHIVE)
    anchor = summarize(anchor_data, anchor_hash, REMAKE)
    assert [p["frame"] for p in anchor["milestones"].values()] == [6584, 7161, 7236, 7711, 7933]
    comparisons = {}
    for name, (public_id, rows, end, source_sha) in DONORS.items():
        movie = prepare(name)
        states, trace_hash = archive(movie, OUT / f"{name}-001")
        assert max(states) == end
        case = summarize(states, trace_hash, movie)
        delta = {f: {"x": pos["x"]-anchor["aligned"][f]["x"],
                     "separation": pos["separation"]-anchor["aligned"][f]["separation"]}
                 for f, pos in case["aligned"].items()}
        comparisons[name] = dict(public_id=public_id, rows=rows, raw_sha256=source_sha, **case,
                                 aligned_delta_from_remake=delta)
    return dict(remake=anchor, comparisons=comparisons)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "run", "report"))
    parser.add_argument("--name", choices=DONORS)
    args = parser.parse_args()
    if args.stage == "report":
        print(json.dumps(report(), indent=2))
        return
    for name in ([args.name] if args.name else DONORS):
        movie = prepare(name)
        print(name, digest(movie), flush=True)
        if args.stage == "run":
            run(name, movie)


if __name__ == "__main__":
    main()
