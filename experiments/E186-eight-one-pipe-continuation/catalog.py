#!/usr/bin/env python3
"""Collect exact controller and replay evidence for both World 8-1 pipes."""

from collections import Counter
import csv
from hashlib import file_digest
import json
from pathlib import Path

from scout import OUT, ROOT


HERE = Path(__file__).resolve().parent
NATIVE_RUNS = ("pipe-001", "second-first-001", "second-alternate-001", "second-later-001")
BASELINE_TRACE = ROOT / "local/experiments/E001/calibration-001/baseline-a/trace.csv"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def sample(row):
    position = int(row["x_page"]) * 256 + int(row["x"]) + int(row["x_sub"]) / 256
    speed = int(row["speed"] if "speed" in row else row["x_speed"])
    return dict(frame=int(row["frame"]), x=position, y=int(row["y"]), speed=speed, engine=int(row["engine"]))


def run_evidence(name):
    directory = OUT / name
    manifest = directory / "run.json"
    data = json.loads(manifest.read_text())
    assert data["status"] == "complete" and data["counters"]["control_replays"] == 1
    milestones = directory / "milestones.csv"
    assert digest(milestones) == data["outputs_sha256"]["milestones.csv"]
    counts = {}
    for row in rows(milestones):
        if row["episode_id"] != "baseline":
            counts.setdefault(row["milestone_id"], Counter())[int(row["frame"])] += 1
    return dict(changed_movies=data["distinct_movie_count"] - 1, advances=data["counters"]["emulated_frames"],
                milestones={key: dict(sorted(count.items())) for key, count in counts.items()},
                manifest_sha256=digest(manifest), trace_sha256=data["outputs_sha256"]["trace.csv"])


def low_pipe():
    archived = OUT / "fceux-low-pipe-001"
    validation = archived / "validation.json"
    proof = json.loads(validation.read_text())
    movie = HERE / "candidates/early-low-pipe.fm2"
    assert proof["status"] == "complete" and digest(movie) == proof["hashes"]["movie"]
    trace = archived / "trace.csv"
    assert digest(trace) == proof["trace_sha256"]
    pinned = {row["frame"]: row for row in rows(trace)}
    native = [row for row in rows(OUT / "pipe-001/trace.csv")
              if row["episode_id"] == "p8335-j8398-a12-s21" and row["frame"] in pinned]
    assert native and all(row["ram_hex"] == pinned[row["frame"]]["ram_hex"] for row in native)
    return dict(movie_sha256=digest(movie), validation_sha256=digest(validation), trace_sha256=digest(trace),
                full_ram_matches=len(native), checkpoints=[sample(pinned[f]) for f in ("8416", "8418", "8421")])


def first_eight_two(trace):
    expected = {"world": "7", "level": "1", "mode": "1", "task": "3", "engine": "8",
                "area_type": "1", "area_pointer": "50", "entrance_page": "2"}
    return next((int(row["frame"]) for row in rows(trace)
                 if all(row[key] == value for key, value in expected.items())), None)


def timing():
    archived = OUT / "timing-far-floor-002"
    measurement = archived / "measurement.json"
    proof = json.loads(measurement.read_text())
    movie = HERE / "candidates/far-floor.fm2"
    assert proof["status"] == "complete" and digest(movie) == proof["hashes"]["movie"]
    trace = archived / "trace.csv"
    assert digest(trace) == proof["trace_sha256"]
    checkpoints = {row["frame"]: sample(row) for row in rows(trace) if row["frame"] in {"8458", "8590"}}
    failure = next((sample(row) for row in rows(trace)
                    if int(row["frame"]) >= 8590 and row["world"] == "7" and row["level"] == "0"
                    and row["engine"] == "11"), None)
    native = next(row for row in rows(OUT / "second-first-001/milestones.csv")
                  if row["episode_id"] == "j8417-a10-c1" and row["milestone_id"] == "far-floor")
    assert sample(native) == checkpoints["8458"]
    matched_start = 8590
    matched_end = failure["frame"] - 1
    reference = [sample(row) for row in rows(BASELINE_TRACE) if matched_start <= int(row["frame"]) <= matched_end]
    replay = [sample(row) for row in rows(trace) if matched_start <= int(row["frame"]) <= matched_end]
    assert len(reference) == len(replay) == matched_end - matched_start + 1 and reference == replay
    return dict(movie_sha256=digest(movie), measurement_sha256=digest(measurement), trace_sha256=digest(trace),
                pinned_playable_eight_two=first_eight_two(trace), checkpoints=list(checkpoints.values()),
                matching_r000_movement=dict(first=matched_start, last=matched_end),
                first_death_in_eight_one=failure, timing_events=proof["events"])


if __name__ == "__main__":
    assert first_eight_two(BASELINE_TRACE) == 10979
    print(json.dumps(dict(runs={name: run_evidence(name) for name in NATIVE_RUNS},
                          pins={"early_low_pipe": low_pipe(), "far_floor": timing()}), indent=2))
