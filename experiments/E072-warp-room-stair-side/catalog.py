#!/usr/bin/env python3
"""Validate the bounded E072 trial archive and summarize measured contacts."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT / "local/experiments/E072/stair-side-001"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open() as source:
        yield from csv.DictReader(source)


def point(row, frame_field, ram_field):
    ram = bytes.fromhex(row[ram_field])
    x = 256 * ram[0x6D] + ram[0x86] + (ram[0x400] >> 4) / 16
    return dict(episode=row["episode_id"], frame=int(row[frame_field]), x=x, y=ram[0xCE],
                pose=ram[0x1D], speed=ram[0x57], engine=ram[0x0E],
                side_timer=ram[0x785], warp_control=ram[0x6D6])


def collect():
    definition = json.loads((HERE / "definition.json").read_text())
    report = json.loads((RUN / "run.json").read_text())
    for path, checksum in definition["sha256"].items():
        assert digest(ROOT / path) == checksum, path
    for path, checksum in report["outputs_sha256"].items():
        assert digest(RUN / path) == checksum, path
    assert report["status"] == "complete"
    assert report["distinct_movie_count"] == definition["distinct_movies"]
    assert report["counters"]["episodes"] == definition["specified_histories"] + 1
    assert report["counters"]["control_replays"] == 1

    counts = Counter(row["milestone_id"] for row in rows(RUN / "milestones.csv"))
    assert counts == {"side_contact": 199, "stair_top_support": 55}
    traces = [point(r, "frame", "ram_hex") for r in rows(RUN / "trace.csv")]
    terminal = [point(r, "end_frame", "terminal_ram_hex") for r in rows(RUN / "episodes.csv")]
    sample = traces + terminal
    furthest = {
        f"y_at_least_{y}": max((r for r in sample if r["y"] >= y and r["engine"] == 8),
                              key=lambda row: row["x"])
        for y in (48, 64)
    }
    assert [s["x"] for s in furthest.values()] == [758.1875, 741.875]
    baseline = next(r for r in terminal if r["episode"] == "baseline")
    assert (baseline["x"], baseline["y"], baseline["speed"]) == (837.0625, 32, 40)
    contacts = [r for r in traces if r["episode"] == "j7527-h14-left7542-h12"
                and 7552 <= r["frame"] <= 7556]
    return dict(counters=report["counters"], distinct_movies=report["distinct_movie_count"],
                milestones=dict(counts), furthest_diagnostic_samples=furthest,
                selected_roof_contact=contacts, baseline_terminal=baseline)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    dest = HERE / "evidence.json"
    payload = json.dumps(collect(), indent=2) + "\n"
    if args.write:
        dest.write_text(payload)
    else:
        assert dest.read_text() == payload
    print("E072 compact contact evidence matches the pinned input test.")
