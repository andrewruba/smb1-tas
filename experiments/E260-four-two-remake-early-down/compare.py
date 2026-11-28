#!/usr/bin/env python3
"""Compare one exact Down timing change on two archived stock NES movies."""

import argparse
import csv
from hashlib import file_digest
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "local/experiments/E236"
OUT = ROOT / "local/experiments/E260"
OBSERVER = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
START, END = 7150, 7245
MOVIES = {
    "remake": "5f437dd1c008536c4d2ca2a1d1a6589851c9621706de9cadd51736a8407e3f29",
    "first": "488829b0ef3ef6c9c4162398adb85210807c660bbcf23f15634c5aa9ddca5bed",
}
CONTROL_FIELDS = {"world": "world", "level": "level", "mode": "mode", "task": "task", "engine": "engine",
                  "area_type": "area_type", "area_pointer": "pointer", "entrance_page": "entrance",
                  "x_page": "x_page", "x": "x", "x_sub": "x_sub", "y": "y",
                  "camera_page": "camera_page", "camera_x": "camera_x", "saved_pad": "saved_pad"}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def source(name):
    movie = ARCHIVE / f"{name}.fm2"
    receipt = ARCHIVE / f"{name}-001/measurement.json"
    trace = receipt.with_name("trace.csv")
    report = json.loads(receipt.read_text())
    assert report["status"] == "complete" and report["hashes"]["movie"] == digest(movie) == MOVIES[name]
    assert report["trace_sha256"] == digest(trace)
    return movie, receipt, trace


def move_down(movie):
    original = movie.read_bytes()
    lines = original.splitlines(keepends=True)
    indices = [index for index, line in enumerate(lines) if line.startswith(b"|")]
    for frame, old, new in ((7160, b"........", b"..D....."), (7161, b"..D.....", b"........")):
        index = indices[frame - 1]
        fields = lines[index].split(b"|")
        assert fields[2] == old and fields[3] == b"........"
        fields[2] = new
        lines[index] = b"|".join(fields)
    changed = b"".join(lines)
    assert len(changed) == len(original) and sum(a != b for a, b in zip(original, changed)) == 2
    return changed


def replay(name, control):
    movie, _, _ = source(name)
    label = f"{name}-{'control' if control else 'early'}"
    OUT.mkdir(parents=True, exist_ok=True)
    if not control:
        edit = move_down(movie)
        movie = OUT / f"{label}.fm2"
        with movie.open("xb") as stream:
            stream.write(edit)
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy")
    subprocess.run([sys.executable, "-B", str(OBSERVER), "--movie", str(movie),
                    "--out", str(OUT / f"{label}-001"), "--start", str(START), "--end", str(END)],
                   cwd=ROOT, env=env, check=True)


def point(row):
    ram = bytes.fromhex(row["ram_hex"])
    return dict(frame=int(row["frame"]), x=ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256,
                y=ram[0xCE], camera=ram[0x71A] * 256 + ram[0x71C], speed=ram[0x57],
                saved_scroll=ram[0x6FF], applied_scroll=ram[0x775], side_timer=ram[0x785],
                engine=ram[0x0E], area_type=ram[0x74E], pointer=ram[0x750], entrance=ram[0x751],
                slots=list(ram[0x0F:0x15]), ids=list(ram[0x16:0x1C]), enemy_offset=ram[0x739],
                parser_task=ram[0x71F], change_timer=ram[0x6DE])


def observed(name, control):
    parent, receipt, archived = source(name)
    label = f"{name}-{'control' if control else 'early'}"
    movie = parent if control else OUT / f"{label}.fm2"
    if not control:
        assert movie.read_bytes() == move_down(parent)
    folder = OUT / f"{label}-001"
    validation, trace = folder / "validation.json", folder / "trace.csv"
    report = json.loads(validation.read_text())
    tc = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["hashes"]["movie"] == digest(movie)
    assert report["hashes"]["emulator"] == tc["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == tc["baseline"]["rom_file_sha256"]
    assert report["trace_sha256"] == digest(trace)
    frames = {int(row["frame"]): row for row in rows(trace)}
    assert list(frames) == list(range(START, END + 1))
    if control:
        archive_rows = {int(row["frame"]): row for row in rows(archived) if START <= int(row["frame"]) <= END}
        assert list(archive_rows) == list(frames)
        for frame, row in archive_rows.items():
            assert all(row[key] == frames[frame][watched] for key, watched in CONTROL_FIELDS.items()), frame
    latch = next(when for when, row in frames.items() if row["engine"] == "3")
    loaded = next((when for when, row in frames.items() if when > latch and row["engine"] == "7"), None)
    live = next((when for when, row in frames.items() if when > latch and
                 tuple(row[key] for key in ("world", "level", "mode", "task", "engine")) == ("3", "1", "1", "3", "8")), None)
    descent = [point(row) for when, row in frames.items() if when >= latch and row["engine"] == "3"]
    changed = next((row for row in descent if (row["pointer"], row["entrance"]) != (47, 0)), None)
    summary = dict(movie_sha256=digest(movie), archived_receipt_sha256=digest(receipt),
                   validation_sha256=digest(validation), trace_sha256=digest(trace),
                   first_pipe=point(frames[latch]), first_changed_destination=changed,
                   first_loaded=point(frames[loaded]) if loaded else None,
                   first_playable=point(frames[live]) if live else None,
                   six_occupied_descent_count=sum(all(row["slots"]) for row in descent),
                   descent_destination_pairs=sorted({(row["pointer"], row["entrance"]) for row in descent}),
                   checkpoints=[point(frames[when]) for when in (7159, 7160, 7161, 7162)])
    return frames, summary


def collect():
    combined = {}
    for name in MOVIES:
        control, control_info = observed(name, True)
        early, early_info = observed(name, False)
        assert all(control[f]["ram_hex"] == early[f]["ram_hex"] for f in range(START, 7160))
        combined[name] = dict(unchanged=control_info, early=early_info, matching_prefix_frames=7160 - START)
    return combined


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "play", "inspect", "report"))
    parser.add_argument("--movie", choices=MOVIES)
    parser.add_argument("--control", action="store_true")
    args = parser.parse_args()
    if args.stage == "check":
        for name in MOVIES:
            movie, _, _ = source(name)
            assert move_down(movie)
            print(f"{name}: archived movie and exactly two Down-byte changes verified")
    elif args.stage == "report":
        print(json.dumps(collect(), indent=2))
    else:
        if args.movie is None:
            parser.error(f"{args.stage} requires --movie")
        if args.stage == "play":
            replay(args.movie, args.control)
        print(json.dumps(observed(args.movie, args.control)[1], indent=2))


if __name__ == "__main__":
    main()
