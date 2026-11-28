#!/usr/bin/env python3
"""Check how many slow foot samples the observed stock NES Bill bounces permit."""

import csv
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments/E160/gap-001"
sys.path.insert(0, str(ROOT / "experiments/E127-one-one-flag-contact-model"))
from screen import digest, move_y, signed  # noqa: E402


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def vertical(ram):
    return ram[0xCE], signed(ram[0x9F]), ram[0x433], ram[0x416]


def collect():
    manifest = json.loads((LOCAL / "run.json").read_text())
    model_inputs = list(rows(LOCAL / "milestones.csv"))
    assert manifest["status"] == "complete" and len(model_inputs) == 385
    assert all(r["milestone_id"] == "gap-bill-bounce" for r in model_inputs)
    assert digest(LOCAL / "trace.csv") == manifest["outputs_sha256"]["trace.csv"]
    assert digest(LOCAL / "milestones.csv") == manifest["outputs_sha256"]["milestones.csv"]
    contacts = {r["episode_id"]: (int(r["frame"]), bytes.fromhex(r["ram_hex"])) for r in model_inputs}
    comparisons = 0
    for row in rows(LOCAL / "trace.csv"):
        entry = contacts.get(row["episode_id"])
        if entry is None:
            continue
        first, observation = entry
        frame = int(row["frame"])
        if not first < frame <= first + 6:
            continue
        predicted = vertical(observation)
        for _ in range(frame - first):
            predicted = move_y(*predicted, observation[0x709])
        assert predicted == vertical(bytes.fromhex(row["ram_hex"])), (row["episode_id"], frame)
        comparisons += 1
    assert comparisons == 6 * len(contacts)

    best = 0
    distinct = set()
    for _, ram in contacts.values():
        pose = vertical(ram)
        gravity = ram[0x709]
        assert pose[1] == -3 and gravity == ram[0x70A]
        distinct.add((pose, gravity))
        invalid_samples = 0
        for _ in range(64):
            pose = move_y(*pose, gravity)
            y, speed, _, _ = pose
            if y >= 192 and speed >= 0:
                break
            if 181 <= y <= 191 and speed >= 0:
                invalid_samples += 1
        best = max(best, invalid_samples)
    max_x = 3284.4375 + best - 1
    return dict(checked_saved_updates=comparisons, measured_contacts=len(contacts),
                distinct_vertical_contacts=len(distinct), max_invalid_foot_samples=best,
                optimistic_x_before_ground=max_x, head_probe_x=3288, shortfall=3288 - max_x)


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
