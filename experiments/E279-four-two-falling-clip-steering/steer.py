#!/usr/bin/env python3
"""Compare the three falling 4-2 clip steering inputs from the exact remake."""

import argparse
import csv
from hashlib import file_digest, sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
MOVIE = LOCAL / "E236/remake.fm2"
ARCHIVE = LOCAL / "E237/fceux-source-001"
OUT = LOCAL / "E279"
NATIVE = OUT / "native-001"
BRANCH, LAST_EDIT, END = 6790, 6793, 6843
MOVIE_SHA = "5f437dd1c008536c4d2ca2a1d1a6589851c9621706de9cadd51736a8407e3f29"
ROOT_SHA = "d3176630a23653f447439365a55272f285312ebacbffb26162814bcbfe8e7334"
TARGET_X = 564 * 256 + 32


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def samples(trace):
    result = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in trace
              if BRANCH <= int(row["frame"]) <= END}
    assert list(result) == list(range(BRANCH, END + 1))
    assert all(len(ram) == 2048 for ram in result.values())
    return result


def pose(frame, ram):
    x = ram[0x6D] * 256 + ram[0x86]
    camera = ram[0x71A] * 256 + ram[0x71C]
    return dict(frame=frame, x256=x * 256 + ram[0x400], y=ram[0xCE], camera=camera,
                separation=x - camera, speed=(ram[0x57] + 128) % 256 - 128,
                speed_cache=ram[0x700], force=ram[0x705], facing=ram[0x33], moving=ram[0x45],
                side_timer=ram[0x785], collision=ram[0x490],
                state=ram[0x1D], engine=ram[0x0E])


def reference():
    validation = json.loads((ARCHIVE / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    trace = ARCHIVE / "trace.csv"
    assert validation["status"] == "complete" and digest(trace) == validation["trace_sha256"]
    assert digest(MOVIE) == validation["hashes"]["movie"] == MOVIE_SHA
    assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    data = samples(rows(trace))
    assert sha256(data[BRANCH]).hexdigest() == ROOT_SHA
    return data, digest(trace)


def config():
    pads = [line.split("|")[2] for line in MOVIE.read_text().splitlines() if line.startswith("|")]
    original = tuple(pads[BRANCH:LAST_EDIT])
    assert original == ("........",) * 3
    directions = {"n": "..", "l": ".L", "r": "R.", "b": "RL"}
    trials = []
    for choice in product(directions, repeat=len(original)):
        edits = [dict(frame=BRANCH + offset, length=1, buttons=directions[direction] + pad[2:])
                 for offset, (direction, pad) in enumerate(zip(choice, original, strict=True), 1)
                 if directions[direction] != pad[:2]]
        if edits:
            trials.append(dict(id="steer-" + "".join(choice), edits=edits))

    assert len(trials) == 63
    floor = dict(id="lower-floor", kind="diagnostic", start_frame=BRANCH + 1, end_frame=6801,
                 when={"0x000e": 8, "0x001d": 0, "0x00ce": 128})
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[floor], references={}, continuations=[],
                trace_windows=[dict(start_frame=BRANCH, end_frame=END)],
                limits=dict(max_episodes=64, max_emulated_frames=BRANCH + 65 * (END - BRANCH)))


def harness(path, *args):
    subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), *args], cwd=ROOT, check=True)


def report(original, archive_sha, definition):
    trace = NATIVE / "trace.csv"
    receipt = json.loads((NATIVE / "run.json").read_text())
    assert receipt["status"] == "complete" and receipt["config"] == definition
    assert receipt["outputs_sha256"][trace.name] == digest(trace)
    assert receipt["hashes_sha256"]["movie"] == MOVIE_SHA
    assert receipt["counters"]["comparison_frames"] == END - BRANCH
    episodes = ["baseline", *(trial["id"] for trial in definition["trials"])]
    observations = []
    for (trial, trace_rows), expected in zip(groupby(rows(trace), key=lambda row: row["episode_id"]),
                                            episodes, strict=True):
        data = samples(trace_rows)
        assert trial == expected and data[BRANCH] == original[BRANCH]
        if trial == "baseline":
            assert data == original
        movement = [pose(frame, ram) for frame, ram in data.items()]
        positive = next((p for p in movement if p["speed"] > 0), None)
        floor = next((p for p in movement if 6791 <= p["frame"] <= 6801 and
                      (p["engine"], p["state"], p["y"]) == (8, 0, 128)), None)
        shelf = next((p for p in movement if 6812 <= p["frame"] <= 6816 and
                      (p["engine"], p["state"], p["y"], p["collision"]) == (8, 0, 112, 255)), None)
        observations.append(dict(trial=trial, first_positive=positive, floor=floor, shelf=shelf,
                                 edited_end=movement[LAST_EDIT - BRANCH], end=movement[-1]))

    changed = observations[1:]
    ranked = sorted(changed, key=lambda item: (item["end"]["x256"], item["end"]["separation"]),
                    reverse=True)
    held = [item for item in ranked if item["end"]["separation"] >= 132]
    passes = [item for item in held if item["end"]["x256"] >= TARGET_X and
              (item["end"]["speed"], item["end"]["engine"]) == (40, 8)]
    control = observations[0]
    return dict(definition_commit=receipt["source"]["commit"], archive_trace_sha256=archive_sha,
                native_trace_sha256=digest(trace), counters=receipt["counters"], control=control,
                distinct_edited_poses=len({tuple(item["edited_end"].values()) for item in observations}),
                earlier_positive=[item for item in changed if item["first_positive"] is not None and
                                  item["first_positive"]["frame"] < control["first_positive"]["frame"]],
                best_unrestricted=ranked[0], best_retained_separation=held[:3], qualifiers=passes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run", "report"))
    args = parser.parse_args()
    original, archive_sha = reference()
    definition = config()
    raw = json.dumps(definition, indent=2) + "\n"
    if args.action == "check":
        with TemporaryDirectory(prefix="e279-steering-") as directory:
            path = Path(directory) / "search.json"
            path.write_text(raw)
            harness(path, "--check")
    elif args.action == "run":
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / "search.json"
        with path.open("x") as stream:
            stream.write(raw)
        harness(path, "--out", str(NATIVE))
    else:
        print(json.dumps(report(original, archive_sha, definition), indent=2))


if __name__ == "__main__":
    main()
