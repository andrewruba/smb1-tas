#!/usr/bin/env python3
"""Check the raised-pipe controller batches against selected FCEUX replays."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from scout import BRANCH, DEADLINE, OUT, SEEDS, digest, seed_movie


HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence.json"


def read_rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def signed(value):
    return (value + 128) % 256 - 128


def pose(frame, ram):
    return dict(frame=frame, x=ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256,
                y=ram[0xCE], speed=signed(ram[0x57]), vertical_speed=signed(ram[0x9F]),
                cache=ram[0x700], force=ram[0x705], facing=ram[0x33], state=ram[0x1D],
                collision=ram[0x490], side_timer=ram[0x785], engine=ram[0x0E],
                effective_down=bool(ram[0x0B] & 4))


def summarize(seed):
    source = seed_movie(seed)
    folder = OUT / f"{seed}-001"
    manifest, trace = folder / "run.json", folder / "trace.csv"
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete" and report["hashes_sha256"]["movie"] == digest(source)
    assert report["counters"]["control_replays"] == 1
    milestones = folder / "milestones.csv"
    for path in (trace, milestones):
        assert digest(path) == report["outputs_sha256"][path.name]

    events = {kind: Counter() for kind in ("pipe-top", "pipe-entry", "fish-room")}
    baseline = {}
    early = []
    for row in read_rows(milestones):
        phase, frame = row["milestone_id"], int(row["frame"])
        episode = row["episode_id"]
        if episode == "baseline":
            baseline[phase] = frame
        else:
            events[phase][str(frame)] += 1
            if phase in ("pipe-entry", "fish-room") and frame <= (DEADLINE if phase == "pipe-entry" else 16353):
                early.append((phase, frame, episode))

    poses = {}
    jumps = 0
    for row in read_rows(trace):
        frame, episode = int(row["frame"]), row["episode_id"]
        if episode == "baseline" or frame not in (BRANCH + 1, DEADLINE):
            continue
        current = pose(frame, bytes.fromhex(row["ram_hex"]))
        if frame == BRANCH + 1:
            jumps += current["state"] == 1 and current["vertical_speed"] < 0
        elif current["engine"] in (3, 8) and current["effective_down"]:
            poses[episode] = current

    assert poses
    def rank(item):
        name, current = item
        return (current["engine"] == 3, current["y"] == 64 and current["state"] == 0,
                current["x"], -abs(current["y"] - 64), current["speed"], name)

    episode, closest = max(poses.items(), key=rank)
    movie = folder / "candidates" / f"{episode}.fm2"
    movie_sha = digest(movie)
    assert movie_sha == report["candidate_sha256"][movie.name]
    pinned = {}
    archive = OUT / f"fceux-{seed}-001"
    if archive.exists():
        validation = json.loads((archive / "validation.json").read_text())
        comparison = archive / "trace.csv"
        assert validation["status"] == "complete" and validation["hashes"]["movie"] == movie_sha
        assert digest(comparison) == validation["trace_sha256"]
        fceux = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in read_rows(comparison)}
        native = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in read_rows(trace)
                  if row["episode_id"] == episode}
        assert fceux.keys() >= native.keys() and all(fceux[frame] == ram for frame, ram in native.items())
        pinned = dict(trace_sha256=validation["trace_sha256"], settings=validation["hashes"],
                      matching_ram_updates=len(native),
                      observations=[pose(frame, fceux[frame]) for frame in
                                    (BRANCH, BRANCH + 1, DEADLINE - 1, DEADLINE, DEADLINE + 1)])

    return dict(changed=report["distinct_movie_count"] - 1, native_counters=report["counters"],
                config_sha256=report["hashes_sha256"]["config"],
                trace_sha256=report["outputs_sha256"][trace.name], baseline=baseline,
                milestones=events, earliest_qualifiers=sorted(early),
                accepted_jumps=jumps, closest_episode=episode, closest_movie_sha256=movie_sha,
                closest_on_deadline=closest, fceux=pinned)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--select", action="store_true")
    flags.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report = {seed: summarize(seed) for seed in SEEDS}
    if args.select:
        print(json.dumps(report, indent=2))
        return
    for seed, sample in report.items():
        assert sample["fceux"]["matching_ram_updates"] == 22
        assert digest(HERE / "candidates" / f"{seed}-footing.fm2") == sample["closest_movie_sha256"]
    if args.write:
        EVIDENCE.write_text(json.dumps(report, indent=2) + "\n")
    else:
        assert report == json.loads(EVIDENCE.read_text())
    print("Both raised-pipe batches and selected FCEUX observations match.")


if __name__ == "__main__":
    main()
