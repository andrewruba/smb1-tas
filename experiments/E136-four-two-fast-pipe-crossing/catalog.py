#!/usr/bin/env python3
"""Check the fast stock NES 4-2 pipe crossing and later contact trials."""

from collections import Counter
import csv
import json

import brick
import near
import tall
from near import HERE, MOVIE_SHA, OUT, ROOT, digest


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def position(ram):
    x = ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256
    camera = ram[0x71A] * 256 + ram[0x71C]
    return dict(x=x, y=ram[0xCE], state=ram[0x1D], raw_speed=ram[0x57], camera=camera,
                separation=int(x) - camera, pointer=ram[0x750], entrance=ram[0x751])


def check(label, config):
    folder = OUT / f"{label}-001"
    manifest = folder / "run.json"
    run = read(manifest)
    assert run["status"] == "complete" and run["config"] == config
    assert run["counters"]["episodes"] == len(config["trials"]) + 1
    assert run["counters"]["control_replays"] == 1
    for name in ("trace.csv", "milestones.csv"):
        assert digest(folder / name) == run["outputs_sha256"][name]
    observations = list(rows(folder / "milestones.csv"))
    counts = Counter(f"{r['milestone_id']}/{r['frame']}" for r in observations if r["episode_id"] != "baseline")
    return folder, run, dict(manifest_sha256=digest(manifest), counters=run["counters"],
                             milestones=dict(sorted(counts.items()))), observations


def main():
    _, _, near_result, _ = check("near", near.config())
    _, _, right_result, _ = check("tall-right", tall.config())
    left, run, left_result, _ = check("tall-left", tall.config())
    brick_results = {}
    for seed in brick.SEEDS:
        _, _, item, poses = check(f"brick-{seed}", brick.plan(seed)[1])
        approaches = [dict(episode=r["episode_id"], **position(bytes.fromhex(r["ram_hex"])))
                      for r in poses if r["milestone_id"] == "source-approach" and r["episode_id"] != "baseline"]
        item["best_approach"] = max(approaches, key=lambda x: (x["separation"], x["x"]))
        item["qualifying"] = sum(x["separation"] >= 132 and x["x"] >= 1336.625 for x in approaches)
        brick_results[seed] = item
    movie = HERE / "candidates/full-speed-crossing.fm2"
    verified = OUT / "fceux-fast-001"
    report = read(verified / "validation.json")
    toolchain = read(ROOT / "toolchain.json")
    name = "hold31-coast00"
    assert report["status"] == "complete"
    assert digest(movie) == report["hashes"]["movie"] == run["candidate_sha256"][name + ".fm2"]
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert report["trace_sha256"] == digest(verified / "trace.csv")
    pinned = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in rows(verified / "trace.csv")}
    compared = [r for r in rows(left / "trace.csv") if r["episode_id"] == name]
    assert len(compared) == 43 and all(pinned[int(r["frame"])] == bytes.fromhex(r["ram_hex"]) for r in compared)
    return dict(parent_sha256=MOVIE_SHA, near=near_result, tall=dict(right=right_result, left=left_result),
                bricks=brick_results, replay=dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"],
                    matched_full_ram_observations=len(compared),
                    checkpoints={f: position(pinned[f]) for f in (7069, 7121, 7132)}))


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
