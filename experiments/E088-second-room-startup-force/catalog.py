#!/usr/bin/env python3
"""Check E088's native exports and independent replay checkpoints."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path

from ground import MODEL, SEEDS, check_seed, model
from search import HERE, OUT, sha


BATCHES = {
    "fixed": 307, "early-transfer": 56, "plant-transfer": 576, "early-plant": 770,
    "wall-early": 840, "wall-e044": 840,
}
FIELDS = {
    "world": 0x75f, "level": 0x75c, "mode": 0x770, "task": 0x772, "engine": 0x0e,
    "x_page": 0x6d, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57, "x_force": 0x705,
    "y": 0xce, "y_high": 0xb5, "state": 0x1d, "facing": 0x33, "moving": 0x45,
    "y_speed": 0x9f, "camera_page": 0x71a, "camera_x": 0x71c, "collision": 0x490,
    "side_timer": 0x785, "saved_pad": 0x6fc,
}
REPLAYS = {
    "early-launch": ("early-transfer", "baseline", "early-next-pipe-takeoff.fm2", (15971, 15972, 15976)),
    "early-floor": ("early-transfer", "j15972h6", "early-full-speed-floor.fm2", (16012, 16014, 16019, 16025)),
    "combined-hop": ("early-plant", "j16018h16-j16060", "one-hop-past-plant.fm2", (16059, 16060, 16104, 16131)),
    "one-hop": ("plant-transfer", "j16026h10-j16060", None, (16059, 16104, 16131)),
}


def rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def pose(ram):
    return dict(x=256 * ram[0x6d] + ram[0x86] + ram[0x400] / 256, y=ram[0xce],
                speed=int.from_bytes(ram[0x57:0x58], signed=True), force=ram[0x705], state=ram[0x1d],
                y_speed=int.from_bytes(ram[0x9f:0xa0], signed=True), engine=ram[0x0e],
                facing=ram[0x33], moving=ram[0x45], pointer=ram[0x750], entrance=ram[0x751],
                camera=256 * ram[0x71a] + ram[0x71c])


def native(name):
    return OUT / f"{name}-001"


def batch(name, count):
    source = native(name)
    run = json.loads((source / "run.json").read_text())
    assert run["status"] == "complete" and not run["source"]["dirty"]
    assert run["counters"]["episodes"] == count + 1
    assert run["counters"]["control_replays"] == 1
    for filename in ("trace.csv", "milestones.csv", "episodes.csv"):
        assert sha(source / filename) == run["outputs_sha256"][filename]
    milestones = defaultdict(Counter)
    first = {}
    for row in rows(source / "milestones.csv"):
        if row["episode_id"] == "baseline":
            continue
        key, frame = row["milestone_id"], int(row["frame"])
        milestones[key][frame] += 1
        if key not in first or frame < first[key]["frame"]:
            first[key] = dict(frame=frame, episode=row["episode_id"], **pose(bytes.fromhex(row["ram_hex"])))
    best_at_deadline = None
    if name == "fixed" or name.startswith("wall-"):
        for row in rows(source / "trace.csv"):
            if row["frame"] != "16183" or row["episode_id"] == "baseline":
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if (ram[0x770], ram[0xb5], ram[0x750], ram[0x751]) != (1, 1, 101, 12):
                continue
            sample = pose(ram)
            if best_at_deadline is None or sample["x"] > best_at_deadline["x"]:
                best_at_deadline = dict(episode=row["episode_id"], **sample)
    return dict(changed=count, distinct_movies=run["distinct_movie_count"], source=run["source"],
                counters=run["counters"], milestones=milestones, earliest_milestones=first,
                furthest_correct_destination_16183=best_at_deadline,
                outputs_sha256=run["outputs_sha256"])


def beam():
    source = native("beam")
    search = json.loads((source / "search.json").read_text())
    assert search["status"] == "complete" and search["expansions"] == 468000
    for filename, digest in search["outputs_sha256"].items():
        assert sha(source / filename) == digest
    layers = list(rows(source / "layers.csv"))
    assert len(layers) == 59 and all(row["baseline_protected"] == "1" for row in layers)
    return dict(expansions=search["expansions"], source=search["source"],
                positive_x={row["frame"]: float(row["best_generated_delta"]) for row in layers
                            if float(row["best_generated_delta"]) > 0},
                baseline_x=search["baseline_x"], terminal_x=search["best_x"],
                hashes=search["hashes"], outputs_sha256=search["outputs_sha256"])


def replay(name, native_name, episode, retained, checkpoints):
    source = OUT / f"fceux-{name}-001"
    metadata = json.loads((source / "validation.json").read_text())
    assert metadata["status"] == "complete" and sha(source / "trace.csv") == metadata["trace_sha256"]
    assert sha(Path(metadata["movie"])) == metadata["hashes"]["movie"]
    if retained is not None:
        assert sha(HERE / "candidates" / retained) == metadata["hashes"]["movie"]
    native_rows = {}
    for filename in ("trace.csv", "milestones.csv"):
        for row in rows(native(native_name) / filename):
            if row["episode_id"] == episode:
                native_rows[int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    count = 0
    samples = {}
    for row in rows(source / "trace.csv"):
        frame = int(row["frame"])
        if frame in native_rows:
            ram = native_rows[frame]
            assert all(int(row[field]) == ram[address] for field, address in FIELDS.items()), (name, frame)
            count += 1
        if frame in checkpoints:
            data = {address: int(row[field]) for field, address in FIELDS.items()}
            ram = bytes(data.get(address, 0) for address in range(2048))
            samples[frame] = pose(ram)
            del samples[frame]["pointer"], samples[frame]["entrance"]
    assert count and len(samples) == len(checkpoints)
    return dict(episode=episode, fields_matched=count * len(FIELDS), checkpoints=samples,
                **{key: metadata[key] for key in ("hashes", "settings", "trace_sha256")})


def finish():
    directory = OUT / "fceux-room-tie-001"
    metadata = json.loads((directory / "measurement.json").read_text())
    trace = directory / "trace.csv"
    assert sha(trace) == metadata["trace_sha256"]
    assert sha(HERE / "candidates/early-floor-room-tie.fm2") == metadata["hashes"]["movie"]
    fish = {"world": "7", "level": "3", "mode": "1", "task": "3", "engine": "8",
            "area_type": "3", "area_pointer": "101", "entrance_page": "12", "x_page": "12"}
    ready_frame = next(int(row["frame"]) for row in rows(trace) if all(row[k] == v for k, v in fish.items()))
    assert ready_frame == 16354 and metadata["published_convention_frame"] == 17868
    assert metadata["full_completion"] and metadata["events"]["late_ending"] == 18757
    screenshots = {str(frame): sha(directory / f"frame-{frame}.png") for frame in (17867, 17868, 17869)}
    return dict(fish_ready=ready_frame, screenshots_sha256=screenshots,
                **{key: metadata[key] for key in ("events", "underwater_ready_frame", "published_convention_frame",
                                                  "full_completion", "hashes", "trace_sha256", "settings")})


if __name__ == "__main__":
    code = model()
    print(json.dumps(dict(changed=sum(BATCHES.values()),
                          batches={key: batch(key, count) for key, count in BATCHES.items()},
                          beam=beam(),
                          original_start_replays={name: replay(name, *args) for name, args in REPLAYS.items()},
                          full_run_replay=finish(), ground_model_sha256=sha(MODEL),
                          ground_model={seed: check_seed(seed, code) for seed in SEEDS}),
                     indent=2))
