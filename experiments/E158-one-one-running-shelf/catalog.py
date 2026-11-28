#!/usr/bin/env python3
"""Check and compact the stock NES 1-1 shelf and exit observations."""

from collections import Counter
import csv
from hashlib import file_digest
import json
from pathlib import Path

from opening_motion import envelope


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E158"
NATIVE = LOCAL / "scout-001"
CHECKS = {
    "high": ("wall-high-jump", "l0-both-alternating-a694h7", (692, 693, 694, 703, 707)),
    "low": ("low-shelf", "l5-both-last-a692h10", (692, 708, 709, 710)),
    "exit": ("short-middle-hop", None, (730, 731, 732, 754, 765, 766)),
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def snapshots(path):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)}


def sample(ram):
    return dict(x=ram[0x86] + ram[0x400] / 256, y=ram[0xCE], raw_speed=ram[0x57],
                cached_speed=ram[0x700], state=ram[0x1D], engine=ram[0x0E])


def collect():
    manifest = NATIVE / "run.json"
    report = json.loads(manifest.read_text())
    trace = NATIVE / "trace.csv"
    milestones = NATIVE / "milestones.csv"
    assert report["status"] == "complete"
    for path in (trace, milestones):
        assert digest(path) == report["outputs_sha256"][path.name]
    assert report["counters"]["control_replays"] == 1
    assert report["counters"]["episodes"] == 799

    native = {episode: {} for _, episode, _ in CHECKS.values() if episode}
    for row in rows(trace):
        if row["episode_id"] in native:
            native[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    counts = Counter(r["milestone_id"] for r in rows(milestones) if r["episode_id"] != "baseline")
    assert counts == {"first-shelf": 361, "running-shelf": 90}
    evidence = dict(scout=dict(manifest_sha256=digest(manifest), source=report["source"],
                               counters=report["counters"], changed_milestones=dict(counts)),
                    pinned_replays={})

    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    engine_hash = toolchain["fceux"]["binary_sha256"]
    rom_hash = toolchain["baseline"]["rom_file_sha256"]
    for label, (candidate, episode, checkpoints) in CHECKS.items():
        folder = LOCAL / f"fceux-{label}-002" if label == "low" else LOCAL / f"fceux-{label}-001"
        validation = folder / "validation.json"
        measured = json.loads(validation.read_text())
        movie = HERE / f"candidates/{candidate}.fm2"
        assert measured["status"] == "complete"
        assert measured["hashes"]["emulator"] == engine_hash and measured["hashes"]["rom"] == rom_hash
        assert measured["hashes"]["movie"] == digest(movie)
        assert measured["trace_sha256"] == digest(folder / "trace.csv")
        observed = snapshots(folder / "trace.csv")
        overlap = {} if episode is None else native[episode]
        assert all(observed[frame] == ram for frame, ram in overlap.items())
        evidence["pinned_replays"][label] = dict(
            movie=str(movie.relative_to(HERE)), movie_sha256=digest(movie), episode=episode,
            frame_range=[min(observed), max(observed)], matching_full_ram_samples=len(overlap),
            validation_sha256=digest(validation), trace_sha256=measured["trace_sha256"],
            checkpoints={frame: sample(observed[frame]) for frame in checkpoints})

    folder = LOCAL / "fceux-full-002"
    measurement = folder / "measurement.json"
    timing = json.loads(measurement.read_text())
    trace = folder / "trace.csv"
    assert timing["status"] == "complete" and timing["full_completion"]
    assert timing["hashes"]["emulator"] == engine_hash and timing["hashes"]["rom"] == rom_hash
    assert timing["hashes"]["movie"] == evidence["pinned_replays"]["exit"]["movie_sha256"]
    assert timing["trace_sha256"] == digest(trace)
    section = {"world": "0", "level": "1", "mode": "1", "task": "3", "engine": "8",
               "area_type": "2", "entrance_page": "0"}
    playable = next(int(r["frame"]) for r in rows(trace) if all(r[k] == v for k, v in section.items()))
    surface = next(int(r["frame"]) for r in rows(trace)
                   if int(r["frame"]) > 766 and all(r[k] == v for k, v in
                   {"world": "0", "level": "0", "engine": "8", "area_type": "1",
                    "x_page": "10", "x": "56"}.items()))
    assert observed[766][0x0E] == 2 and observed[765][0x0E] == 8
    evidence["full_timing"] = dict(original_start=True, surface_control=surface, playable_one_two=playable,
        displayed_axe=timing["published_convention_frame"], events=timing["events"],
        measurement_sha256=digest(measurement), trace_sha256=timing["trace_sha256"],
        displayed_frame_image_sha256=digest(folder / f"frame-{timing['published_convention_frame']}.png"))
    evidence["clean_opening_envelope"] = envelope()
    return evidence


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
