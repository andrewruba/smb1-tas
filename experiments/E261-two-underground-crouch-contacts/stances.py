#!/usr/bin/env python3
"""Observe matched stock NES crouching and standing controller inputs."""

import argparse
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E261"
OBSERVER = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
sys.path.insert(0, str(ROOT / "experiments/E182-public-warps-comparison"))
from prepare import adapt


SOURCES = {
    "no-left": ("6899S", "79ecd59bfdd625ed684277b0b00f0c5f7b29a291d9b9694f9fc54b1e35c365e2",
                "4bd2334d5601b3ce8732889f87dfce63a6c9ba44585ee0cd683de4ae8d8ed241",
                "no-left-control-001", 3943, 4350, b"R......A"),
    "minimum-presses": ("6785M", "1f1d1b7eb28a3b6140f420b08bc22a3b8eb32817bc772bc52e0d19f9d9768688",
                        "3d2310d81e3a2a14c3135df940749f1cef4d657762084f0dbd6b68513e866811",
                        "minimum-presses-control-002", 9391, 9670, b"..D...BA"),
}
VARIANTS = {"no-left-standing": ("no-left", b".......A"),
            "no-left-crouched": ("no-left", b"..D....A"),
            "minimum-presses-standing": ("minimum-presses", b"......BA")}


def digest(data):
    return sha256(data).hexdigest()


def original(name):
    archive_id, archive_sha, movie_sha, *_ = SOURCES[name]
    archive = OUT / f"{archive_id}.download"
    assert digest(archive.read_bytes()) == archive_sha
    with ZipFile(archive) as compressed:
        members = compressed.namelist()
        assert len(members) == 1 and members[0].endswith(".fm2")
        data = compressed.read(members[0])
    assert digest(data) == movie_sha
    assert b"romChecksum base64:jjYwGG411HcjG/j9UOVM3Q==" in data.splitlines()
    assert not any(line.startswith(b"savestate ") for line in data.splitlines())
    return adapt(data, 20895) if name == "minimum-presses" else data


def variant(label):
    name, replacement = VARIANTS[label]
    _, _, _, _, frame, _, expected = SOURCES[name]
    data = original(name)
    lines = data.splitlines(keepends=True)
    indices = [i for i, line in enumerate(lines) if line.startswith(b"|")]
    index = indices[frame - 1]
    fields = lines[index].split(b"|")
    assert fields[1] == b"0" and fields[2] == expected and fields[3] in (b"", b"........")
    fields[2] = replacement
    lines[index] = b"|".join(fields)
    result = b"".join(lines)
    assert len(result) == len(data) and result != data
    return result


def run(label):
    name, _ = VARIANTS[label]
    _, _, _, _, frame, end, _ = SOURCES[name]
    movie = OUT / f"{label}.fm2"
    with movie.open("xb") as stream:
        stream.write(variant(label))
    for attempt, platform in enumerate(("offscreen", "minimal"), 1):
        folder = OUT / f"{label}-{attempt:03d}"
        env = dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy")
        result = subprocess.run([sys.executable, "-B", str(OBSERVER), "--movie", str(movie), "--out", str(folder),
                                 "--start", str(frame - 1), "--end", str(end)], cwd=ROOT, env=env)
        if result.returncode == 0:
            return
    raise RuntimeError(f"Both pinned observations failed for {label}")


def observe(folder, data):
    receipt = json.loads((folder / "validation.json").read_text())
    trace = folder / "trace.csv"
    pins = json.loads((ROOT / "toolchain.json").read_text())
    assert receipt["status"] == "complete" and receipt["hashes"]["movie"] == digest(data)
    assert receipt["hashes"]["emulator"] == pins["fceux"]["binary_sha256"]
    assert receipt["hashes"]["rom"] == pins["baseline"]["rom_file_sha256"]
    assert receipt["trace_sha256"] == digest(trace.read_bytes())
    with trace.open() as stream:
        frames = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    assert list(frames) == list(range(receipt["start_frame"], receipt["end_frame"] + 1))
    return frames, receipt["trace_sha256"]


def signed(byte):
    return (byte + 128) % 256 - 128


def describe(frame, ram):
    return dict(frame=frame, x=ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256, y=ram[0xCE],
                camera=ram[0x71A] * 256 + ram[0x71C], speed=signed(ram[0x57]), rise=signed(ram[0x9F]),
                cache=ram[0x700], crouch=ram[0x714], size=ram[0x754], world=ram[0x75F],
                level=ram[0x75C], mode=ram[0x770], task=ram[0x772], state=ram[0x1D], engine=ram[0x0E],
                pointer=ram[0x750], timer=ram[0x785])


def summarize(name, frames, checksum):
    _, _, _, _, change, end, _ = SOURCES[name]
    points = [describe(frame, frames[frame]) for frame in range(change - 1, end + 1)]
    first = lambda test: next((point for point in points if test(point)), None)
    nearby = [point for point in points if point["frame"] <= change + (6 if name == "no-left" else 28)]
    source_world, next_world = (0, 4) if name == "no-left" else (3, 7)
    return dict(trace_sha256=checksum, nearby=nearby,
                first_clear=first(lambda p: p["world"] == 0 and p["engine"] == 8 and p["x"] >= 2688)
                if name == "no-left" else None,
                first_full_speed=first(lambda p: abs(p["speed"]) >= 40 and p["engine"] == 8
                                       and p["world"] == source_world),
                pipe=first(lambda p: p["engine"] == 3),
                next_playable=first(lambda p: (p["world"], p["level"], p["mode"], p["task"], p["engine"]) ==
                                    (next_world, 0, 1, 3, 8)))


def collect():
    groups, archives = {}, {}
    for name, (_, _, _, folder, _, _, _) in SOURCES.items():
        data = original(name)
        frames, checksum = observe(OUT / folder, data)
        archives[name] = frames
        groups[name] = dict(source_sha256=digest(data), control=summarize(name, frames, checksum), variants={})
    for label, (name, _) in VARIANTS.items():
        attempts = sorted(OUT.glob(f"{label}-[0-9][0-9][0-9]"))
        folder = next(folder for folder in attempts
                      if json.loads((folder / "validation.json").read_text())["status"] == "complete")
        expected = variant(label)
        assert (OUT / f"{label}.fm2").read_bytes() == expected
        frames, checksum = observe(folder, expected)
        first = next(iter(frames))
        assert frames[first] == archives[name][first]
        groups[name]["variants"][label] = dict(movie_sha256=digest(expected), **summarize(name, frames, checksum))
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "check", "play", "report"))
    parser.add_argument("--variant", choices=VARIANTS)
    args = parser.parse_args()
    if args.stage == "prepare":
        for name, file in (("no-left", "no-left.original.fm2"), ("minimum-presses", "minimum-presses.fm2")):
            path = OUT / file
            data = original(name)
            if path.exists():
                assert path.read_bytes() == data
            else:
                path.write_bytes(data)
    elif args.stage == "check":
        for label in VARIANTS:
            print(label, digest(variant(label)))
    elif args.stage == "play":
        if args.variant is None:
            parser.error("play requires --variant")
        run(args.variant)
    else:
        print(json.dumps(collect(), indent=2))


if __name__ == "__main__":
    main()
