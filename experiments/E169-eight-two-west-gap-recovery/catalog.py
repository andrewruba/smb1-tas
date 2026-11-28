#!/usr/bin/env python3
"""Rank observed low-column contacts and compare selected NES replays."""

import argparse
import csv
from hashlib import file_digest
import json
from pathlib import Path

from scout import OUT, ROOT, SEEDS


HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence.json"
REPLAYS = {"descent": "fceux-descent-002", "late": "fceux-late-001"}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def signed(value):
    return int.from_bytes(bytes((value,)), signed=True)


def pose(frame, ram):
    x = 256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256
    speed = signed(ram[0x57])
    corrected = ram[0x490] & 3 == 2 and ram[0x785] == 16 and speed == 0
    return dict(frame=frame, x=x, y=ram[0xCE], state=ram[0x1D], speed=speed,
                vertical_speed=signed(ram[0x9F]), facing=ram[0x33], moving=ram[0x45],
                cached_speed=ram[0x700], force=ram[0x705], side_timer=ram[0x785],
                collision=ram[0x490], engine=ram[0x0E], inferred_pre_side_x=x + int(corrected))


def ranking(sample):
    usable_pose = sample["state"] == 0 and sample["y"] == 192 and sample["x"] >= 3235
    return usable_pose, sample["inferred_pre_side_x"], sample["x"], sample["speed"], -sample["frame"]


def summarize(family):
    folder = OUT / f"{family}-001"
    manifest = json.loads((folder / "run.json").read_text())
    trace, milestones = folder / "trace.csv", folder / "milestones.csv"
    assert manifest["status"] == "complete" and manifest["counters"]["control_replays"] == 1
    assert manifest["hashes_sha256"]["movie"] == SEEDS[family][2]
    for path in (trace, milestones, folder / "input-config.json"):
        expected = manifest["hashes_sha256"]["config"] if path.name == "input-config.json" else manifest["outputs_sha256"][path.name]
        assert digest(path) == expected

    counts = dict.fromkeys(("low-band", "grounded-low", "overlapping-low"), 0)
    grounded = []
    for row in rows(milestones):
        if row["episode_id"] == "baseline":
            continue
        key = row["milestone_id"]
        counts[key] += 1
        if key == "grounded-low":
            grounded.append(dict(episode=row["episode_id"], frame=int(row["frame"])))

    leader, episode = None, None
    for row in rows(trace):
        if row["episode_id"] == "baseline":
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if ram[0x6D] != 12 or ram[0xB5] != 1 or ram[0x0E] != 8 or not 192 <= ram[0xCE] <= 196:
            continue
        sample = pose(int(row["frame"]), ram)
        if 3229 <= sample["x"] < 3245 and (leader is None or ranking(sample) > ranking(leader)):
            leader, episode = sample, row["episode_id"]

    selected = folder / "candidates" / f"{episode}.fm2"
    assert leader is not None and digest(selected) == manifest["candidate_sha256"][selected.name]
    verification = OUT / REPLAYS[family]
    pinned = None
    if verification.is_dir():
        measured = json.loads((verification / "validation.json").read_text())
        runtime = json.loads((ROOT / "toolchain.json").read_text())
        assert measured["status"] == "complete" and measured["hashes"]["movie"] == digest(selected)
        assert measured["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
        assert measured["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
        selected_trace = verification / "trace.csv"
        assert measured["trace_sha256"] == digest(selected_trace)
        actual = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(selected_trace)}
        native = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
                  for row in rows(trace) if row["episode_id"] == episode}
        assert native.keys() <= actual.keys() and all(actual[frame] == ram for frame, ram in native.items())
        previous = pose(leader["frame"] - 1, native[leader["frame"] - 1])
        assert leader["moving"] == 1 and leader["collision"] == 254 and leader["side_timer"] == 16
        assert leader["inferred_pre_side_x"] == previous["x"] + leader["cached_speed"] / 16
        checkpoints = range(leader["frame"] - 1, leader["frame"] + 3)
        pinned = dict(archive=REPLAYS[family], matching_full_ram_frames=len(native), movie_sha256=digest(selected),
                      trace_sha256=measured["trace_sha256"],
                      checkpoints=[pose(frame, actual[frame]) for frame in checkpoints])

    return dict(explicit=manifest["counters"]["episodes"] - 1,
                changed=manifest["distinct_movie_count"] - 1,
                counters=manifest["counters"], counts=counts, grounded=grounded,
                run_sha256=digest(folder / "run.json"), trace_sha256=digest(trace),
                selected_episode=episode, selected_movie_sha256=digest(selected),
                best_legal_band_pose=leader, pinned=pinned)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    option = parser.add_mutually_exclusive_group()
    option.add_argument("--select", action="store_true")
    option.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report = {family: summarize(family) for family in SEEDS}
    if args.select:
        print(json.dumps(report, indent=2))
        return
    for family, result in report.items():
        selected = HERE / "candidates" / f"{family}-low-band.fm2"
        assert result["pinned"]["matching_full_ram_frames"] == 22
        assert digest(selected) == result["selected_movie_sha256"]
    if args.write:
        EVIDENCE.write_text(json.dumps(report, indent=2) + "\n")
    else:
        assert json.loads(EVIDENCE.read_text()) == report
    print("E169 native and pinned FCEUX observations match.")


if __name__ == "__main__":
    main()
