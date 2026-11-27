#!/usr/bin/env python3
"""Rescore native turnaround observations with the true destination and mouth."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E084"
CALIBRATION = ROOT / "local/experiments/E001/calibration-001/baseline-a"
STOCK = {"water_loaded": 16515, "water_pipe": 16549, "water_ready": 16719}
BATCHES = {"pilot": 127, "skid": 384, "short-hop": 528}
FIELDS = {"x_page": 0x6d, "x": 0x86, "x_sub": 0x400, "y": 0xce, "x_speed": 0x57,
          "x_force": 0x705, "engine": 0x0e, "area_pointer": 0x750, "entrance_page": 0x751,
          "camera_page": 0x71a, "camera_x": 0x71c}


def rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def pose(ram):
    return {"x": 256 * ram[0x6d] + ram[0x86] + ram[0x400] / 256, "y": ram[0xce],
            "speed": ram[0x57], "state": ram[0x1d], "force": ram[0x705],
            "destination": [ram[0x750], ram[0x751]],
            "camera_x": 256 * ram[0x71a] + ram[0x71c]}


def batch(name, count):
    source = LOCAL / f"{name}-001"
    run = json.loads((source / "run.json").read_text())
    assert run["status"] == "complete" and not run["source"]["dirty"]
    assert run["distinct_movie_count"] == run["counters"]["episodes"] == count + 1
    assert run["counters"]["control_replays"] == 1
    for filename in ("trace.csv", "milestones.csv"):
        assert run["outputs_sha256"][filename] == file_hash(source / filename)
    baseline = {}
    phases = {}
    closest = None
    early_floor = None
    histograms = {key: Counter() for key in STOCK}
    earliest_load = None
    for row in rows(source / "milestones.csv"):
        event, frame = row["milestone_id"], int(row["frame"])
        if row["episode_id"] == "baseline":
            baseline[event] = frame
        else:
            histograms[event][frame] += 1
            if event == "water_loaded" and (earliest_load is None or frame < earliest_load["frame"]):
                earliest_load = dict(episode=row["episode_id"], frame=frame,
                                     **pose(bytes.fromhex(row["ram_hex"])))
    assert baseline == STOCK
    for row in rows(source / "trace.csv"):
        episode, frame = row["episode_id"], int(row["frame"])
        ram = bytes.fromhex(row["ram_hex"])
        state = pose(ram)
        if name == "pilot" and frame == 16489 and (episode == "baseline" or len(episode) == 8):
            assert state["speed"] == 40 and state["y"] == 83
            phases[episode] = state
        if (name == "short-hop" and episode != "baseline" and 16523 <= frame <= 16535
                and state["state"] == 0 and state["y"] == 128 and state["destination"] == [2, 0]
                and 128 <= state["speed"] <= 231
                and (early_floor is None or (frame, state["x"]) < (early_floor["frame"], early_floor["x"]))):
            early_floor = dict(episode=episode, frame=frame, **state)
        if (episode != "baseline" and frame == 16548
                and state["state"] == 0 and state["y"] == 80 and state["destination"] == [2, 0]
                and (ram[0x770], ram[0x772], ram[0x0e]) == (1, 3, 8)
                and (closest is None or state["x"] < closest["x"])):
            closest = dict(episode=episode, **state)
    if name == "pilot":
        assert len({state["force"] for state in phases.values()}) == len(phases) == 32
        assert sum(state["x"] == 3423.25 for state in phases.values()) == 28
    return {"source": run["source"], "counts": run["counters"], "phases_on_16489": phases,
            "changed_milestones": histograms, "earliest_changed_load": earliest_load,
            "closest_loaded_ground_on_16548": closest,
            "earliest_loaded_fast_left_floor": early_floor,
            "native_trace_sha256": run["outputs_sha256"]["trace.csv"]}


def verify_tie():
    out = LOCAL / "fceux-tie"
    reference = LOCAL / "pilot-001"
    movie_sha = file_hash(HERE / "candidates/force-phase-tie.fm2")
    run = json.loads((out / "measurement.json").read_text())
    assert run["status"] == "complete" and run["full_completion"]
    assert movie_sha == run["hashes"]["movie"] == file_hash(reference / "candidates/phase-09.fm2")
    assert run["trace_sha256"] == file_hash(out / "trace.csv")
    assert run["underwater_ready_frame"] == 16719 and run["published_convention_frame"] == 17868
    assert run["events"]["axe_handler"] == run["events"]["victory_transition"] == 17867
    assert run["events"]["late_ending"] == 18757
    native = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
              for row in rows(reference / "trace.csv") if row["episode_id"] == "phase-09"}
    compared_frames = []
    for row in rows(out / "trace.csv"):
        frame = int(row["frame"])
        if frame in native:
            assert all(int(row[column]) == native[frame][addr] for column, addr in FIELDS.items())
            compared_frames.append(frame)
    assert len(compared_frames) == len(native)
    images = {}
    for frame in range(17867, 17870):
        png = f"frame-{frame}.png"
        images[frame] = file_hash(out / png)
        assert images[frame] == file_hash(CALIBRATION / png)
    return {"movie_sha256": movie_sha, "trace_sha256": run["trace_sha256"],
            "events": run["events"], "water_ready": run["underwater_ready_frame"],
            "displayed_axe": run["published_convention_frame"], "compared_frames": compared_frames,
            "compared_fields": len(FIELDS), "screenshot_sha256": images}


def main():
    report = {"changed_trials": sum(BATCHES.values()),
              "batches": {name: batch(name, count) for name, count in BATCHES.items()},
              "fceux_tie": verify_tie()}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
