#!/usr/bin/env python3
"""Reproduce controller, contact and FCEUX evidence for the delayed 8-1 stomp."""

from collections import Counter
import csv
from hashlib import file_digest
import json
from pathlib import Path

from scout import OUT


HERE = Path(__file__).resolve().parent
RUNS = ("scout-001", "scout-002", "second-stomp-001", "second-late-landing-001", "second-bypass-001")


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def point(row):
    ram = bytes.fromhex(row["ram_hex"])
    return dict(frame=int(row["frame"]), frame_counter=ram[0x09], engine=ram[0x0E],
                x=256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256, y=ram[0xCE],
                speed=int.from_bytes(ram[0x57:0x58], signed=True),
                vertical_speed=int.from_bytes(ram[0x9F:0xA0], signed=True),
                enemy_slot_one=dict(x=256 * ram[0x6F] + ram[0x88], y=ram[0xD0], id=ram[0x17], state=ram[0x1F]))


def manifest(name):
    return json.loads((OUT / name / "run.json").read_text())


def run_details(name):
    data = manifest(name)
    assert data["status"] == "complete" and data["counters"]["control_replays"] == 1
    milestones = OUT / name / "milestones.csv"
    assert digest(milestones) == data["outputs_sha256"]["milestones.csv"]
    counts = Counter(row["milestone_id"] for row in rows(milestones) if row["episode_id"] != "baseline")
    return dict(changed_movies=data["distinct_movie_count"] - 1, advances=data["counters"]["emulated_frames"],
                events=dict(counts), trace_sha256=data["outputs_sha256"]["trace.csv"],
                manifest_sha256=digest(OUT / name / "run.json"))


def verification(name, movie_name, native_directory, native_id, frame_numbers):
    directory = OUT / f"fceux-{name}-001"
    proof = json.loads((directory / "validation.json").read_text())
    movie = HERE / "candidates" / f"{movie_name}.fm2"
    assert proof["status"] == "complete"
    assert digest(movie) == proof["hashes"]["movie"] == manifest(native_directory)["candidate_sha256"][f"{native_id}.fm2"]
    trace = directory / "trace.csv"
    assert digest(trace) == proof["trace_sha256"]
    fceux = {int(row["frame"]): row for row in rows(trace)}
    shared = [row for row in rows(OUT / native_directory / "trace.csv")
              if row["episode_id"] == native_id and int(row["frame"]) in fceux]
    assert shared and all(row["ram_hex"] == fceux[int(row["frame"])]["ram_hex"] for row in shared)
    return dict(movie_sha256=digest(movie), trace_sha256=digest(trace), full_ram_matches=len(shared),
                checkpoints=[point(fceux[frame]) for frame in frame_numbers])


if __name__ == "__main__":
    assert manifest("scout-001")["candidate_sha256"] == manifest("scout-002")["candidate_sha256"]
    print(json.dumps(dict(
        runs={name: run_details(name) for name in RUNS},
        unchanged_contact=[point(row) for row in rows(OUT / "scout-002/trace.csv")
                           if row["episode_id"] == "baseline" and row["frame"] in {"8717", "8718"}],
        recovered_stomp=verification("stomp", "delayed-stomp", "scout-002", "j8696-a3-launch", (8718, 8734)),
        longer_route=verification("longer", "longer-route", "second-stomp-001", "j8736-a8-r1", (8900, 9050)),
    ), indent=2))
