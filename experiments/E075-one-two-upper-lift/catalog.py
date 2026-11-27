#!/usr/bin/env python3
"""Reproduce the compact E075 results from retained native and FCEUX observations."""

import argparse
import csv
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E075"
STAGES = ("approach", "transfer", "departure", "low", "seam", "rebound", "return")
COMMON = {
    "world": 0x75F, "level": 0x75C, "mode": 0x770, "task": 0x772, "engine": 0x0E,
    "area_type": 0x74E, "area_pointer": 0x750, "entrance_page": 0x751,
    "x_page": 0x6D, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57, "x_force": 0x705,
    "y": 0xCE, "camera_page": 0x71A, "camera_x": 0x71C, "interval": 0x77F,
    "end_timer": 0x7A1, "saved_pad": 0x6FC,
}


def read_rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def load(path):
    return json.loads(path.read_text())


def digest(path):
    with path.open("rb") as stream:
        file_digest = sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            file_digest.update(chunk)
    return file_digest.hexdigest()


def batch(stage):
    definition = HERE / ("definition.json" if stage == "approach" else f"definition-{stage}.json")
    plan = load(definition)
    for path, expected in plan["sha256"].items():
        assert digest(ROOT / path) == expected, path
    location = LOCAL / f"{stage}-001"
    report = load(location / "run.json")
    counters = report["counters"]
    assert report["status"] == "complete" and counters["control_replays"] == 1, stage
    assert counters["emulated_frames"] <= plan["max_emulated_frames"], stage
    for path, expected in report["outputs_sha256"].items():
        assert digest(location / path) == expected, path
    return {
        "changed_entries": counters["episodes"] - 1,
        "distinct_changed_movies": report["distinct_movie_count"] - 1,
        "native_updates": counters["emulated_frames"],
        "events": dict(Counter(row["milestone_id"] for row in read_rows(location / "milestones.csv"))),
        "run_sha256": digest(location / "run.json"),
    }


def ram(row):
    return bytes.fromhex(row["ram_hex"])


def player(row):
    state = ram(row)
    return {
        "frame": int(row["frame"]),
        "x": state[0x6D] * 256 + state[0x86] + (state[0x400] >> 4) / 16,
        "y": state[0xCE], "y_page": state[0xB5], "pose": state[0x1D],
        "x_speed": (state[0x57] + 128) % 256 - 128,
        "y_speed": (state[0x9F] + 128) % 256 - 128,
        "camera": state[0x71A] * 256 + state[0x71C],
        "side_timer": state[0x785],
    }


def selected_events(stage, episode):
    location = LOCAL / f"{stage}-001"
    return {row["milestone_id"]: player(row) for row in read_rows(location / "milestones.csv")
            if row["episode_id"] == episode}


def upper_transfers():
    first = {}
    route = {}
    for row in read_rows(LOCAL / "transfer-001/trace.csv"):
        state = ram(row)
        if (state[0xB5] != 1 or state[0x1D] or state[0x9F] or state[0x3A3] != 1 or
                state[0x17] != 38 or state[0x10] != 1 or state[0xCE] != state[0xD0] - 32):
            continue
        point = player(row)
        if 2458 <= point["x"] <= 2518:
            episode = row["episode_id"]
            first.setdefault(episode, point["frame"])
            if episode == "jump-3443-32" and point["frame"] in (3486, 3491, 3505):
                route[point["frame"]] = {**point, "lift_y": state[0xD0], "support_slot": state[0x3A3]}
    assert len(first) == 356 and int(route[3486]["y"]) == 40
    return {"support_count": len(first), "first_by_frame": dict(sorted(Counter(first.values()).items())),
            "selected": route}


def verify_replay(native_stage, filename, episode, through, count):
    native = LOCAL / f"{native_stage}-001"
    replay = LOCAL / f"{filename}-fceux-001"
    report = load(replay / "measurement.json")
    assert report["status"] == "complete" and report["events"]["lua_start"] == 0
    movie = HERE / "candidates" / f"{filename}.fm2"
    assert report["hashes"]["movie"] == digest(movie)
    assert digest(movie) == load(native / "run.json")["candidate_sha256"][f"{episode}.fm2"]
    trace = replay / "trace.csv"
    assert digest(trace) == report["trace_sha256"]
    fceux_frames = {int(row["frame"]): row for row in read_rows(trace)}
    matched = []
    for row in read_rows(native / "trace.csv"):
        if row["episode_id"] != episode:
            continue
        frame = int(row["frame"])
        state = ram(row)
        assert all(int(fceux_frames[frame][key]) == state[address]
                   for key, address in COMMON.items()), frame
        matched.append(frame)
    assert max(fceux_frames) == through and len(matched) == count
    assert all(row["world"] != "3" for row in fceux_frames.values())
    return {"through": max(fceux_frames), "shared_frames": len(matched), "fields": len(COMMON),
            "trace_sha256": digest(trace)}


def collect():
    runs = {stage: batch(stage) for stage in STAGES}
    for path, expected in load(HERE / "definition-validation.json")["sha256"].items():
        assert digest(ROOT / path) == expected, path
    baseline = next(player(row) for row in read_rows(ROOT / "local/experiments/E060/r000-001/trace.csv")
                    if row["frame"] == "3635")
    comparisons = []
    for row in read_rows(LOCAL / "rebound-001/trace.csv"):
        if row["frame"] == "3635" and row["episode_id"] != "baseline":
            point = player(row)
            delta = 2 * (point["camera"] - baseline["camera"]) - (point["x"] - baseline["x"])
            comparisons.append({"episode": row["episode_id"], "optimistic_distance_gain": delta, **point})
    return {
        "runs": runs,
        "upper_lift": upper_transfers(),
        "roof": selected_events("departure", "roof-3487-24"),
        "runoff": selected_events("departure", "upper-runoff"),
        "low_seam": selected_events("seam", "seam-3541-20-3563-3-3577"),
        "rebound_3635": {"r000": baseline,
                         "farthest": max(comparisons, key=lambda p: (p["x"], p["camera"])),
                         "fastest_screen": max((p for p in comparisons if p["x_speed"] == 40),
                                               key=lambda p: p["optimistic_distance_gain"], default=None)},
        "roof_return": {row["frame"]: {**player(row), "warp_control": ram(row)[0x6D6]}
                        for row in read_rows(LOCAL / "return-001/trace.csv")
                        if row["episode_id"] == "turn-3694-run" and
                        row["frame"] in ("3696", "3732", "3734", "3758", "3830")},
        "fceux": {"roof": verify_replay("departure", "early-roof", "roof-3487-24", 3595, 56),
                   "return": verify_replay("return", "roof-return", "turn-3694-run", 3830, 137)},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    output = HERE / "evidence.json"
    rendered = json.dumps(collect(), indent=2) + "\n"
    if args.write:
        output.write_text(rendered)
    else:
        assert output.read_text() == rendered
    print("E075 native and pinned FCEUX evidence agrees.")
