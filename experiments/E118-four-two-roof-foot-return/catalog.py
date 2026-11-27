#!/usr/bin/env python3
"""Check the archived controller trials and pinned roof-corner replays."""

from collections import Counter
import csv
from hashlib import file_digest
import json

from scout import HERE, OUT, config


REPLAYS = {
    "two-west-corrections": ("early", "witness-right-two", (7653, 7654, 7655, 7666)),
    "earliest-pipe-support": ("late", "b7626-f56-d4-a1", (7657, 7660, 7710)),
    "capped-fall-coast": ("early", "capped-neutral", (7660, 7670, 7684, 7710, 7712)),
}


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def point(frame, ram):
    raw = ram[0x57]
    return dict(frame=frame, x=256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256,
                y=ram[0xCE], raw_x=raw if raw < 128 else raw - 256, x_force=ram[0x705],
                moving=ram[0x45], side_timer=ram[0x785], engine=ram[0x0E],
                world=ram[0x75F], destination=ram[0x750], entrance=ram[0x751])


def samples(path, trial=None):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)
            if trial is None or row["episode_id"] == trial}


def batch(group, histories, advances):
    folder = OUT / f"{group}-001"
    path = folder / "run.json"
    run = json.loads(path.read_text())
    assert run["status"] == "complete" and run["config"] == config(group)
    counters = run["counters"]
    assert (counters["episodes"], counters["control_replays"], counters["emulated_frames"],
            counters["comparison_frames"]) == (histories + 1, 1, advances, 69)
    for name in ("trace.csv", "milestones.csv"):
        assert digest(folder / name) == run["outputs_sha256"][name]
    counts, new_supports = Counter(), []
    for row in rows(folder / "milestones.csv"):
        trial, event = row["episode_id"], row["milestone_id"]
        if trial == "baseline":
            continue
        counts[event] += 1
        if event in ("pipe-support", "low-support") and trial != "capped-neutral":
            pos = point(int(row["frame"]), bytes.fromhex(row["ram_hex"]))
            projection = pos["x"] - 2.5 * (7710 - pos["frame"])
            new_supports.append(dict(trial=trial, projected_x_7710=projection, **pos))
    best = min(new_supports, key=lambda row: row["projected_x_7710"], default=None)
    return dict(manifest_sha256=digest(path), source=run["source"], counters=counters,
                counts=dict(sorted(counts.items())), best_new_support=best,
                hashes=run["hashes_sha256"], outputs_sha256=run["outputs_sha256"])


def verify(label, group, trial, frames):
    native = OUT / f"{group}-001"
    folder = OUT / f"fceux-{label}-001"
    report = json.loads((folder / "validation.json").read_text())
    manifest = json.loads((native / "run.json").read_text())
    movie_hash = digest(HERE / "candidates" / f"{label}.fm2")
    assert movie_hash == report["hashes"]["movie"] == manifest["candidate_sha256"][f"{trial}.fm2"]
    assert report["status"] == "complete" and digest(folder / "trace.csv") == report["trace_sha256"]
    pinned = samples(folder / "trace.csv")
    compare = samples(native / "trace.csv", trial)
    assert len(compare) == 11 and all(len(ram) == 2048 and pinned[f] == ram for f, ram in compare.items())
    pipe_latch = next((f for f, ram in pinned.items()
                       if (ram[0x0E], ram[0x75F], ram[0x750], ram[0x751]) == (3, 7, 48, 0)), None)
    return dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"], pipe_latch=pipe_latch,
                matching_ram_frames=len(compare), checkpoints=[point(f, pinned[f]) for f in frames])


def main():
    batches = {"early": batch("early", 744, 59071), "late": batch("late", 840, 65695)}
    assert batches["early"]["best_new_support"] is None
    assert batches["late"]["best_new_support"]["projected_x_7710"] == 819.25
    replays = {label: verify(label, *definition) for label, definition in REPLAYS.items()}
    assert [replay["pipe_latch"] for replay in replays.values()] == [None, None, 7712]
    control = samples(OUT / "early-001/trace.csv", "witness-left")
    comparison = [point(f, control[f]) for f in (7653, 7654, 7655, 7666)]
    witness = replays["two-west-corrections"]["checkpoints"]
    assert [a["x"] - b["x"] for a, b in zip(comparison, witness)] == [0, 1.9375, 3.9375, 0]
    return dict(batches=batches, replays=replays, native_left_control=comparison)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
