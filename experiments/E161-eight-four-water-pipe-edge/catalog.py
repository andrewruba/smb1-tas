#!/usr/bin/env python3
"""Verify and compact the stock NES 8-4 pipe-edge observations."""

from collections import Counter
import json
from pathlib import Path

from final_edge import collect as final_bound
from geometry import ROOT, collect as water_bound, digest, rows


HERE = Path(__file__).resolve().parent
OUT = ROOT / "local/experiments/E161"
EPISODE = "a0-l16749n9-s0"


def sample(ram):
    return dict(x=ram[0x86] + ram[0x400] / 256, y=ram[0xCE],
                raw_speed=ram[0x57] if ram[0x57] < 128 else ram[0x57] - 256,
                collision=ram[0x490], side_timer=ram[0x785])


def collect():
    native = OUT / "edge-001"
    manifest = native / "run.json"
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete"
    assert report["counters"]["episodes"] == 856 and report["counters"]["control_replays"] == 1
    trace, milestones = native / "trace.csv", native / "milestones.csv"
    for path in (trace, milestones):
        assert digest(path) == report["outputs_sha256"][path.name]
    events = list(rows(milestones))
    counts = Counter(row["milestone_id"] for row in events)
    assert counts == {"low-east-departure": 253, "east-side-correction": 124}
    corrections = [row for row in events if row["milestone_id"] == "east-side-correction"]
    assert all(row["episode_id"].startswith("a0-") for row in corrections)
    assert min(int(row["frame"]) for row in corrections) == 16763
    traced = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)
              if row["episode_id"] == EPISODE}

    pinned = OUT / "fceux-corner-001"
    validation = pinned / "validation.json"
    measured = json.loads(validation.read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    movie = HERE / "candidates/east-corner.fm2"
    assert measured["status"] == "complete" and measured["hashes"]["movie"] == digest(movie)
    assert measured["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert measured["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert measured["trace_sha256"] == digest(pinned / "trace.csv")
    saved = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(pinned / "trace.csv")}
    assert list(saved) == list(range(16742, 16790)) and saved == traced
    pinch = {frame: sample(saved[frame]) for frame in range(16761, 16765)}
    assert [point["x"] for point in pinch.values()] == [77.125, 77.9375, 78.9375, 78.9375]
    assert all(pinch[f]["collision"] == 253 and pinch[f]["side_timer"] == 16 for f in (16762, 16763))

    return dict(native=dict(source=report["source"], manifest_sha256=digest(manifest),
                            counters=report["counters"], events=dict(counts)),
                replay=dict(episode=EPISODE, movie=str(movie.relative_to(HERE)), movie_sha256=digest(movie),
                            matching_full_ram_frames=len(saved), validation_sha256=digest(validation),
                            trace_sha256=measured["trace_sha256"], checkpoints=pinch),
                water_edge_bound=water_bound(), final_room_edge_bound=final_bound())


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
