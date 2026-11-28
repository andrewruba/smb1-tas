#!/usr/bin/env python3
"""Observe the 8-4 rooms of two unchanged TASVideos controller movies."""

import argparse
import csv
from hashlib import file_digest, sha256
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E240"
SOURCES = json.loads((HERE / "sources.json").read_text())
WINDOW, TAIL = 3500, 1100
DRIVER = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
WORKER = ROOT / "experiments/E028-transition-discovery/replay.lua"


def load(path):
    return json.loads(path.read_text())


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def window(case):
    count = SOURCES[case]["rows"]
    return count - WINDOW + 1, count + TAIL


def checked(case):
    source = SOURCES[case]
    path = ROOT / source["archive"]
    assert digest(path) == source["archive_sha256"]
    with ZipFile(path) as archive:
        assert archive.namelist() == [source["member"]] and archive.testzip() is None
        data = archive.read(source["member"])
    assert sha256(data).hexdigest() == source["movie_sha256"]
    lines = data.splitlines()
    assert lines[0] == b"version 3" and not any(line.startswith(b"savestate ") for line in lines)
    assert {b"palFlag 0", b"FDS 0", b"port0 1", b"port1 1", b"port2 0", b"NewPPU 0",
            b"romChecksum base64:jjYwGG411HcjG/j9UOVM3Q=="} <= set(lines)
    pads = [line.split(b"|") for line in lines if line.startswith(b"|")]
    assert len(pads) == source["rows"]
    assert all(len(row[2]) == len(row[3]) == 8 for row in pads)
    assert [[frame, int(row[1])] for frame, row in enumerate(pads, 1) if row[1] != b"0"] == source["commands"]
    return data, pads


def play(case):
    data, _ = checked(case)
    movie = OUT / "source" / f"{case}.fm2"
    if movie.exists():
        assert movie.read_bytes() == data
    else:
        with movie.open("xb") as stream:
            stream.write(data)
    first, last = window(case)
    subprocess.run([sys.executable, "-B", str(DRIVER), "--movie", str(movie),
                    "--out", str(OUT / f"{case}-001"), "--start", str(first), "--end", str(last)],
                   cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "play"))
    parser.add_argument("case", nargs="?", choices=tuple(SOURCES))
    args = parser.parse_args()
    if (args.case is not None) != (args.action == "play"):
        parser.error("play requires a movie, while check verifies both")
    if args.action == "play":
        play(args.case)
        return
    runtime = load(ROOT / "toolchain.json")
    assert digest(ROOT / runtime["baseline"]["local_rom_path"]) == runtime["baseline"]["rom_file_sha256"]
    assert digest(Path(runtime["fceux"]["binary_path"])) == runtime["fceux"]["binary_sha256"]
    for name in SOURCES:
        _, pads = checked(name)
        print(name, len(pads), *window(name), "no gameplay")


if __name__ == "__main__":
    main()
