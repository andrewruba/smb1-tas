#!/usr/bin/env python3
"""Measure the original-start NES movies in the authors' submission archive."""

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
OUT = ROOT / "local/experiments/E226"
RELEASE_HASH = "9c056243e94a8de42e153ed58bd48107455510e29611e766dea24cffa1cee71b"
DONORS = {
    "outtake": ("SMB-Release/Outtakes/SMBwarpless-1-1-fastest.fm2",
                "736ccb26acbd48b6c0a058ddd0929e7241efd54424bfdc4ecaa1b0847645b724", 1037),
    "release": ("smbwarpless-adelikat,andrewg,klmz.fm2",
                "40a3de4ea65309c07639dab4c0c1d274b88800ce0d51a32b4e99ae1b8c670774", 67580),
}
BASELINE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
FLAG = ROOT / "experiments/E167-one-one-early-stair-input-screen/candidates/closest-contact.fm2"
MOVIES = {"baseline": BASELINE, **{name: OUT / f"{name}.fm2" for name in DONORS}}
FIRST = 188
LAST = {"baseline": 2510, "release": 2510, "outtake": 1100}
SURFACE_MOVEMENT = (0x006D, 0x0086, 0x0400, 0x0057, 0x0705, 0x00B5, 0x00CE, 0x0416,
                    0x001D, 0x009F, 0x0433, 0x0700, 0x0703, 0x0033, 0x0045, 0x0783,
                    0x0490, 0x0785, 0x000D)


def read_movie(raw):
    lines = raw.splitlines()
    first = next(i for i, line in enumerate(lines) if line.startswith(b"|"))
    header, rows = lines[:first], lines[first:]
    assert b"version 3" == header[0]
    assert not any(line.startswith(b"savestate ") for line in header)
    assert b"romChecksum base64:jjYwGG411HcjG/j9UOVM3Q==" in header
    assert all(line.startswith(b"|") for line in rows)
    return header, rows


def prepare(archive):
    assert sha256(archive.read_bytes()).hexdigest() == RELEASE_HASH
    OUT.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive) as release:
        for name, (member, checksum, count) in DONORS.items():
            raw = release.read(member)
            assert sha256(raw).hexdigest() == checksum
            assert len(read_movie(raw)[1]) == count
            MOVIES[name].write_bytes(raw)


def replay(name, movie, last):
    subprocess.run(
        [sys.executable, str(ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"),
         "--movie", str(movie), "--out", str(OUT / name),
         "--start", str(FIRST), "--end", str(last)],
        cwd=ROOT, env={**os.environ, "QT_QPA_PLATFORM": "minimal", "SDL_VIDEODRIVER": "dummy"},
        check=True,
    )


def read_trace(name, movie):
    path = OUT / name / "trace.csv"
    record = json.loads((path.parent / "validation.json").read_text())
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert record["status"] == "complete"
    assert record["hashes"]["movie"] == sha256(movie.read_bytes()).hexdigest()
    assert record["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert record["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert record["trace_sha256"] == sha256(path.read_bytes()).hexdigest()
    with path.open(newline="") as stream:
        rows = [(int(row["frame"]), bytes.fromhex(row["ram_hex"])) for row in csv.DictReader(stream)]
    assert [frame for frame, _ in rows] == list(range(record["start_frame"], record["end_frame"] + 1))
    return rows, record


def match(ram, *, level=0, kind, pointer, entrance=0, engine=8):
    return (ram[0x075F], ram[0x075C], ram[0x0770], ram[0x0772], ram[0x074E],
            ram[0x0750], ram[0x0751], ram[0x000E]) == (0, level, 1, 3, kind, pointer, entrance, engine)


def first(rows, predicate, after=0):
    return next(((frame, ram) for frame, ram in rows if frame > after and predicate(ram)), (None, None))


def pose(ram):
    return dict(x=256 * ram[0x006D] + ram[0x0086] + ram[0x0400] / 256, y=ram[0x00CE],
                speed=int.from_bytes(ram[0x0057:0x0058], signed=True), force=ram[0x0705],
                engine=ram[0x000E], state=ram[0x001D])


def checkpoints(rows):
    ready, _ = first(rows, lambda ram: match(ram, kind=1, pointer=194))
    pipe, _ = first(rows, lambda ram: match(ram, kind=2, pointer=165, entrance=10, engine=2))
    surface, surface_ram = (first(rows, lambda ram: match(ram, kind=1, pointer=194), after=pipe)
                            if pipe is not None else (None, None))
    grab, _ = first(rows, lambda ram: match(ram, kind=1, pointer=194, engine=5) and ram[0x1D] == 3)
    castle, _ = first(rows, lambda ram: match(ram, kind=1, pointer=194, engine=5) and ram[0x746] == 2)
    timer, _ = first(rows, lambda ram: match(ram, kind=1, pointer=194, engine=5)
                     and (ram[0x746], ram[0x796]) == (4, 6))
    playable, _ = first(rows, lambda ram: match(ram, level=1, kind=2, pointer=192) and ram[0x6D] == 0)
    by_frame = dict(rows)
    return dict(ready=ready, side_pipe=pipe, surface=surface,
                surface_pose=pose(surface_ram) if surface_ram else None,
                surface_movement=bytes(surface_ram[a] for a in SURFACE_MOVEMENT).hex() if surface_ram else None,
                at_1086=pose(by_frame[1086]), direct_grab=grab, castle=castle, timer=timer, playable=playable,
                elapsed_to_playable=playable - ready if playable is not None and ready is not None else None)


def carry(baseline, outtake):
    surface = outtake["surface"]
    if surface is None or surface > baseline["surface"]:
        return {}
    if surface == baseline["surface"] and outtake["surface_movement"] == baseline["surface_movement"]:
        return {}
    header, prefix = read_movie(MOVIES["outtake"].read_bytes())
    assert len(prefix) <= surface
    prefix += [b"|0|........|........||"] * (surface - len(prefix))
    movies = {}
    for source, parent in (("stock", BASELINE), ("early-stair", FLAG)):
        _, suffix = read_movie(parent.read_bytes())
        movie = OUT / f"carry-{source}.fm2"
        movie.write_bytes(b"\n".join(header + prefix + suffix[baseline["surface"]:]) + b"\n")
        movies[f"carry-{source}"] = movie
    return movies


def catalog(name, movie):
    rows, record = read_trace(name, movie)
    return dict(movie_sha256=record["hashes"]["movie"], trace_sha256=record["trace_sha256"],
                **checkpoints(rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "replay", "catalog"))
    parser.add_argument("archive", nargs="?", type=Path)
    args = parser.parse_args()
    if args.action == "prepare":
        if args.archive is None:
            parser.error("prepare requires the release ZIP")
        prepare(args.archive)
        return
    if args.action == "replay":
        for name, movie in MOVIES.items():
            replay(name, movie, LAST[name])
    data = {name: catalog(name, movie) for name, movie in MOVIES.items()}
    baseline = data["baseline"]
    assert (baseline["ready"], baseline["side_pipe"], baseline["surface"], baseline["timer"],
            baseline["playable"]) == (196, 766, 1048, 1817, 2486)
    for name, movie in carry(data["baseline"], data["outtake"]).items():
        if args.action == "replay":
            replay(name, movie, 2510)
        data[name] = catalog(name, movie)
    print(json.dumps(dict(archive_sha256=RELEASE_HASH, replays=data), indent=2))


if __name__ == "__main__":
    main()
