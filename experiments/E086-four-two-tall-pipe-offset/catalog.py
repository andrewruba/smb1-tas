#!/usr/bin/env python3
"""Catalog the body contact, FCEUX replay, and near-source exit positions."""
from collections import Counter
import csv
from hashlib import sha256
import json

from scout import ROOT


LOCAL = ROOT / "local/experiments/E086"
BATCHES = {"scout": 418, "recover-inside": 403, "recover-west": 434}
FIELDS = {
    "world": 0x75f, "level": 0x75c, "mode": 0x770, "task": 0x772, "engine": 0x0e,
    "area_type": 0x74e, "area_pointer": 0x750, "entrance_page": 0x751,
    "x_page": 0x6d, "x": 0x86, "x_sub": 0x400, "y": 0xce,
    "y_speed": 0x9f, "y_fraction": 0x433, "y_dummy": 0x416, "x_speed": 0x57,
    "x_force": 0x705, "x_absolute": 0x700, "facing": 0x33, "moving": 0x45,
    "state": 0x1d, "collision": 0x490, "side_timer": 0x785, "camera_page": 0x71a,
    "camera_x": 0x71c, "saved_pad": 0x6fc,
}


def rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pose(ram):
    return dict(x=256 * ram[0x6d] + ram[0x86] + ram[0x400] / 256, y=ram[0xce],
                speed=ram[0x57], cache=ram[0x700], force=ram[0x705], state=ram[0x1d],
                facing=ram[0x33], moving=ram[0x45], collision=ram[0x490], timer=ram[0x785],
                camera_x=256 * ram[0x71a] + ram[0x71c],
                pointer=ram[0x750], entrance=ram[0x751])


def catalog_batch(name, count):
    source = LOCAL / f"{name}-001"
    manifest = json.loads((source / "run.json").read_text())
    assert manifest["status"] == "complete" and not manifest["source"]["dirty"]
    assert manifest["distinct_movie_count"] == manifest["counters"]["episodes"] == count + 1
    assert manifest["counters"]["control_replays"] == 1
    for path in ("trace.csv", "milestones.csv"):
        assert digest(source / path) == manifest["outputs_sha256"][path]
    supports = {}
    milestones = Counter()
    for row in rows(source / "milestones.csv"):
        if row["episode_id"] == "baseline":
            continue
        milestones[row["milestone_id"]] += 1
        if name == "scout":
            supports[row["episode_id"]] = dict(frame=int(row["frame"]),
                                               **pose(bytes.fromhex(row["ram_hex"])))
    checkpoints = {}
    states = {}
    for row in rows(source / "trace.csv"):
        episode, frame = row["episode_id"], int(row["frame"])
        ram = bytes.fromhex(row["ram_hex"])
        if name == "scout" and episode == "source-ranked-contact":
            states[frame] = ram
        if episode == "baseline" or (ram[0x770], ram[0xe], ram[0xb5]) != (1, 8, 1):
            continue
        sample = pose(ram)
        if sample["pointer"] != 47 or sample["entrance"] != 0 or sample["camera_x"] > 1216:
            continue
        if frame not in checkpoints or sample["x"] > checkpoints[frame]["x"]:
            checkpoints[frame] = dict(episode=episode, **sample)
    return states, dict(source=manifest["source"], counts=manifest["counters"],
                        milestones=dict(milestones), body_supports=supports,
                        furthest_correct_destination=checkpoints,
                        trace_sha256=manifest["outputs_sha256"]["trace.csv"])


def verify_contact(native):
    source = LOCAL / "fceux-contact-001"
    measurement = json.loads((source / "validation.json").read_text())
    selected = LOCAL / "scout-001/candidates/source-ranked-contact.fm2"
    retained = ROOT / "experiments/E086-four-two-tall-pipe-offset/candidates/tall-pipe-body.fm2"
    assert measurement["status"] == "complete"
    assert measurement["hashes"]["movie"] == digest(selected) == digest(retained)
    assert measurement["trace_sha256"] == digest(source / "trace.csv")
    count = 0
    for row in rows(source / "trace.csv"):
        frame = int(row["frame"])
        assert all(int(row[key]) == native[frame][address] for key, address in FIELDS.items())
        count += 1
    assert count == len(native) == 22
    start = pose(native[7104])
    assert (start["x"], start["y"], start["speed"], start["camera_x"]) == (1247.3125, 80, 0, 1130)
    for frame in range(7105, 7115):
        sample = pose(native[frame])
        assert sample["x"] == start["x"] + frame - 7104
        assert (sample["camera_x"], sample["y"], sample["speed"], sample["timer"]) == (1130, 80, 0, 16)
    return dict(movie_sha256=measurement["hashes"]["movie"],
                trace_sha256=measurement["trace_sha256"], values=count * len(FIELDS),
                frames={frame: pose(native[frame]) for frame in (7098, 7099, 7104, 7109, 7114)})


def main():
    batches = {}
    for name, count in BATCHES.items():
        states, batch = catalog_batch(name, count)
        batches[name] = batch
        if name == "scout":
            contact = verify_contact(states)
    print(json.dumps(dict(trials=sum(BATCHES.values()), batches=batches,
                          fceux_contact=contact), indent=2))


if __name__ == "__main__":
    main()
