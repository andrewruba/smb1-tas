#!/usr/bin/env python3
"""Check the changed clip landing, transfer, and ordinary movement bound."""

from collections import Counter
import csv
import json

import bound
import nudge
import transfer
from nudge import HERE, OUT, ROOT, digest


SCOUT = "nnn-early-neutral"
TRANSFER = "p6815-a6-offset1"


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def point(frame, ram):
    x = bound.position(ram) / 16
    camera = 256 * ram[0x71A] + ram[0x71C]
    speed, force, cached, facing, moving, _, _ = bound.movement(ram)
    return dict(frame=frame, x=x, y=ram[0xCE], camera=camera, integer_separation=int(x) - camera,
                raw_speed=speed, force=force, cached_speed=cached, facing=facing, moving=moving,
                side_timer=ram[0x785], collision=ram[0x490], state=ram[0x1D],
                pointer=ram[0x750], entrance=ram[0x751])


def batch(label, config):
    folder = OUT / f"{label}-001"
    manifest = folder / "run.json"
    run = read(manifest)
    assert run["status"] == "complete" and run["config"] == config
    assert (run["distinct_movie_count"], run["counters"]["control_replays"]) == (len(config["trials"]) + 1, 1)
    for filename in ("trace.csv", "milestones.csv"):
        assert digest(folder / filename) == run["outputs_sha256"][filename]
    values = [(r["milestone_id"], dict(trial=r["episode_id"], **point(int(r["frame"]), bytes.fromhex(r["ram_hex"]))))
              for r in rows(folder / "milestones.csv") if r["episode_id"] != "baseline"]
    return dict(manifest_sha256=digest(manifest), counters=run["counters"], outputs=run["outputs_sha256"],
                milestone_counts=dict(Counter(name for name, _ in values))), run["candidate_sha256"], values


def overlap(label, trial, pinned, end):
    samples = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in rows(OUT / f"{label}-001/trace.csv")
               if r["episode_id"] == trial and int(r["frame"]) <= end}
    assert samples and all(pinned[frame] == ram and len(ram) == 2048 for frame, ram in samples.items())
    return len(samples)


def main():
    scouts = {seed: batch(seed, nudge.config()) for seed in nudge.SEEDS}
    carries = {seed: batch(f"carry-{seed}", transfer.config()) for seed in transfer.SEEDS}
    all_floors = [p for _, _, events in scouts.values() for name, p in events if name == "upper-floor"]
    earliest = min(p["frame"] for p in all_floors)
    early_floors = [p for p in all_floors if p["frame"] == earliest]
    fastest = max(early_floors, key=lambda p: p["x"])
    separated = max((p for p in early_floors if p["integer_separation"] >= 132), key=lambda p: p["x"])
    assert earliest == 6813 and (fastest["x"], fastest["integer_separation"]) == (494.625, 129)
    assert (separated["x"], separated["force"]) == (493.125, 120)
    approach = {seed: max((p for name, p in events if name == "source-approach"), key=lambda p: p["x"])
                for seed, (_, _, events) in carries.items()}
    assert [p["x"] for p in approach.values()] == [1335.4375, 1334.9375]

    folder = OUT / "fceux-transfer-001"
    report = read(folder / "validation.json")
    runtime = read(ROOT / "toolchain.json")
    assert report["status"] == "complete" and digest(bound.MOVIE) == report["hashes"]["movie"]
    assert report["hashes"]["movie"] == carries["phase3"][1][f"{TRANSFER}.fm2"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    trace = folder / "trace.csv"
    assert digest(trace) == report["trace_sha256"]
    pinned = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in rows(trace)}
    matches = dict(scout=overlap("phase3", SCOUT, pinned, 6813),
                   transfer=overlap("carry-phase3", TRANSFER, pinned, 7152))
    movement = read(OUT / "acceleration-bound.json")
    assert movement["source_trace_sha256"] == digest(trace)
    assert (movement["actual_x"], movement["upper_x"], movement["required_x"]) == (562.9375, 562.9375, 564.125)
    return dict(scouts={seed: found[0] for seed, found in scouts.items()},
                transfers={seed: found[0] for seed, found in carries.items()}, earliest_floor=fastest,
                earliest_separated=separated, source_approach=approach,
                independent_replay=dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"],
                                        overlaps=matches, checkpoints=[point(f, pinned[f]) for f in
                                                                     (6796, 6797, 6813, 6843, 7152)]),
                acceleration_bound=movement)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
