#!/usr/bin/env python3
"""Check the earlier-jump and loaded-brick movement evidence."""

import csv
import json

import scout
from scout import HERE, MOVIE_SHA, OUT, ROOT, digest


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def point(ram):
    return dict(x=ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256, y=ram[0xCE],
                vertical_raw=ram[0x9F], horizontal_raw=ram[0x57],
                state=ram[0x1D], collision=ram[0x490])


def main():
    folder = OUT / "corner-001"
    manifest = folder / "run.json"
    run = read(manifest)
    assert run["status"] == "complete" and run["config"] == scout.config()
    assert run["counters"]["episodes"] == 650 and run["counters"]["control_replays"] == 1
    for name in ("trace.csv", "milestones.csv"):
        assert digest(folder / name) == run["outputs_sha256"][name]
    events = list(rows(folder / "milestones.csv"))
    assert len(events) == 3 and all(row["episode_id"] == "baseline" for row in events)
    movie = HERE / "candidates/earlier-head-contact.fm2"
    source = OUT / "fceux-head-001"
    report = read(source / "validation.json")
    toolchain = read(ROOT / "toolchain.json")
    assert report["status"] == "complete"
    assert report["hashes"]["movie"] == digest(movie) == run["candidate_sha256"]["exact-6771.fm2"]
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert report["trace_sha256"] == digest(source / "trace.csv")
    pinned = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in rows(source / "trace.csv")}
    compared = [r for r in rows(folder / "trace.csv") if r["episode_id"] == "exact-6771"]
    assert len(compared) == 32 and all(pinned[int(r["frame"])] == bytes.fromhex(r["ram_hex"]) for r in compared)
    apex = point(pinned[6778])
    assert (apex["x"], apex["y"], apex["vertical_raw"], pinned[6777][0x9F]) == (453, 140, 0, 252)
    model_path = OUT / "clearance.json"
    model = read(model_path)
    assert model["maximum_x"] == model["parent_x"] == 473.6875
    return dict(parent_movie_sha256=MOVIE_SHA,
                native=dict(manifest_sha256=digest(manifest), counters=run["counters"]),
                replay=dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"],
                            matched_full_ram_observations=len(compared),
                            points={f: point(pinned[f]) for f in (6777, 6778, 6785, 6843)}),
                clearance=dict(sha256=digest(model_path),
                               **{key: value for key, value in model.items() if key != "first_twelve"}))


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
