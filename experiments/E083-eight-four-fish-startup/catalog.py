#!/usr/bin/env python3
"""Reproduce the bounded startup comparisons and independent replay checks."""
from collections import defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E083"
BASELINE = ROOT / "local/experiments/E001/calibration-001/baseline-a"
BATCHES = {"hop": 648, "ground": 531, "phase-preserved": 647, "phase-new": 360}
TARGETS = {"water_loaded": 16515, "water_pipe": 16549, "water_ready": 16719}
FIELDS = {
    "world": 0x75f, "level": 0x75c, "mode": 0x770, "task": 0x772, "engine": 0x0e,
    "area_type": 0x74e, "area_pointer": 0x750, "entrance_page": 0x751, "x_page": 0x6d,
    "x": 0x86, "x_sub": 0x400, "x_speed": 0x57, "x_force": 0x705, "y": 0xce,
    "camera_page": 0x71a, "camera_x": 0x71c, "interval": 0x77f, "saved_pad": 0x6fc,
}
CASES = {
    "ground": ("ground", "alt68-j16380-h33-t0", "ground-departure.fm2"),
    "tie": ("phase-preserved", "hop-RL______-a1-p______B_-j16379-h30-t_L______", "hop-tie.fm2"),
}


def rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def unpack_ram(ram):
    return dict(x=ram[0x6d] * 256 + ram[0x86] + ram[0x400] / 256, y=ram[0xce],
                speed=ram[0x57], state=ram[0x1d], camera_x=ram[0x71a] * 256 + ram[0x71c])


def catalog_batch(batch, count):
    folder = LOCAL / f"{batch}-001"
    run = json.loads((folder / "run.json").read_text())
    assert run["status"] == "complete" and not run["source"]["dirty"]
    assert run["distinct_movie_count"] == run["counters"]["episodes"] == count + 1
    assert run["counters"]["control_replays"] == 1
    for name in ("trace.csv", "milestones.csv"):
        assert run["outputs_sha256"][name] == file_hash(folder / name)
    milestones = defaultdict(dict)
    for row in rows(folder / "milestones.csv"):
        milestones[row["episode_id"]][row["milestone_id"]] = int(row["frame"])
    assert milestones.pop("baseline") == TARGETS
    assert len(milestones) == (3 if batch == "phase-preserved" else 0)
    assert all(times == TARGETS for times in milestones.values())
    best = {}
    ties = defaultdict(int)
    controls = {}
    for row in rows(folder / "trace.csv"):
        episode, frame = row["episode_id"], int(row["frame"])
        ram = bytes.fromhex(row["ram_hex"])
        sample = unpack_ram(ram)
        if episode == "baseline":
            controls[frame] = sample
            continue
        if (ram[0x770], ram[0x0e], ram[0xb5]) != (1, 8, 1):
            continue
        if sample["x"] == controls[frame]["x"]:
            ties[frame] += 1
        if frame not in best or sample["x"] > best[frame]["x"]:
            best[frame] = dict(episode=episode, **sample)
    assert all(best[frame]["x"] <= controls[frame]["x"]
               for frame in best if 16386 <= frame <= 16515)
    for frame, sample in best.items():
        sample["x_delta"] = sample["x"] - controls[frame]["x"]
    return {"source": run["source"], "counts": run["counters"], "milestones": dict(milestones),
            "position_ties": dict(ties), "baseline": controls, "best_changed_positions": best,
            "config_sha256": run["hashes_sha256"]["config"],
            "trace_sha256": run["outputs_sha256"]["trace.csv"]}


def verify_replay(case, selection):
    batch, episode, movie = selection
    native_path = LOCAL / f"{batch}-001"
    native = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
              for row in rows(native_path / "trace.csv") if row["episode_id"] == episode}
    out = LOCAL / f"fceux-{case}"
    results = json.loads((out / "measurement.json").read_text())
    movie_sha256 = file_hash(HERE / "candidates" / movie)
    assert results["status"] == "complete" and results["hashes"]["movie"] == movie_sha256
    assert file_hash(native_path / "candidates" / f"{episode}.fm2") == movie_sha256
    assert results["trace_sha256"] == file_hash(out / "trace.csv")
    compared = []
    for row in rows(out / "trace.csv"):
        frame = int(row["frame"])
        if frame in native:
            assert all(int(row[key]) == native[frame][address] for key, address in FIELDS.items())
            compared.append(frame)
    images = {}
    if case == "tie":
        assert results["full_completion"]
        assert results["underwater_ready_frame"] == TARGETS["water_ready"]
        assert results["published_convention_frame"] == 17868
        assert results["events"]["axe_handler"] == results["events"]["victory_transition"] == 17867
        assert results["events"]["late_ending"] == 18757
        for frame in range(17867, 17870):
            name = f"frame-{frame}.png"
            images[frame] = file_hash(out / name)
            assert images[frame] == file_hash(BASELINE / name)
    return {"movie": movie, "movie_sha256": movie_sha256, "compared_frames": compared,
            "compared_fields": len(FIELDS), "events": results["events"],
            "underwater_ready": results["underwater_ready_frame"],
            "displayed_axe": results["published_convention_frame"], "screenshot_sha256": images,
            "input_source": episode, "trace_sha256": results["trace_sha256"]}


def main():
    evidence = {"changed_trials": sum(BATCHES.values()),
                "batches": {k: catalog_batch(k, v) for k, v in BATCHES.items()},
                "fceux": {k: verify_replay(k, v) for k, v in CASES.items()}}
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
