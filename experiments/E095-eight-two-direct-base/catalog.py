#!/usr/bin/env python3
"""Check the direct grabs, ending timings and original-start FCEUX observations."""

from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

from base import GROUPS, OUT
from timing import SEEDS


FIELDS = {"world": 0x75f, "level": 0x75c, "mode": 0x770, "task": 0x772,
          "engine": 0x0e, "x_page": 0x6d, "x": 0x86, "x_sub": 0x400,
          "x_speed": 0x57, "state": 0x1d, "y": 0xce, "camera_page": 0x71a,
          "camera_x": 0x71c, "game_timer_hundreds": 0x7f8, "game_timer_tens": 0x7f9,
          "game_timer_ones": 0x7fa, "fireworks": 0x6d7}
MOVIES = {"direct": ("j12366-neutral-left-right", 13227, "001"),
          "delayed": ("j12372-both-both-right", 13206, "002")}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def summary(path):
    report = json.loads((path / "run.json").read_text())
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    for name in ("milestones.csv", "trace.csv"):
        assert digest(path / name) == report["outputs_sha256"][name]
    events = [row for row in rows(path / "milestones.csv") if row["episode_id"] != "baseline"]
    return dict(commit=report["source"]["commit"], counters=report["counters"],
                outputs_sha256=report["outputs_sha256"],
                milestones=dict(Counter(row["milestone_id"] for row in events)),
                playable_eight_three=dict(sorted(Counter(row["frame"] for row in events
                                                          if row["milestone_id"] == "eight_three").items())))


def compare(name, trial, ready, attempt):
    direct = OUT / "timing-deep-high-001"
    native = json.loads((direct / "run.json").read_text())
    replay = OUT / f"fceux-{name}-{attempt}"
    report = json.loads((replay / "validation.json").read_text())
    retained = Path(__file__).with_name("candidates") / f"{name}.fm2"
    assert report["status"] == "complete" and report["world8_3_ready"] == ready
    assert report["hashes"]["movie"] == digest(retained) == native["candidate_sha256"][f"{trial}.fm2"]
    assert digest(replay / "trace.csv") == report["trace_sha256"]
    observed = {int(row["frame"]): row for row in rows(replay / "trace.csv")}
    snapshots = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(direct / "trace.csv")
                 if row["episode_id"] == trial}
    assert set(snapshots) == set(range(12366, 12379))
    events = {}
    for row in rows(direct / "milestones.csv"):
        if row["episode_id"] != trial:
            continue
        frame = int(row["frame"])
        ram = bytes.fromhex(row["ram_hex"])
        snapshots[frame] = ram
        events[row["milestone_id"]] = dict(frame=frame, y=ram[0xce], moving=ram[0x45],
                                            timer=100 * ram[0x7f8] + 10 * ram[0x7f9] + ram[0x7fa],
                                            fireworks=ram[0x6d7])
    for frame, ram in snapshots.items():
        assert all(ram[address] == int(observed[frame][field])
                   for field, address in FIELDS.items()), frame
    return dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"],
                comparisons=len(snapshots) * len(FIELDS), events=events)


def main():
    result = {"initial": {key: summary(OUT / f"base-{key}-001") for key in GROUPS},
              "timing": {key: summary(OUT / f"timing-{key}-001") for key in SEEDS},
              "fceux": {key: compare(key, *selection) for key, selection in MOVIES.items()}}
    assert min(int(frame) for run in result["timing"].values()
               for frame in run["playable_eight_three"]) == 13206
    return result


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
