#!/usr/bin/env python3
"""Collect bounded late 8-1 pipe results and their pinned replays."""

from collections import Counter
import csv
from hashlib import file_digest
import json
from pathlib import Path

from scout import OUT


HERE = Path(__file__).resolve().parent
RUNS = ("scout-001", "cross-early-001", "cross-middle-001", "cross-late-001", "cross-coast-001")
PINS = (
    ("early-pipe-top", "cross-late-001", "j8897-a12-c0", (8896, 8914, 8956)),
    ("farthest-crossing", "cross-middle-001", "j8897-a16-c0", (8896, 8921, 9160)),
)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def manifest(name):
    return json.loads((OUT / name / "run.json").read_text())


def run(name):
    data = manifest(name)
    assert data["status"] == "complete" and data["counters"]["control_replays"] == 1
    path = OUT / name / "milestones.csv"
    assert digest(path) == data["outputs_sha256"]["milestones.csv"]
    counts = Counter((r["milestone_id"], int(r["frame"])) for r in rows(path) if r["episode_id"] != "baseline")
    by_frame = {event: {frame: count for (key, frame), count in sorted(counts.items()) if key == event}
                for event in sorted({key for key, _ in counts})}
    return dict(changed_movies=data["distinct_movie_count"] - 1, events=by_frame,
                advances=data["counters"]["emulated_frames"],
                manifest_sha256=digest(OUT / name / "run.json"), trace_sha256=data["outputs_sha256"]["trace.csv"])


def point(row):
    ram = bytes.fromhex(row["ram_hex"])
    return dict(frame=int(row["frame"]), x=256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256,
                y=ram[0xCE], speed=int.from_bytes(ram[0x57:0x58], signed=True),
                engine=ram[0x0E], state=ram[0x1D])


def pinned(name, native_run, episode, frames):
    movie = HERE / "candidates" / f"{name}.fm2"
    directory = OUT / f"fceux-{name}-001"
    validation = directory / "validation.json"
    trace = directory / "trace.csv"
    proof = json.loads(validation.read_text())
    assert proof["status"] == "complete" and proof["trace_sha256"] == digest(trace)
    assert proof["hashes"]["movie"] == digest(movie) == manifest(native_run)["candidate_sha256"][f"{episode}.fm2"]
    fceux = {int(row["frame"]): row for row in rows(trace)}
    shared = [row for row in rows(OUT / native_run / "trace.csv")
              if row["episode_id"] == episode and int(row["frame"]) in fceux]
    assert shared and all(row["ram_hex"] == fceux[int(row["frame"])]["ram_hex"] for row in shared)
    return dict(full_ram_matches=len(shared), checkpoints=[point(fceux[frame]) for frame in frames],
                movie_sha256=digest(movie), validation_sha256=digest(validation), trace_sha256=digest(trace))


if __name__ == "__main__":
    print(json.dumps(dict(runs={name: run(name) for name in RUNS},
                          verified={args[0]: pinned(*args) for args in PINS}), indent=2))
