#!/usr/bin/env python3
"""Verify one reciprocal steering pair on the recorded 4-2 remainder phase."""

import argparse
from hashlib import sha256
import json
import subprocess
import sys

from fallback import VERIFY
from remainder import (CHECKPOINT, OUT, ROOT, SUPPORT, TARGET, camera, course, digest,
                       h, movement, movie_and_archive, pinned, position, rows, search)


SOURCE = OUT / "fallback-force-208.fm2"
PARENT_HASH = "6e72d216cf8d86347139b35ee0b0bb20e00159084612fc3e4238306b6bfcc23e"
CANDIDATE_HASH = "218d2c39a7be28e94ba43f445acbc809df0fdc87fe251e2fe43e26381c890928"
PARENT_REPLAY = OUT / "fceux-force-208-001"
PARENT_TRACE = "aa769ca6583c2884a0537b5ff1c8f6f428617fe8f936babeb2e5082b538bc576"
BRANCH = 6772
MOVIE = OUT / "rescue-208.fm2"
REPLAY = OUT / "fceux-rescue-208-001"
POSES = (6772, 6773, 6774, 6775, 6786, 6789, 6796, SUPPORT, CHECKPOINT)
EDITS = [dict(frame=6773, length=1, buttons=".L.....A"),
         dict(frame=6775, length=1, buttons="R......A")]


def read_json(path):
    return json.loads(path.read_text())


def inputs():
    assert digest(SOURCE) == PARENT_HASH
    path = PARENT_REPLAY / "trace.csv"
    recorded = read_json(PARENT_REPLAY / "validation.json")
    assert recorded["status"] == "complete" and recorded["hashes"]["movie"] == PARENT_HASH
    assert digest(path) == recorded["trace_sha256"] == PARENT_TRACE
    row = next(row for row in rows(path) if row["frame"] == str(BRANCH))
    before = bytes.fromhex(row["ram_hex"])
    assert course(before) == (7009, 176, 40, 0, 326)
    assert (before[0x33], before[0x45], before[0x700], before[0x490]) == (2, 1, 40, 255)
    raw, lines, indexes, _ = h.read_movie(SOURCE)
    for frame in (6773, 6774, 6775):
        assert lines[indexes[frame - 1]].split(b"|")[2] == b".......A"
    data = h.edited_movie(lines, indexes, {"edits": EDITS})
    assert sha256(data).hexdigest() == CANDIDATE_HASH
    assert len(raw) == len(data)
    altered = data.splitlines(keepends=True)
    assert {i for i, (old, new) in enumerate(zip(lines, altered, strict=True)) if old != new} == {
        indexes[6772], indexes[6774]}
    for edit in EDITS:
        index = indexes[edit["frame"] - 1]
        assert altered[index].split(b"|")[2] == edit["buttons"].encode()
        assert altered[index].split(b"|")[3:] == lines[index].split(b"|")[3:]
    return before, data


def analyze(before):
    path = REPLAY / "trace.csv"
    report = read_json(REPLAY / "validation.json")
    tools = read_json(ROOT / "toolchain.json")
    assert report["status"] == "complete"
    assert report["hashes"]["movie"] == digest(MOVIE)
    assert report["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
    assert report["trace_sha256"] == digest(path)
    snapshots = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)}
    assert list(snapshots) == list(range(BRANCH, CHECKPOINT + 1))
    assert snapshots[BRANCH] == before
    measured = {frame: dict(pose=course(snapshots[frame]), engine=snapshots[frame][0x0e],
                            state=snapshots[frame][0x1d], side_bits=snapshots[frame][0x490])
                for frame in POSES}
    assert [measured[f]["pose"][:4] for f in (6773, 6774, 6775)] == [
        (7047, 171, 38, 56), (7085, 166, 38, 56), (7125, 161, 40, 0)]
    x = measured[CHECKPOINT]["pose"][0]
    separation = x // 16 - camera(snapshots[CHECKPOINT])
    # Only the recorded upper support earns an ordinary horizontal bound.
    bound = None
    ram = snapshots[SUPPORT]
    if (ram[0x0e], ram[0x1d], ram[0xce], ram[0x490], ram[0x704]) == (8, 0, 112, 255, 0):
        try:
            latest, steps = search(SUPPORT, position(ram), movement(ram), 100_000)
        except AssertionError:
            bound = dict(status="incomplete")
        else:
            bound = dict(status="complete", maximum_x=latest / 16, transitions=steps)
    _, short_trace = movie_and_archive()
    original = pinned(short_trace)
    differences = {frame: [index for index, (a, b) in
                           enumerate(zip(snapshots[frame], original[frame], strict=True)) if a != b]
                   for frame in (6786, 6796, SUPPORT, CHECKPOINT)}
    return dict(movie_sha256=digest(MOVIE), report_sha256=digest(REPLAY / "validation.json"),
                trace_sha256=digest(path), checkpoints=measured, separation=separation, support_bound=bound,
                remake_different_ram_bytes=differences,
                qualifies=(measured[CHECKPOINT]["engine"] == 8 and x >= TARGET and separation >= 132))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "run", "report"))
    args = parser.parse_args()
    before, data = inputs()
    if args.stage == "check":
        print(json.dumps(dict(parent_sha256=PARENT_HASH, edits=EDITS,
                              candidate_sha256=sha256(data).hexdigest()), indent=2))
        return
    if args.stage == "run":
        with MOVIE.open("xb") as stream:
            stream.write(data)
        subprocess.run([sys.executable, str(VERIFY), "--movie", str(MOVIE), "--out", str(REPLAY),
                        "--start", str(BRANCH), "--end", str(CHECKPOINT)], cwd=ROOT, check=True)
    assert MOVIE.read_bytes() == data
    print(json.dumps(analyze(before), indent=2))


if __name__ == "__main__":
    main()
