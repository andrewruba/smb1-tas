#!/usr/bin/env python3
"""Summarize the 4-2 lower-stair jump and verify the replay witness."""

from collections import Counter
import csv
from hashlib import file_digest
import json
from pathlib import Path

from scout import BRANCH, END, OUT, ROOT, PARENT_SHA


HERE = Path(__file__).resolve().parent
WITNESS = "a1-l0c0-t0x0"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def snapshot(row):
    ram = bytes.fromhex(row["ram_hex"])
    return dict(frame=int(row["frame"]), x=ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256,
                y=ram[0xCE], raw_speed=int.from_bytes(ram[0x57:0x58], signed=True),
                cache=ram[0x700], state=ram[0x1D], collision=ram[0x490], side_timer=ram[0x785])


def replay(run, native):
    movie = HERE / "candidates" / "later-shallow-launch.fm2"
    pin = OUT / "fceux-later-shallow-launch-001"
    validation, trace = pin / "validation.json", pin / "trace.csv"
    report = json.loads(validation.read_text())
    tc = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == digest(movie) == run["candidate_sha256"][f"{WITNESS}.fm2"]
    assert report["hashes"]["emulator"] == tc["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == tc["baseline"]["rom_file_sha256"]
    observed = {int(row["frame"]): row for row in rows(trace)}
    assert list(observed) == list(native) == list(range(BRANCH, END + 1))
    assert all(row["ram_hex"] == observed[frame]["ram_hex"] for frame, row in native.items())
    return dict(movie_sha256=digest(movie), trace_sha256=digest(trace), validation_sha256=digest(validation),
                matching_full_ram_frames=len(native),
                checkpoints=[snapshot(observed[f]) for f in (7539, 7541, 7542, 7543, 7553, 7560)])


def collect():
    scout = OUT / "scout-001"
    manifest = scout / "run.json"
    run = json.loads(manifest.read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    milestones, trace = scout / "milestones.csv", scout / "trace.csv"
    assert all(digest(path) == run["outputs_sha256"][path.name] for path in (milestones, trace))
    counts = Counter(row["milestone_id"] for row in rows(milestones) if row["episode_id"] != "baseline")
    native, stops = {}, Counter()
    shallow = []
    for row in rows(trace):
        episode = row["episode_id"]
        if episode == "baseline":
            continue
        sample = snapshot(row)
        frame = sample["frame"]
        if episode == WITNESS:
            native[frame] = row
        if 37 <= sample["y"] <= 47:
            shallow.append((sample["x"], episode, sample))
        if sample["raw_speed"] == 0 and sample["collision"] == 254 and sample["side_timer"] == 16:
            stops[frame] += 1
    _, episode, deepest = max(shallow, key=lambda item: item[0])
    assert episode == WITNESS
    return dict(parent_sha256=PARENT_SHA, native_manifest_sha256=digest(manifest), native_trace_sha256=digest(trace),
                changed_histories=run["distinct_movie_count"] - 1, emulated_updates=run["counters"]["emulated_frames"],
                milestones=dict(counts), initial_side_stops={f: stops[f] for f in (7542, 7543)},
                deepest_shallow_pose=deepest, pinned_replay=replay(run, native))


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
