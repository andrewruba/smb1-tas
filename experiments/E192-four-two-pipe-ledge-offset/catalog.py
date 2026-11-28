#!/usr/bin/env python3
"""Summarize the 4-2 ledge inputs and verify the two selected replays."""

from collections import Counter
import json
from pathlib import Path

from ledge import OUT, ROOT, SCOUT_END, contacts, digest, point, rows


HERE = Path(__file__).resolve().parent
FIRST = 7077
WITNESSES = {
    "left": ("west-ledge-support", "a1-b7070x14-c2", (7085, 7086, 7100)),
    "right": ("tall-pipe-side", "a1-b7070x6-c0", (7085, 7086, 7091, 7092, 7100)),
}


def signed(value):
    return value - 256 if value >= 128 else value


def snapshot(row):
    x, camera, frame, ram = point(row)
    return dict(frame=frame, x=x, y=ram[0xCE], y_speed=signed(ram[0x9F]),
                raw_speed=signed(ram[0x57]), state=ram[0x1D], camera=camera,
                separation=int(x) - camera, side_timer=ram[0x785])


def replay(name, episode, frames, run, native, first=FIRST):
    folder = OUT / f"fceux-{name}-001"
    movie = HERE / "candidates" / f"{name}.fm2"
    trail = folder / "trace.csv"
    validation = folder / "validation.json"
    report = json.loads(validation.read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trail)
    assert report["hashes"]["movie"] == digest(movie) == run["candidate_sha256"][f"{episode}.fm2"]
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    recorded = {int(row["frame"]): row for row in rows(trail)}
    assert list(native) == list(recorded) == list(range(first, SCOUT_END + 1))
    assert all(row["ram_hex"] == recorded[frame]["ram_hex"] for frame, row in native.items())
    return dict(movie=str(movie.relative_to(HERE)), sha256=digest(movie), episode=episode,
                validation_sha256=digest(validation), trace_sha256=digest(trail),
                matching_full_ram_frames=len(native), checkpoints=[snapshot(recorded[frame]) for frame in frames])


def measure(seed):
    name, episode, frames = WITNESSES[seed]
    folder = OUT / f"scout-{seed}-001"
    manifest = folder / "run.json"
    run = json.loads(manifest.read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    milestone_file, trace = folder / "milestones.csv", folder / "trace.csv"
    assert all(digest(path) == run["outputs_sha256"][path.name] for path in (milestone_file, trace))
    events = [row for row in rows(milestone_file) if row["episode_id"] != "baseline"]
    support = {row["episode_id"]: snapshot(row) for row in events if row["milestone_id"] == "ledge-support"}
    end = [snapshot(row) for row in events if row["milestone_id"] == "live-end"]
    native, pre_support = {}, []
    descending = 0
    for row in rows(trace):
        candidate = row["episode_id"]
        if candidate == "baseline":
            continue
        sample = snapshot(row)
        frame = sample["frame"]
        if 1204 <= int(sample["x"]) <= 1224 and 117 <= sample["y"] <= 127 and sample["y_speed"] >= 0:
            descending += 1
        if candidate == episode:
            native[frame] = row
        if frame == support[candidate]["frame"] - 1:
            pre_support.append((sample["y"], sample["y_speed"]))
    assert len(support) == len(end) == len(pre_support) == run["distinct_movie_count"] - 1
    return dict(folder=folder.name, manifest_sha256=digest(manifest), trace_sha256=digest(trace),
                changed_histories=len(support), emulated_updates=run["counters"]["emulated_frames"],
                milestones=dict(Counter(row["milestone_id"] for row in events)),
                support_frames=dict(sorted(Counter(sample["frame"] for sample in support.values()).items())),
                pre_support_y_and_speed={f"{y}/{speed}": count for (y, speed), count in sorted(Counter(pre_support).items())},
                westernmost_support=min(support.values(), key=lambda sample: sample["x"]),
                raw_low_pose_snapshots=descending,
                best_end_separation=max(sample["separation"] for sample in end),
                replay=replay(name, episode, frames, run, native))


if __name__ == "__main__":
    assert not list(contacts())
    print(json.dumps({seed: measure(seed) for seed in WITNESSES}, indent=2))
