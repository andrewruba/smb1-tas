#!/usr/bin/env python3
"""Build compact evidence from the E089 gameplay trials and replays."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json

from search import HERE, OUT


BATCHES = {"first-jumps": 128, "transfer-left": 256, "transfer-right": 256,
           "transfer-later-left": 192, "transfer-lip": 64, "late-pipe-220": 672,
           "late-pipe-248": 672, "early-takeoff-220": 640, "early-takeoff-248": 640}
FIELDS = {
    "world": 0x75f, "level": 0x75c, "mode": 0x770, "task": 0x772, "engine": 0x0e,
    "x_page": 0x6d, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57, "x_force": 0x705,
    "y": 0xce, "y_high": 0xb5, "state": 0x1d, "facing": 0x33, "moving": 0x45,
    "y_speed": 0x9f, "camera_page": 0x71a, "camera_x": 0x71c, "collision": 0x490,
    "side_timer": 0x785, "saved_pad": 0x6fc,
}


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def pose(ram):
    return dict(x=256 * ram[0x6d] + ram[0x86] + ram[0x400] / 256, y=ram[0xce],
                speed=int.from_bytes(ram[0x57:0x58], signed=True), force=ram[0x705],
                state=ram[0x1d], engine=ram[0x0e], facing=ram[0x33], moving=ram[0x45],
                camera=256 * ram[0x71a] + ram[0x71c], pointer=ram[0x750], entrance=ram[0x751])


def batch(name, changed):
    directory = OUT / f"{name}-001"
    run = json.loads((directory / "run.json").read_text())
    assert run["status"] == "complete" and not run["source"]["dirty"]
    assert run["counters"]["episodes"] == changed + 1 and run["counters"]["control_replays"] == 1
    for filename in ("trace.csv", "milestones.csv", "episodes.csv"):
        assert sha(directory / filename) == run["outputs_sha256"][filename]
    milestones = defaultdict(Counter)
    early = {}
    for row in rows(directory / "milestones.csv"):
        if row["episode_id"] == "baseline":
            continue
        key, frame = row["milestone_id"], int(row["frame"])
        milestones[key][frame] += 1
        if key not in early or frame < early[key]["frame"]:
            early[key] = dict(frame=frame, episode=row["episode_id"], **pose(bytes.fromhex(row["ram_hex"])))
    closest = None
    if name.startswith(("late-pipe", "early-takeoff")):
        for row in rows(directory / "trace.csv"):
            if row["frame"] != "16183" or row["episode_id"] == "baseline":
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if (ram[0x0e], ram[0xb5], ram[0x750], ram[0x751]) != (8, 1, 101, 12):
                continue
            data = pose(ram)
            if closest is None or (abs(2436 - data["x"]) + abs(64 - data["y"]) / 2
                                   < abs(2436 - closest["x"]) + abs(64 - closest["y"]) / 2):
                closest = dict(episode=row["episode_id"], **data)
    return dict(changed=changed, distinct_movies=run["distinct_movie_count"], counters=run["counters"],
                source=run["source"], milestones=milestones, first=early, closest_at_16183=closest,
                outputs_sha256=run["outputs_sha256"])


def replay(name, batch_name, episode, retained, checkpoints):
    directory = OUT / f"fceux-{name}-001"
    info = json.loads((directory / "validation.json").read_text())
    trace = directory / "trace.csv"
    assert info["status"] == "complete" and sha(trace) == info["trace_sha256"]
    assert sha(HERE / "candidates" / retained) == info["hashes"]["movie"]
    source = OUT / f"{batch_name}-001"
    assert sha(source / "candidates" / f"{episode}.fm2") == info["hashes"]["movie"]
    native = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
              for filename in ("trace.csv", "milestones.csv") for row in rows(source / filename)
              if row["episode_id"] == episode}
    counts = 0
    sample = {}
    for row in rows(trace):
        frame = int(row["frame"])
        if frame not in native:
            continue
        ram = native[frame]
        assert all(int(row[field]) == ram[address] for field, address in FIELDS.items()), (name, frame)
        counts += len(FIELDS)
        if frame in checkpoints:
            sample[frame] = pose(ram)
    assert len(sample) == len(checkpoints)
    if name == "fish-room":
        ready = next(int(row["frame"]) for row in rows(trace)
                     if all(row[key] == value for key, value in {
                         "world": "7", "level": "3", "mode": "1", "task": "3", "engine": "8",
                         "area_type": "3", "area_pointer": "101", "entrance_page": "12",
                         "x_page": "12",
                     }.items()))
        assert ready == 16355
    return dict(episode=episode, values_matched=counts, frames=sample, hashes=info["hashes"],
                trace_sha256=info["trace_sha256"], settings=info["settings"])


if __name__ == "__main__":
    observations = {
        "first_landing": replay("first-landing", "first-jumps", "j16013-immediate-h18",
                                "first-east-pipe-landing.fm2", (16047, 16048, 16049)),
        "decorative_pipe": replay("decorative", "transfer-later-left", "j16050h28-coast",
                                  "early-decorative-pipe.fm2", (16050, 16051, 16099, 16113)),
        "last_edge": replay("last-edge", "late-pipe-220", "h30-walll5-r1-d",
                            "last-edge-takeoff.fm2", (16115, 16116, 16163, 16168, 16183)),
        "fish_room": replay("fish-room", "early-takeoff-248", "h31-walla2-r3-d",
                            "first-fish-room.fm2", (16163, 16183, 16185, 16355)),
    }
    print(json.dumps(dict(changed=sum(BATCHES.values()),
                          batches={name: batch(name, count) for name, count in BATCHES.items()},
                          original_start_replays=observations), indent=2))
