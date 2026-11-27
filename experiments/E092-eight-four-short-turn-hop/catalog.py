#!/usr/bin/env python3
"""Check the two original-start FCEUX observations and summarize E092."""

from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

from pipe import SEEDS
from pivot import OUT, PARENTS


HERE = Path(__file__).resolve().parent
PIVOT_ID = SEEDS["early"][1]
RETURN_ID = "j16535-left-h6-coast3"
FIELDS = {"x_page": 0x6d, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57,
          "x_force": 0x705, "y": 0xce, "engine": 0x0e, "area_pointer": 0x750,
          "entrance_page": 0x751, "camera_page": 0x71a, "camera_x": 0x71c}
PIVOT_FIELDS = {**FIELDS, "state": 0x1d, "facing": 0x33, "moving": 0x45,
                "x_absolute": 0x700, "y_speed": 0x9f}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def summarize(run_path):
    info = json.loads((run_path / "run.json").read_text())
    assert info["status"] == "complete" and info["counters"]["control_replays"] == 1
    for name in ("milestones.csv", "trace.csv"):
        assert digest(run_path / name) == info["outputs_sha256"][name]
    counts = Counter((row["milestone_id"], row["frame"])
                     for row in rows(run_path / "milestones.csv"))
    return dict(commit=info["source"]["commit"],
                changed_histories=info["counters"]["episodes"] - 1,
                counts=info["counters"], observations_sha256=info["outputs_sha256"],
                milestones_by_frame={f"{name}@{frame}": count
                                     for (name, frame), count in sorted(counts.items())})


def compare(replay, report_name, run, trial, retained, fields, frames, reported):
    report = json.loads((replay / report_name).read_text())
    native_run = json.loads((run / "run.json").read_text())
    movie = HERE / "candidates" / retained
    assert report["status"] == "complete"
    assert report["hashes"]["movie"] == digest(movie)
    assert report["hashes"]["movie"] == native_run["candidate_sha256"][f"{trial}.fm2"]
    assert report["trace_sha256"] == digest(replay / "trace.csv")
    replay_rows = {int(row["frame"]): row for row in rows(replay / "trace.csv")}
    checked = set()
    for row in rows(run / "trace.csv"):
        frame = int(row["frame"])
        if row["episode_id"] != trial or frame not in frames:
            continue
        snapshot = bytes.fromhex(row["ram_hex"])
        assert all(int(replay_rows[frame][field]) == snapshot[address]
                   for field, address in fields.items()), frame
        checked.add(frame)
    assert checked == set(frames)
    sample_fields = ("x_page", "x", "x_sub", "y", "x_speed", "x_force", "engine",
                     "area_pointer", "entrance_page")
    samples = {frame: {field: int(replay_rows[frame][field]) for field in sample_fields}
               for frame in reported}
    return dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"],
                compared_values=len(checked) * len(fields), samples=samples)


def main():
    result = {"pivots": {key: summarize(OUT / f"pivot-{key}-001") for key in PARENTS},
              "returns": {key: summarize(OUT / f"pipe-{key}-001") for key in SEEDS}}
    result["fceux_pivot"] = compare(OUT / "fceux-pivot-001", "validation.json",
                                   OUT / "pivot-e066-001", PIVOT_ID, "pivot.fm2", PIVOT_FIELDS,
                                   range(16520, 16535), (16510, 16512, 16532, 16533))
    result["fceux_return"] = compare(OUT / "fceux-return-001", "measurement.json",
                                    OUT / "pipe-later-brake-001", RETURN_ID, "return.fm2", FIELDS,
                                    range(16544, 16551), (16534, 16543, 16544, 16548, 16552, 16722))
    assert result["fceux_return"]["samples"][16552]["engine"] == 3
    measured = json.loads((OUT / "fceux-return-001/measurement.json").read_text())
    assert measured["underwater_ready_frame"] == 16722
    return result


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
