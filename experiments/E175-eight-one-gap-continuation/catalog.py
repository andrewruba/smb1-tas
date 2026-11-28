#!/usr/bin/env python3
"""Reproduce compact native and pinned FCEUX evidence for the 8-1 repairs."""

from collections import Counter
import csv
from hashlib import file_digest
import json
from pathlib import Path

from scout import OUT, ROOT


HERE = Path(__file__).resolve().parent
BATCHES = (
    ("screen-001", "e8102-r8226-j0-a0", "running-gap", 71, "gap-crossed", (8101, 8102, 8235, 8318)),
    ("tail-001", "p8248-j8295-a1", "next-koopa", 66, "koopa-cleared", (8294, 8321, 8430, 11020)),
)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def csv_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def checkpoint(row):
    return {"frame": int(row["frame"]),
            "x": int(row["x_page"]) * 256 + int(row["x"]) + int(row["x_sub"]) / 256,
            **{name: int(row[name]) for name in ("world", "level", "engine", "state", "y", "speed")}}


def evidence(directory, episode, name, changed, event, frames):
    native = OUT / directory
    fceux = OUT / f"fceux-{name}-001"
    run = json.loads((native / "run.json").read_text())
    replay = json.loads((fceux / "validation.json").read_text())
    assert run["status"] == replay["status"] == "complete"
    assert run["distinct_movie_count"] == changed + 1
    assert run["counters"]["control_replays"] == 1
    movie = HERE / "candidates" / f"{name}.fm2"
    assert digest(movie) == replay["hashes"]["movie"] == run["candidate_sha256"][f"{episode}.fm2"]

    milestones = csv_rows(native / "milestones.csv")
    episodes = csv_rows(native / "episodes.csv")
    assert len(episodes) == changed + 1
    passing = Counter(int(row["frame"]) for row in milestones if row["milestone_id"] == event)
    splits = Counter(int(row["frame"]) for row in milestones if row["milestone_id"] == "eight-two-ready")
    lives = sum(not row["first_failure_frame"] for row in episodes if row["episode_id"] != "baseline")

    original_start_rows = {int(row["frame"]): row for row in csv_rows(fceux / "trace.csv")}
    if max(original_start_rows) == 11020:
        assert not any(row["world"] == "7" and row["level"] == "1" and row["engine"] == "8"
                       for row in original_start_rows.values())
    overlapping = [row for row in csv_rows(native / "trace.csv")
                   if row["episode_id"] == episode and int(row["frame"]) in original_start_rows]
    assert overlapping
    assert all(original_start_rows[int(row["frame"])]["ram_hex"] == row["ram_hex"] for row in overlapping)
    files = (movie, native / "run.json", native / "episodes.csv", native / "milestones.csv",
             native / "trace.csv", fceux / "trace.csv", fceux / "validation.json")
    return dict(changed_histories=changed, native_updates=run["counters"]["emulated_frames"],
                diagnostic=event, diagnostic_frames=dict(sorted(passing.items())),
                playable_eight_two=dict(sorted(splits.items())), survivors=lives,
                original_start_through=max(original_start_rows), matching_full_ram_samples=len(overlapping),
                checkpoints=[checkpoint(original_start_rows[frame]) for frame in frames],
                sha256={str(path.relative_to(ROOT)): digest(path) for path in files})


if __name__ == "__main__":
    print(json.dumps({batch[2]: evidence(*batch) for batch in BATCHES}, indent=2))
