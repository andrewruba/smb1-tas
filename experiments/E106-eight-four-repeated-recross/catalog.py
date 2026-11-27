#!/usr/bin/env python3
"""Check E106 camera crossings, pipe times and pinned FCEUX replays."""
import csv
from collections import Counter
import json
from pathlib import Path

from model import OUT, digest


HERE = Path(__file__).resolve().parent
RETURN = "third-j16537-h8-p0-d16552"
FIELDS = {
    "world": 0x75f, "level": 0x75c, "mode": 0x770, "task": 0x772, "engine": 0x0e,
    "area_type": 0x74e, "area_pointer": 0x750, "entrance_page": 0x751, "x_page": 0x6d,
    "x": 0x86, "x_sub": 0x400, "x_speed": 0x57, "x_absolute": 0x700, "x_force": 0x705,
    "facing": 0x33, "moving": 0x45, "y": 0xce, "y_speed": 0x9f, "state": 0x1d,
    "camera_page": 0x71a, "camera_x": 0x71c, "collision": 0x490, "side_timer": 0x785,
}


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def native(name, count):
    path = OUT / f"{name}-001"
    report = json.loads((path / "run.json").read_text())
    assert report["status"] == "complete" and report["distinct_movie_count"] == count + 1
    assert report["counters"]["control_replays"] == 1
    for filename in ("milestones.csv", "trace.csv"):
        assert digest(path / filename) == report["outputs_sha256"][filename]
    events = list(rows(path / "milestones.csv"))
    changed = [event for event in events if event["episode_id"] != "baseline"]
    by_name = {}
    for event in changed:
        by_name.setdefault(event["milestone_id"], Counter())[int(event["frame"])] += 1
    return path, report, by_name


def pose(row):
    x = 256 * row["x_page"] + row["x"] + row["x_sub"] / 256
    camera = 256 * row["camera_page"] + row["camera_x"]
    speed = row["x_speed"] - 256 if row["x_speed"] >= 128 else row["x_speed"]
    return dict(x=x, y=row["y"], speed=speed, state=row["state"], engine=row["engine"],
                camera=camera, pointer=row["area_pointer"], entrance=row["entrance_page"])


def compare(label, source, native_report, trial, retained, checkpoints):
    path = OUT / f"fceux-{label}-001"
    report = json.loads((path / "validation.json").read_text())
    assert report["status"] == "complete"
    assert digest(path / "trace.csv") == report["trace_sha256"]
    assert report["hashes"]["movie"] == native_report["candidate_sha256"][f"{trial}.fm2"]
    assert digest(HERE / "candidates" / retained) == report["hashes"]["movie"]
    played = {int(r["frame"]): {k: int(v) for k, v in r.items()} for r in rows(path / "trace.csv")}
    compared = 0
    for row in rows(source / "trace.csv"):
        if row["episode_id"] != trial:
            continue
        ram = bytes.fromhex(row["ram_hex"])
        frame = int(row["frame"])
        assert all(played[frame][f] == ram[address] for f, address in FIELDS.items()), frame
        compared += len(FIELDS)
    assert compared > 0
    return played, dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"],
                        compared_values=compared,
                        checkpoints={f: pose(played[f]) for f in checkpoints})


def main():
    model = json.loads((OUT / "model.json").read_text())
    assert model["compared_ground_updates"] == 2451 and model["first_camera_frame"] == 16515
    assert model["transitions"] == 1884144 and model["camera_hits"] == 191
    initial, initial_report, initial_events = native("replay", 120)
    returns, return_report, return_events = native("returns", 630)
    assert initial_events["water_loaded"] == {16515: 16, 16516: 52, 16517: 24}
    assert min(initial_events["running_floor"]) == 16536
    assert return_events == {"water_loaded": {16515: 420, 16516: 210}, "pipe": {16554: 9},
                             "water_ready": {16724: 9}}

    _, ground = compare("ground", initial, initial_report, "m01-ground",
                        "grounded-recross.fm2", range(16508, 16516))
    samples = ground["checkpoints"]
    assert max(r["x"] for r in samples.values()) == 3455.0625
    for frame, camera in [(16512, 3344), (16515, 3345)]:
        assert samples[frame - 1]["x"] == 3454.9375 and samples[frame]["x"] == 3455.0
        assert samples[frame - 1]["camera"] == camera - 1 and samples[frame]["camera"] == camera
    assert [samples[f]["pointer"] for f in (16514, 16515)] == [101, 2]

    played, return_replay = compare("return", returns, return_report, RETURN,
                                    "recross-and-return.fm2", (16516, 16536, 16548, 16554, 16724))
    samples = return_replay["checkpoints"]
    assert samples[16548]["x"] == 3417.125 and samples[16548]["y"] == 80
    assert min(frame for frame, row in played.items() if row["engine"] == 3) == 16554
    assert min(frame for frame, row in played.items()
               if row["engine"] == 8 and row["area_type"] == 0 and row["area_pointer"] == 2) == 16724
    print(json.dumps(dict(
        model={key: value for key, value in model.items() if key != "selected"},
        selected_model_paths=len(model["selected"]), model_report_sha256=digest(OUT / "model.json"),
        native_events=dict(crossing=initial_events, returns=return_events),
        native_runs={name: dict(source_commit=report["source"]["commit"],
                                counters=report["counters"], hashes=report["hashes_sha256"],
                                observation_hashes={f: report["outputs_sha256"][f] for f in
                                                    ("trace.csv", "milestones.csv")})
                     for name, report in (("crossing", initial_report), ("returns", return_report))},
        fceux=dict(grounded_crossings=ground, closest_return=return_replay),
    ), indent=2))


if __name__ == "__main__":
    main()
