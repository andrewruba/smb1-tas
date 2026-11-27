#!/usr/bin/env python3
"""Catalog stock NES left-swimming fish and verify pinned replays."""

from collections import Counter
import csv
from hashlib import file_digest
import json

from contact import SEEDS
from scout import OUT, HERE, MOVIES


REPLAYS = {
    "early": ("next", "early-left-fish.fm2"),
    "late": ("late", "late-left-fish.fm2"),
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def completed(label):
    directory = OUT / f"{label}-001"
    run = json.loads((directory / "run.json").read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    for file_name in ("trace.csv", "milestones.csv"):
        assert digest(directory / file_name) == run["outputs_sha256"][file_name]
    return directory, run


def signed(value):
    return value - 256 if value >= 128 else value


def checkpoint(row):
    ram = bytes.fromhex(row["ram_hex"])
    x = ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256
    fish_x = ram[0x71] * 256 + ram[0x8A] + ram[0x404] / 256
    return dict(
        trial=row["episode_id"], frame=int(row["frame"]), x=x, y=ram[0xCE],
        speed=signed(ram[0x57]), camera=ram[0x71A] * 256 + ram[0x71C],
        pointer=ram[0x750], entrance=ram[0x751],
        fish_x=fish_x, fish_y=ram[0xD2], fish_speed=signed(ram[0x5B]),
        fish_direction=ram[0x49], fish_state=ram[0x21],
    )


def verify_replay(directory, run, group, trial, retained):
    replay = OUT / f"fceux-{group}-birth-001"
    result = json.loads((replay / "validation.json").read_text())
    assert result["status"] == "complete"
    assert digest(replay / "trace.csv") == result["trace_sha256"]
    assert digest(HERE / "candidates" / retained) == result["hashes"]["movie"]
    assert result["hashes"]["movie"] == run["candidate_sha256"][f"{trial}.fm2"]
    recorded = {int(row["frame"]): row["ram_hex"] for row in rows(replay / "trace.csv")}
    comparisons = 0
    for row in rows(directory / "trace.csv"):
        if row["episode_id"] == trial:
            assert row["ram_hex"] == recorded[int(row["frame"])], row["frame"]
            comparisons += 1
    assert comparisons > 0
    return dict(hashes=result["hashes"], trace_sha256=result["trace_sha256"],
                comparison_frames=comparisons, compared_values=2048 * comparisons)


def scouts():
    batches = {}
    for group in MOVIES:
        directory, run = completed(f"scout-{group}")
        births = [checkpoint(row) for row in rows(directory / "milestones.csv")
                  if row["episode_id"] != "baseline"]
        assert all(point["speed"] == 0 and point["fish_speed"] == -14
                   and point["fish_direction"] == 2 and point["fish_y"] == 248 for point in births)
        replay_seed, retained = REPLAYS[group]
        chosen = SEEDS[replay_seed][1]
        batches[group] = dict(
            source=run["source"], counters=run["counters"],
            birth_counts=dict(sorted(Counter(point["frame"] for point in births).items())),
            seeds={label: next(p for p in births if p["trial"] == seed[1])
                   for label, seed in SEEDS.items() if seed[0] == group},
            verified=verify_replay(directory, run, group, chosen, retained),
        )
    return batches


def contacts():
    batches = {}
    for group in SEEDS:
        directory, run = completed(f"contact-{group}")
        counts = Counter()
        loaded = []
        for row in rows(directory / "milestones.csv"):
            if row["episode_id"] != "baseline":
                counts[row["milestone_id"]] += 1
                if row["milestone_id"] == "water_loaded":
                    loaded.append(checkpoint(row))
        leader = min(loaded, key=lambda p: (p["frame"], p["x"]), default=None)
        if leader:
            leader["optimistic_x_on_16548"] = leader["x"] - 2.5 * (16548 - leader["frame"])
        batches[group] = dict(source=run["source"], counters=run["counters"],
                              milestones=dict(counts), first_load=leader)
    return batches


if __name__ == "__main__":
    print(json.dumps(dict(scout=scouts(), contact=contacts()), indent=2))
