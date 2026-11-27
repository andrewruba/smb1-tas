#!/usr/bin/env python3
"""Summarize the NES foothold trials and check the selected FCEUX replays."""

import argparse
from collections import Counter
import csv
from hashlib import file_digest
import json

from follow import DEADLINE, SEEDS
from search import HERE, OUT


WATCH = {
    "x_page": 0x6D, "x": 0x86, "x_sub": 0x400, "y": 0xCE,
    "x_speed": 0x57, "y_speed": 0x9F, "x_absolute": 0x700, "x_force": 0x705,
    "facing": 0x33, "moving": 0x45, "state": 0x1D, "engine": 0x0E,
    "collision": 0x490, "side_timer": 0x785, "ud": 0x0B,
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def position(ram):
    return 256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256


def pose(row, ram):
    return dict(trial=row["episode_id"], frame=int(row["frame"]), position=position(ram),
                **{field: ram[address] for field, address in WATCH.items()})


def completed(name):
    output = OUT / name
    run = json.loads((output / "run.json").read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    for name in ("trace.csv", "milestones.csv"):
        assert digest(output / name) == run["outputs_sha256"][name]
    return output, run


def compare(directory, run, trial, replay, movie_name):
    output = OUT / replay
    report = json.loads((output / "validation.json").read_text())
    trace = {int(row["frame"]): row for row in rows(output / "trace.csv")}
    movie = HERE / "candidates" / movie_name
    assert report["status"] == "complete"
    assert digest(movie) == report["hashes"]["movie"] == run["candidate_sha256"][f"{trial}.fm2"]
    assert digest(output / "trace.csv") == report["trace_sha256"]
    checks = 0
    for raw in rows(directory / "trace.csv"):
        if raw["episode_id"] != trial:
            continue
        frame = int(raw["frame"])
        ram = bytes.fromhex(raw["ram_hex"])
        assert all(int(trace[frame][key]) == ram[address] for key, address in WATCH.items()), frame
        checks += 1
    assert checks > 0
    return dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"],
                frames=checks, checked_values=checks * len(WATCH))


def scout_result():
    folder, run = completed("scout-001")
    milestones = Counter()
    supporters = {}
    for row in rows(folder / "milestones.csv"):
        if row["episode_id"] == "baseline":
            continue
        milestones[row["milestone_id"]] += 1
        supporter = supporters.setdefault(row["episode_id"], {})
        supporter[row["milestone_id"]] = pose(row, bytes.fromhex(row["ram_hex"]))
    deep_trial = SEEDS["deep"][1]
    marker = supporters[deep_trial]["foot_correction"]
    support = supporters[deep_trial]["ground"]
    assert (marker["frame"], marker["position"], support["frame"], support["position"]) == (
        16164, 2421, 16168, 2423
    )
    return dict(
        source=run["source"], counters=run["counters"], milestones=dict(milestones),
        selected_seeds={seed: supporters[trial]["ground"] for seed, (_, trial, _) in SEEDS.items()},
        replays=compare(folder, run, deep_trial, "fceux-deep-ground-001", "early-deep-ground.fm2"),
    )


def follow_result(seed):
    folder, run = completed(f"follow-{seed}-001")
    events = Counter()
    for row in rows(folder / "milestones.csv"):
        if row["episode_id"] != "baseline":
            events[(row["milestone_id"], int(row["frame"]))] += 1
    positions = []
    for row in rows(folder / "trace.csv"):
        if int(row["frame"]) != DEADLINE or row["episode_id"] == "baseline":
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if ram[0x6D] == 9 and ram[0x0E] == 8 and ram[0xCE] == 64 and ram[0x1D] == 0:
            positions.append(pose(row, ram))
    with_down = [row for row in positions if row["ud"] & 4]
    return dict(
        source=run["source"], counters=run["counters"], deadline_top_supports=len(positions),
        best_deadline_support=max(positions, key=lambda row: row["position"], default=None),
        best_deadline_support_with_down=max(with_down, key=lambda row: row["position"], default=None),
        milestones={f"{kind}/{frame}": count for (kind, frame), count in sorted(events.items())},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screen", action="store_true")
    args = parser.parse_args()
    continuations = {seed: follow_result(seed) for seed in SEEDS}
    criterion = "best_deadline_support_with_down"
    best_seed, best = max(
        ((seed, result[criterion]) for seed, result in continuations.items() if result[criterion]),
        key=lambda entry: entry[1]["position"],
    )
    if args.screen:
        return dict(continuations=continuations, best_seed=best_seed, best=best)
    folder, run = completed(f"follow-{best_seed}-001")
    return dict(
        scout=scout_result(), continuations=continuations, best_seed=best_seed,
        best_replay=compare(folder, run, best["trial"], "fceux-closest-001", "closest-return.fm2"),
    )


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
