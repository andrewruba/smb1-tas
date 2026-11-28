#!/usr/bin/env python3
"""Verify stock NES 4-2 brick-strip observations and pinned controller replays."""

from collections import Counter
import csv
import json

from scout import OUT, ROOT, digest


HERE = ROOT / "experiments/E166-four-two-interrupted-strip-jump"
BATCHES = {"held": 679, "earlier": 679, "held-late": 200, "earlier-late": 200}


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def read(path):
    return json.loads(path.read_text())


def pose(row):
    ram = bytes.fromhex(row["ram_hex"])
    x = ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256
    camera = ram[0x71A] * 256 + ram[0x71C]
    return dict(episode=row.get("episode_id"), frame=int(row["frame"]), x=x, y=ram[0xCE],
                raw_speed=int.from_bytes(ram[0x57:0x58], signed=True), camera=camera,
                integer_separation=int(x) - camera, side_timer=ram[0x785], collision=ram[0x490])


def run(name):
    folder = OUT / f"{name}-001"
    report = read(folder / "run.json")
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    return folder, report


def batch(name, expected):
    folder, report = run(name)
    path = folder / "milestones.csv"
    assert report["counters"]["episodes"] == expected + 1
    assert digest(path) == report["outputs_sha256"][path.name]
    events = list(rows(path))
    ends = [pose(row) for row in events if row["milestone_id"] == "live-end"]
    control, = (point for point in ends if point["episode"] == "baseline")
    changed = [point for point in ends if point["episode"] != "baseline"]
    interrupted = [point for point in changed if not point["episode"].startswith("r0-")]
    assert len(changed) == expected
    qualifies = sum(point["integer_separation"] >= 132 and point["x"] >= 911.625 for point in changed)
    assert qualifies == 0
    return dict(source=report["source"], changed_histories=expected,
                milestones=dict(Counter(row["milestone_id"] for row in events)), qualifying=qualifies,
                baseline_end=control, largest_changed_separation=max(p["integer_separation"] for p in changed),
                largest_interrupted_separation=max(p["integer_separation"] for p in interrupted),
                milestone_sha256=digest(path))


def replay(name, archive, episode, frames):
    folder, report = run(name)
    trace = folder / "trace.csv"
    assert digest(trace) == report["outputs_sha256"][trace.name]
    native = {int(row["frame"]): row["ram_hex"] for row in rows(trace) if row["episode_id"] == episode}
    movie = HERE / "candidates" / ("early-floor.fm2" if archive == "early" else "late-release.fm2")
    pinned = OUT / f"fceux-{archive}-001"
    measurement = read(pinned / "validation.json")
    toolchain = read(ROOT / "toolchain.json")
    assert measurement["status"] == "complete"
    assert measurement["hashes"]["movie"] == report["candidate_sha256"][f"{episode}.fm2"] == digest(movie)
    assert measurement["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert measurement["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert digest(pinned / "trace.csv") == measurement["trace_sha256"]
    samples = {int(row["frame"]): row for row in rows(pinned / "trace.csv")}
    assert len(native) == 41 and all(samples[frame]["ram_hex"] == ram for frame, ram in native.items())
    return dict(movie=str(movie.relative_to(HERE)), episode=episode, movie_sha256=digest(movie),
                trace_sha256=measurement["trace_sha256"], matching_ram_samples=len(native),
                observations=[pose(samples[frame]) for frame in frames])


if __name__ == "__main__":
    outputs = {name: batch(name, count) for name, count in BATCHES.items()}
    witnesses = [replay("earlier", "early", "r1-n1-a0-b0", (6938, 6944, 6982)),
                 replay("held-late", "late", "r10-n2-a2-b3", (6938, 6947, 6958, 6982))]
    print(json.dumps(dict(batches=outputs, pinned_replays=witnesses), indent=2))
