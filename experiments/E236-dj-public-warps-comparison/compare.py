#!/usr/bin/env python3
"""Measure three exact author-uploaded warps movies in pinned FCEUX."""

import argparse
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E236"
REFERENCE = ROOT / "local/reference"
BASE_MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
BASE_HASH = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
END, BENCHMARK = 20_000, 17_868
sys.path[:0] = [str(ROOT / "experiments/E182-public-warps-comparison"), str(ROOT / "scripts")]
from catalog import BASELINE, PLAYABLE, summarize
from prepare import adapt
import measure_timing
from try_inputs import read_movie


MOVIES = {
    "human": ("68410246126700593", 17862, 4291,
              "962e14e0972e38e3b3c3f1ae4e56face672b4e17e82757b170904d147d114d12",
              "2b9d65a84b2d6a3bf3413ff2d89807cab73c519a0bb02e8df62a8828ed8491fc",
              "acc9a675d374e8f122bfefc2fad7d7e3ae3e390759f887081f3bff88968cef2c"),
    "remake": ("75351461061927446", 17868, 4500,
               "715b0ae3b6fc19b151927d12bb945c902389923ac22e6e7cdfa67b966b375af1",
               "a8ff181674ff4d40462de6a1fbefce56a6479d8a96664505f256bb547fe59bc8",
               "5f437dd1c008536c4d2ca2a1d1a6589851c9621706de9cadd51736a8407e3f29"),
    "first": ("68182789037457453", 17866, 3681,
              "cdf340fab907768d1cc3ec19515cb05d9c52864880a0cdd6546bb35f55f89eb7",
              "a113b0bc7071f17a30df6bc918b6c8d5fb4d75dc5d0993e92f4acfd9c3a3ec38",
              "488829b0ef3ef6c9c4162398adb85210807c660bbcf23f15634c5aa9ddca5bed"),
}
MAIN_LEVELS = ("1-1", "1-2", "4-1", "4-2", "8-1", "8-2", "8-3", "8-4 room one")


def author_path(name):
    return REFERENCE / f"dj-incendration-{name}-{MOVIES[name][0]}.fm2"


def adapted_path(name):
    return OUT / f"{name}.fm2"


def input_rows(data):
    return [line.split(b"|") for line in data.splitlines(keepends=True) if line.startswith(b"|")]


def checked_movie(name):
    upload, count, rerecords, download_hash, original_hash, adapted_hash = MOVIES[name]
    original = author_path(name)
    if original.is_file():
        data = original.read_bytes()
    else:
        downloaded = Path(f"/private/tmp/smb1-tas-dj-{name}.download").read_bytes()
        assert sha256(downloaded).hexdigest() == download_hash
        data = gzip.decompress(downloaded)
    assert sha256(data).hexdigest() == original_hash
    headers = [line.rstrip() for line in data.splitlines() if not line.startswith(b"|")]
    assert {b"comment author DJ Incendration", b"NewPPU 0", b"FDS 0", b"fourscore 0",
            f"rerecordCount {rerecords}".encode()} <= set(headers)
    adapted = adapt(data, count)
    assert sha256(adapted).hexdigest() == adapted_hash
    source_rows, playback_rows = input_rows(data), input_rows(adapted)
    assert all(source[1] == b"0" and replay[3] == b"........" and
               source[:3] + source[4:] == replay[:3] + replay[4:]
               for source, replay in zip(source_rows, playback_rows, strict=True))
    last = max(i for i, row in enumerate(source_rows, 1) if row[2].strip(b". "))
    return data, adapted, dict(upload=upload, rows=count, last_active_row=last,
                               original_sha256=original_hash, adapted_sha256=adapted_hash)


def store_exact(path, data):
    if path.exists():
        assert path.read_bytes() == data
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)


def execute(name, bare):
    original, adapted, check = checked_movie(name)
    store_exact(author_path(name), original)
    store_exact(adapted_path(name), adapted)
    metadata = read_movie(adapted_path(name))
    inputs = metadata[3]
    assert len(inputs) == check["rows"] and all(command == second == 0 for command, _, second in inputs)
    if not bare:
        return measure_timing.measure(adapted_path(name), OUT / f"{name}-001", END)
    benchmark = measurement(OUT / f"{name}-001", adapted_path(name))
    assert benchmark["full_completion"] and benchmark["checkpoints"]["displayed axe"]["frame"] < BENCHMARK

    def validated_single_pad(path):
        raw = path.read_bytes()
        assert path.resolve() == author_path(name).resolve() and raw == original
        lines = raw.splitlines(keepends=True)
        indices = [i for i, line in enumerate(lines) if line.startswith(b"|")]
        assert len(indices) == len(inputs)
        return raw, lines, indices, inputs

    # The timing driver's input reader normally requires two pad columns.
    # Only its row metadata uses the normalized input tuples. FCEUX opens
    # the untouched author file directly, with the original timing Lua.
    with patch.object(measure_timing, "read_movie", validated_single_pad):
        return measure_timing.measure(author_path(name), OUT / f"{name}-bare-001", END)


def measurement(directory, movie):
    result = summarize(directory, movie)
    report = json.loads((directory / "measurement.json").read_text())
    tools = json.loads((ROOT / "toolchain.json").read_text())
    hashes = report["hashes"]
    assert hashes["rom"] == tools["baseline"]["rom_file_sha256"]
    assert hashes["emulator"] == tools["fceux"]["binary_sha256"]
    assert hashes["worker"] == measure_timing.sha(ROOT / "scripts/measure_timing.lua")
    assert report["events"]["lua_start"] == 0 and report["settings"] == {"PAL": 0, "NewPPU": 0}
    with (directory / "trace.csv").open(newline="") as stream:
        samples = list(csv.DictReader(stream))
    assert samples and int(samples[0]["frame"]) == 1 and int(samples[-1]["frame"]) >= 19_000
    axe = report["events"].get("axe_handler")
    if axe is not None:
        assert report["events"]["victory_transition"] == axe
        assert result["checkpoints"]["displayed axe"]["frame"] == axe + 1
    result["scope_checkpoints"] = [
        name for name in MAIN_LEVELS if name in result["checkpoints"]
    ]
    result["measurement_settings"] = report["settings"]
    result["sampled_through"] = int(samples[-1]["frame"])
    return result


def report(names):
    assert measure_timing.sha(BASE_MOVIE) == BASE_HASH
    baseline = measurement(BASELINE, BASE_MOVIE)
    assert baseline["full_completion"] and baseline["checkpoints"]["displayed axe"]["frame"] == BENCHMARK
    records = {}
    for name in names:
        _, adapted, checked = checked_movie(name)
        path = adapted_path(name)
        assert path.read_bytes() == adapted
        played = measurement(OUT / f"{name}-001", path)
        assert played["input_rows"] == checked["rows"]
        checked["replay"] = played
        checked["absolute_frames_saved_vs_R000"] = {
            key: baseline["checkpoints"][key]["frame"] - sample["frame"]
            for key, sample in played["checkpoints"].items()
        }
        checked["elapsed_frames_saved_vs_R000"] = {
            key: baseline["elapsed_frames"][key] - elapsed for key, elapsed in played["elapsed_frames"].items()
        }
        checked["missing_comparable_checkpoints"] = [
            key for key, *_ in PLAYABLE if key not in played["checkpoints"]
        ]
        folder = OUT / f"{name}-bare-001"
        if folder.is_dir():
            exact = measurement(folder, author_path(name))
            assert exact["input_rows"] == checked["rows"]
            assert (exact["events"], exact["checkpoints"], exact["full_completion"]) == (
                played["events"], played["checkpoints"], played["full_completion"])
            checked["unchanged_author_replay"] = exact
            checked["same_timing_trace"] = exact["trace_sha256"] == played["trace_sha256"]
            checked["same_finish_images"] = exact["finish_images_sha256"] == played["finish_images_sha256"]
        records[name] = checked
    return dict(baseline=baseline, donors=records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "run", "bare", "report"))
    parser.add_argument("name", choices=(*MOVIES, "all"), default="all", nargs="?")
    args = parser.parse_args()
    names = MOVIES if args.name == "all" else (args.name,)
    if args.stage == "check":
        result = {name: checked_movie(name)[2] for name in names}
    elif args.stage == "report":
        result = report(names)
    else:
        if args.name == "all":
            parser.error("choose one movie per serial FCEUX run")
        measured = execute(args.name, bare=args.stage == "bare")
        keys = ("status", "events", "published_convention_frame", "full_completion")
        result = {key: measured[key] for key in keys}
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
