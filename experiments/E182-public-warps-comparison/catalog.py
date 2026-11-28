#!/usr/bin/env python3
"""Collect comparable section splits from the original-start FCEUX traces."""

import csv
from hashlib import file_digest
import json
from pathlib import Path

from prepare import DONORS, OUT, ROOT


HERE = Path(__file__).resolve().parent
BASELINE = ROOT / "local/experiments/E001/calibration-001/baseline-a"
PLAYABLE = (
    ("1-1", 0, 0, 1, 194, 0),
    ("1-2", 0, 1, 2, 192, 0),
    ("4-1", 3, 0, 1, 194, 6),
    ("4-2", 3, 1, 2, 65, 6),
    ("4-2 warp room", 3, 1, 1, 47, 0),
    ("8-1", 7, 0, 1, 48, 0),
    ("8-2", 7, 1, 1, 50, 2),
    ("8-3", 7, 2, 1, 33, 8),
    ("8-4 room one", 7, 3, 3, 101, 8),
    ("8-4 room two", 7, 3, 3, 229, 7),
    ("8-4 fish room", 7, 3, 3, 101, 12),
    ("8-4 water", 7, 3, 0, 2, 0),
    ("8-4 final room", 7, 3, 3, 229, 1),
)
PIPE_LATCHES = (
    ("1-2 World 4 pipe", 3, 0, 2, 34, 0),
    ("4-2 source pipe", 3, 1, 2, 47, 0),
    ("4-2 World 8 pipe", 7, 0, 1, 48, 0),
    ("8-4 first pipe", 7, 3, 3, 229, 7),
    ("8-4 raised pipe", 7, 3, 3, 101, 12),
    ("8-4 water pipe", 7, 3, 3, 2, 0),
)
LEGS = (
    ("1-1", "1-2"), ("1-2", "1-2 World 4 pipe"), ("1-2", "4-1"), ("4-1", "4-2"),
    ("4-2", "4-2 source pipe"), ("4-2", "4-2 warp room"),
    ("4-2 warp room", "4-2 World 8 pipe"), ("4-2", "8-1"),
    ("8-1", "8-2"), ("8-2", "8-3"), ("8-3", "8-4 room one"),
    ("8-4 room one", "8-4 room two"), ("8-4 room two", "8-4 fish room"),
    ("8-4 fish room", "8-4 water"), ("8-4 water", "8-4 final room"),
    ("8-4 final room", "displayed axe"),
)
KEYS = ("world", "level", "area_type", "area_pointer", "entrance_page")
STATE_KEYS = ("x_page", "x", "x_sub", "x_speed", "x_force", "y", "camera_page", "camera_x", "interval")


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def milestones(rows, definitions, before, after):
    observations = {}
    moments = {item[1:]: item[0] for item in definitions}
    for previous, row in zip(rows, rows[1:]):
        if previous["engine"] != before or row["engine"] != after or (row["mode"], row["task"]) != (1, 3):
            continue
        label = moments.get(tuple(row[key] for key in KEYS))
        if label is not None and label not in observations:
            observations[label] = {key: row[key] for key in ("frame", *STATE_KEYS)}
    return observations


def summarize(directory, movie):
    measurement_path = directory / "measurement.json"
    trace = directory / "trace.csv"
    measurement = json.loads(measurement_path.read_text())
    assert measurement["status"] == "complete"
    assert measurement["hashes"]["movie"] == digest(movie)
    assert measurement["trace_sha256"] == digest(trace)
    with trace.open(newline="") as stream:
        rows = [{key: int(value) for key, value in row.items()} for row in csv.DictReader(stream)]
    assert all(a["frame"] + 1 == b["frame"] for a, b in zip(rows, rows[1:]))

    points = milestones(rows, PLAYABLE, 7, 8)
    points.update(milestones(rows, PIPE_LATCHES, 8, 3))
    axe = measurement["published_convention_frame"]
    if axe is not None:
        points["displayed axe"] = {"frame": axe}
    elapsed = {f"{start} → {end}": points[end]["frame"] - points[start]["frame"]
               for start, end in LEGS if start in points and end in points}
    approach_frames = (6843, 7100, 7152)
    fixed_samples = {
        row["frame"]: {key: row[key] for key in STATE_KEYS}
        for row in rows if row["frame"] in approach_frames
    }
    finish_images = {frame: digest(directory / f"frame-{frame}.png")
                     for frame in range(axe - 1, axe + 2)} if axe is not None else {}
    return dict(movie_sha256=digest(movie), measurement_sha256=digest(measurement_path),
                trace_sha256=measurement["trace_sha256"], input_rows=measurement["input_rows"],
                events=measurement["events"], full_completion=measurement["full_completion"],
                checkpoints=points, elapsed_frames=elapsed, fixed_samples=fixed_samples,
                finish_images_sha256=finish_images)


def main():
    record_path = ROOT / "records/R000-happylee-baseline/manifest.json"
    record = json.loads(record_path.read_text())
    baseline_movie = (record_path.parent / record["movie"]["path"]).resolve()
    assert digest(baseline_movie) == record["movie"]["sha256"]
    benchmark = summarize(BASELINE, baseline_movie)
    assert benchmark["checkpoints"]["8-4 water"]["frame"] == 16719
    assert benchmark["checkpoints"]["displayed axe"]["frame"] == 17868
    donors = {name: summarize(OUT / f"{name}-001", OUT / f"{name}.fm2") for name in DONORS}
    for name, result in donors.items():
        result["public_input_sha256"] = DONORS[name][2]
        result["elapsed_frames_saved_vs_R000"] = {
            route: benchmark["elapsed_frames"][route] - frame_count
            for route, frame_count in result["elapsed_frames"].items()
        }
    print(json.dumps(dict(baseline=benchmark, donors=donors), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
