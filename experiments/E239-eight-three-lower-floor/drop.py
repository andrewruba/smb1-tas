#!/usr/bin/env python3
"""Try bounded direction changes during the final drop in NES 8-3."""

import argparse
import csv
from hashlib import file_digest
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E239"
PARENT = ROOT / "experiments/E074-eight-three-lower-flag-approach/candidates/lower-tie.fm2"
REPLAY = ROOT / "local/experiments/E074/lower-tie-fceux-001"
GEOMETRY = ROOT / "local/experiments/E025/fresh-r000-001"
sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs_v2 import h, validate_config


BRANCH, END = 14423, 14468
RB, LB, NEUTRAL = "R.....B.", ".L....B.", "........"
ACTIVE = {"0x075f": 7, "0x075c": 2, "0x0770": 1, "0x0772": 3, "0x000e": 8, "0x00b5": 1}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def load(path):
    return json.loads(path.read_text())


def references():
    runtime = load(ROOT / "toolchain.json")
    replay = load(REPLAY / "measurement.json")
    map_report = load(GEOMETRY / "validation.json")
    assert replay["status"] == map_report["status"] == "complete"
    assert replay["hashes"]["movie"] == digest(PARENT) == "2380b19cfacdf5de5eea2bb02fa8021f5cc74aabecd1a6270a80fae6ac992799"
    assert map_report["hashes"]["movie"] == runtime["baseline"]["movie_sha256"]
    assert map_report["input_interventions"] == 0
    for report in (replay, map_report):
        assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
        assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    trace, columns = REPLAY / "trace.csv", GEOMETRY / "columns.csv"
    source = runtime["game_disassembly"]["verification"]["source_files_sha256"]
    expected = {trace: replay["trace_sha256"], columns: map_report["output_sha256"]["columns.csv"],
                ROOT / "external/smb1-disassembly/src/prg.asm": source["src/prg.asm"]}
    assert all(digest(path) == checksum for path, checksum in expected.items())
    known = {}
    for row in rows(trace):
        frame = int(row["frame"])
        if frame in {BRANCH, 14448, 14449, 14450, 14456}:
            assert (row["world"], row["level"], row["engine"]) == ("7", "2", "8")
            x = 256 * int(row["x_page"]) + int(row["x"]) + int(row["x_sub"]) / 256
            known[frame] = [x, int(row["y"]), int(row["x_speed"])]
    assert known == {14423: [3250.4375, 81, 40], 14448: [3312.9375, 172, 40],
                     14449: [3315.4375, 176, 40], 14450: [3317.9375, 176, 40],
                     14456: [3332.9375, 176, 40]}
    loaded = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
              for row in rows(columns) if row["visit"] == "13" and 202 <= int(row["world_column"]) <= 213}
    assert sorted(loaded) == list(range(202, 214))
    assert all(loaded[column][10:] == bytes(3) for column in range(202, 208))
    assert all(loaded[column][10:] == bytes.fromhex("005454") for column in range(208, 214))
    return dict(hashes={str(path.relative_to(ROOT)): checksum for path, checksum in expected.items()},
                parent_sha256=digest(PARENT), control=known)


def config():
    trials = [dict(id="stock-repeat", edits=[])]
    for brake, length, coast in product(range(14424, 14437), range(1, 13), (0, 3, 6)):
        start_right = brake + length + coast
        edits = []
        for start, end, mask in ((brake, brake + length, LB), (brake + length, start_right, NEUTRAL),
                                 (start_right, END + 1, RB)):
            if start < end:
                edits.append(dict(frame=start, length=end - start, buttons=mask))
        trials.append(dict(id=f"b{brake}-l{length}-n{coast}", edits=edits))
    assert len(trials) == 469
    choices = [
        ("upper", {"0x006d": 12, "0x0086": {"min": 244, "max": 255}, "0x00ce": 176}),
        ("lower-edge", {"0x006d": 12, "0x0086": {"min": 241, "max": 255}, "0x00ce": 192}),
        ("lower-inside", {"0x006d": 13, "0x00ce": 192}),
    ]
    milestones = [dict(id=label, kind="diagnostic", start_frame=14446, end_frame=END,
                       when={**ACTIVE, "0x001d": 0, **guard}) for label, guard in choices]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=14446, end_frame=END)],
                limits=dict(max_episodes=470, max_emulated_frames=36_000))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "play"))
    args = parser.parse_args()
    inputs = references()
    job = config()
    check = validate_config(job, h.read_movie(PARENT)[3])
    print(json.dumps(dict(inputs=inputs, bounds=check["bounds"]), indent=2), flush=True)
    if args.action == "play":
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / "drop.json"
        with path.open("x") as stream:
            json.dump(job, stream, indent=2)
        subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(PARENT),
                        "--config", str(path), "--out", str(OUT / "drop-001"), "--timeout", "150"],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
