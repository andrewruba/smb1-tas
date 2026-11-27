#!/usr/bin/env python3
"""Reproduce the verified lower 8-3 route scores and decisive pole contacts."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E074"
REFERENCE = ROOT / "local/experiments/E001/calibration-001/baseline-a"
ADDRESSES = {
    "world": 0x75F, "level": 0x75C, "mode": 0x770, "task": 0x772, "engine": 0x0E,
    "area_type": 0x74E, "area_pointer": 0x750, "entrance_page": 0x751,
    "x_page": 0x6D, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57, "x_force": 0x705,
    "y": 0xCE, "camera_page": 0x71A, "camera_x": 0x71C, "interval": 0x77F,
    "end_timer": 0x7A1, "saved_pad": 0x6FC,
}
EARLY_CASTLE = {
    "world": "7", "level": "3", "mode": "1", "task": "3", "engine": "8",
    "area_type": "3", "x_page": "0",
}


def rows(path):
    with path.open() as source:
        yield from csv.DictReader(source)


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pins(name):
    data = load(HERE / name)
    for path, expected in data["sha256"].items():
        assert digest(ROOT / path) == expected, path
    return data


def point(row):
    ram = bytes.fromhex(row["ram_hex"])
    x = 256 * ram[0x6D] + ram[0x86] + (ram[0x400] >> 4) / 16
    y_speed = ram[0x9F] if ram[0x9F] < 128 else ram[0x9F] - 256
    return dict(frame=int(row["frame"]), x=x, y=ram[0xCE], vertical_speed=y_speed,
                speed=ram[0x57], engine=ram[0x0E], pose=ram[0x1D],
                clock=list(ram[0x7F8:0x7FB]), star_task=ram[0x746])


def verify_one(source, plan, reference_frames):
    episode = source["episode"]
    movie = HERE / "candidates" / source["filename"]
    location = LOCAL / source["directory"]
    report = load(location / "measurement.json")
    assert report["status"] == "complete" and report["events"]["lua_start"] == 0
    assert report["hashes"]["movie"] == digest(movie)
    assert report["trace_sha256"] == digest(location / "trace.csv")
    replay = {int(row["frame"]): row for row in rows(location / "trace.csv")}
    assert max(replay) == source["through"]

    native_frames = []
    for row in rows(LOCAL / "lower-route-001/trace.csv"):
        if row["episode_id"] != episode:
            continue
        frame = int(row["frame"])
        ram = bytes.fromhex(row["ram_hex"])
        assert all(int(replay[frame][field]) == ram[addr] for field, addr in ADDRESSES.items()), frame
        native_frames.append(frame)
    first, last = plan["comparison_window"]
    assert native_frames == list(range(first, last + 1))
    start = next(frame for frame, row in replay.items()
                 if all(row[field] == value for field, value in EARLY_CASTLE.items()))
    assert start == reference_frames[episode]
    screenshot_hashes = {}
    if source["through"] == 19000:
        assert report["published_convention_frame"] == 17868 and report["full_completion"]
        for frame in (17867, 17868, 17869):
            filename = f"frame-{frame}.png"
            screenshot_hashes[str(frame)] = dict(candidate=digest(location / filename),
                                                 baseline=digest(REFERENCE / filename))
    return dict(episode=episode, completed_frames=max(replay), playable_8_4=start,
                comparisons=len(native_frames) * len(ADDRESSES),
                displayed_finish=report["published_convention_frame"],
                endpoint_image_hashes=screenshot_hashes, trace_sha256=report["trace_sha256"])


def collect():
    pins("definition.json")
    verification = pins("definition-verification.json")
    location = LOCAL / "lower-route-001"
    report = load(location / "run.json")
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    for path, expected in report["outputs_sha256"].items():
        assert digest(location / path) == expected, path
    for movie in verification["movies"]:
        assert digest(HERE / "candidates" / movie["filename"]) == report["candidate_sha256"][f'{movie["episode"]}.fm2']
    events = list(rows(location / "milestones.csv"))
    floors = [point(row) for row in events if row["milestone_id"] == "lower_floor"]
    assert len(floors) == 477 and all((p["frame"], p["x"], p["y"], p["speed"]) ==
                                     (14456, 3332.9375, 176, 40) for p in floors)
    starts = {row["episode_id"]: int(row["frame"]) for row in events if row["milestone_id"] == "correct_8_4"}
    assert Counter(starts.values()) == {15223: 249, 15244: 44, 15286: 27}
    by_movie = {
        episode: {row["milestone_id"]: point(row) for row in events if row["episode_id"] == episode}
        for episode in ("baseline", "j14486-h1-run", "j14487-h1-run")
    }
    checks = [verify_one(source, verification, starts) for source in verification["movies"]]
    return dict(counters=report["counters"], milestones=dict(Counter(row["milestone_id"] for row in events)),
                next_level_histogram=dict(Counter(starts.values())), checkpoints=by_movie,
                independent_replays=checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    dest = HERE / "evidence.json"
    payload = json.dumps(collect(), indent=2) + "\n"
    if args.write:
        dest.write_text(payload)
    else:
        assert dest.read_text() == payload
    print("E074 native and original-start FCEUX evidence matches the pinned histories.")
