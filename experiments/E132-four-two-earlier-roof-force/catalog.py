#!/usr/bin/env python3
"""Check clock, camera, and support for the 4-2 roof acceleration phases."""

import argparse
from collections import Counter
import csv
from hashlib import file_digest
import json
from pathlib import Path

from scout import MOVIE_SHA, OUT, ROOT, config, phases


HERE = Path(__file__).resolve().parent
NATIVE = OUT / "phase-001"
MOUTH_TICKS = 812 * 16 + 15


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def position(ram):
    assert ram[0x400] % 16 == 0
    return (256 * ram[0x6D] + ram[0x86]) * 16 + ram[0x400] // 16


def score(row):
    ram = bytes.fromhex(row["ram_hex"])
    x = position(ram)
    raw = ram[0x57] if ram[0x57] < 128 else ram[0x57] - 256
    frame = int(row["frame"])
    bound = x + sum(max(-40, raw - 2 * n) for n in range(1, 7710 - frame + 1))
    return dict(episode=row["episode_id"], frame=frame, x=x / 16, y=ram[0xCE],
                raw_speed=raw, force=ram[0x705], optimistic_x=bound / 16)


def native():
    manifest = NATIVE / "run.json"
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete" and report["config"] == config()
    assert report["counters"]["episodes"] == 913 and report["counters"]["control_replays"] == 1
    for name in ("trace.csv", "milestones.csv"):
        assert digest(NATIVE / name) == report["outputs_sha256"][name]
    seen, pairs = Counter(), Counter()
    expected_x = {7560: 12673, 7596: 14113, 7620: 15073}
    for line in rows(NATIVE / "trace.csv"):
        if line["episode_id"] == "baseline":
            continue
        frame, ram = int(line["frame"]), bytes.fromhex(line["ram_hex"])
        seen[frame] += 1
        assert (position(ram), ram[0xCE], ram[0x57], ram[0x1D]) == (expected_x[frame], 32, 40, 0), line["episode_id"]
        if frame >= 7596:
            assert (256 * ram[0x71A] + ram[0x71C], ram[0x6D6], ram[0x723]) == (770, 6, 1)
        if frame == 7620:
            pair = ram[0x705], ram[0x783]
            labels = line["episode_id"].split("-")
            assert pair == (int(labels[0][1:]), int(labels[1][1:]))
            pairs[pair] += 1
    assert seen == {frame: 912 for frame in expected_x}
    assert pairs == {pair: 12 for pair, _ in phases()}

    events = [row for row in rows(NATIVE / "milestones.csv") if row["episode_id"] != "baseline"]
    counts = Counter(f"{r['milestone_id']}/{r['frame']}" for r in events)
    supports = sorted((score(row) for row in events if row["milestone_id"] == "right-support"),
                      key=lambda support: (support["optimistic_x"], support["frame"], support["episode"]))
    best_by_frame = {}
    for support in supports:
        best_by_frame.setdefault(support["frame"], support)
    result = dict(parent_movie_sha256=MOVIE_SHA, manifest_sha256=digest(manifest),
                  outputs=report["outputs_sha256"], counters=report["counters"],
                  agreeing_geometry_by_frame=dict(seen), verified_force_timer_pairs=len(pairs),
                  milestone_counts=dict(sorted(counts.items())), best_by_frame=best_by_frame,
                  qualifying_supports=[support for support in supports if support["optimistic_x"] * 16 <= MOUTH_TICKS],
                  nearest_support=supports[0])
    return result, report


def pinned(support, manifest):
    episode = support["episode"]
    movie = HERE / "candidates/nearest-support.fm2"
    folder = OUT / "fceux-nearest-001"
    verify = json.loads((folder / "validation.json").read_text())
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert verify["status"] == "complete"
    assert verify["hashes"]["movie"] == digest(movie) == manifest["candidate_sha256"][episode + ".fm2"]
    assert verify["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert verify["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert verify["trace_sha256"] == digest(folder / "trace.csv")
    frames = {int(r["frame"]): r["ram_hex"] for r in rows(folder / "trace.csv")}
    compare = [r for name in ("trace.csv", "milestones.csv")
               for r in rows(NATIVE / name) if r["episode_id"] == episode]
    assert len(compare) == 5
    assert all(frames[int(row["frame"])] == row["ram_hex"] for row in compare)
    return dict(hashes=verify["hashes"], trace_sha256=verify["trace_sha256"],
                matching_full_ram_observations=len(compare))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--native", action="store_true")
    args = cli.parse_args()
    result, manifest = native()
    if not args.native:
        result["replay"] = pinned(result["nearest_support"], manifest)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
