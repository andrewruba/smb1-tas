#!/usr/bin/env python3
"""Verify the final 1-1 flag contact against the native and pinned NES replays."""

import argparse
import json
from pathlib import Path

from screen_contact import OUT, ROOT, physics, scout, selected


HERE = Path(__file__).resolve().parent


def catalog():
    first_model = OUT / "model.json"
    original = json.loads(first_model.read_text())
    capped = {}
    for name, arm in original["arms"].items():
        last = arm["layers"][-1]
        assert not arm["complete"] and last["frame"] == 1286 and last["states"] == 1_000_000
        capped[name] = last

    model_path = OUT / "model-vertical.json"
    model = json.loads(model_path.read_text())
    arms = {}
    for name, arm in model["arms"].items():
        arms[name] = {
            "complete": arm["complete"],
            "starts": len(arm["starts"]),
            "advances": arm["layers"][-1]["advances"],
            "last_frame": arm["layers"][-1]["frame"],
            "contact_classes": len(arm["results"]),
            "contacts_per_frame": {str(k["frame"]): k["contacts"] for k in arm["layers"] if k["contacts"]},
        }
    emitted = selected(model)
    bundle = {"initial_model_sha256": scout.digest(first_model), "initial_incomplete_arms": capped,
              "model_sha256": scout.digest(model_path), "validated_updates": model["validated_updates"],
              "model_arms": arms, "selected_contacts": emitted}
    if not emitted:
        return bundle

    output = OUT / "replay-001"
    run_path = output / "run.json"
    run = json.loads(run_path.read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    config_path = OUT / "replay.json"
    assert run["hashes_sha256"]["config"] == scout.digest(config_path)
    assert run["counters"]["episodes"] == len(emitted) + 2
    milestones = output / "milestones.csv"
    assert run["outputs_sha256"][milestones.name] == scout.digest(milestones)
    episode_rows = list(physics.rows(milestones))
    recorded = {}
    for episode, lead in [("baseline", None), *[(f"model-{i:02d}", row) for i, row in enumerate(emitted, 1)]]:
        found = {r["milestone_id"]: r for r in episode_rows if r["episode_id"] == episode}
        points = {name: int(r["frame"]) for name, r in found.items()}
        if lead is not None:
            actual = bytes.fromhex(found["direct-flag"]["ram_hex"])
            pose = physics.pose(actual)
            assert points["direct-flag"] == lead["frame"] and pose.y == lead["y"]
            assert pose.movement.x16 / 16 == lead["x"] and pose.movement.moving == lead["moving"]
            assert pose.movement.running == lead["running"] and pose.movement.cache == lead["cached_speed"]
            if lead["projected_timer_start"] is not None:
                assert points["timer-write"] == lead["projected_timer_start"]
        recorded[episode] = points
    assert recorded["baseline"]["one-two"] == 2486
    bundle["native"] = {"run_sha256": scout.digest(run_path), "milestones_sha256": scout.digest(milestones),
                        "source": run["source"], "counters": run["counters"], "timings": recorded}

    runtime = json.loads((ROOT / "toolchain.json").read_text())
    movie = HERE / "candidates" / "closest-contact.fm2"
    movie_sha = scout.digest(movie)
    assert movie_sha == run["candidate_sha256"]["model-01.fm2"]
    archived_fceux = OUT / "fceux-contact-001"
    detailed_path = archived_fceux / "validation.json"
    detailed = json.loads(detailed_path.read_text())
    detailed_trace = archived_fceux / "trace.csv"
    assert detailed["status"] == "complete" and detailed["trace_sha256"] == scout.digest(detailed_trace)
    assert detailed["hashes"]["movie"] == movie_sha
    assert detailed["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert detailed["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    observed = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in physics.rows(detailed_trace)}
    matched = []
    for row in episode_rows:
        frame = int(row["frame"])
        if row["episode_id"] == "model-01" and frame in observed:
            assert observed[frame] == bytes.fromhex(row["ram_hex"])
            matched.append(row["milestone_id"])
    assert set(matched) == {"direct-flag", "castle", "timer-write", "one-two"}
    castle_probe_frame = emitted[0]["frame"] + 125
    probe = observed[castle_probe_frame]
    probe_x = probe[0x6D] * 256 + probe[0x86] + probe[0x400] / 256
    bundle["fceux_contact"] = {"movie_sha256": movie_sha, "trace_sha256": scout.digest(detailed_trace),
                               "matched_full_ram_milestones": matched, "castle_probe_frame": castle_probe_frame,
                               "castle_probe_x": probe_x}

    archive = OUT / "fceux-finish-001"
    finish_path = archive / "measurement.json"
    finish = json.loads(finish_path.read_text())
    assert finish["status"] == "complete" and finish["full_completion"]
    assert finish["hashes"]["movie"] == movie_sha and finish["trace_sha256"] == scout.digest(archive / "trace.csv")
    assert finish["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert finish["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    measured = finish["published_convention_frame"]
    images = {}
    if measured == 17868:
        baseline = ROOT / "local/experiments/E001/calibration-001/baseline-a"
        for frame in (17867, 17868, 17869):
            name = f"frame-{frame}.png"
            images[str(frame)] = scout.digest(archive / name)
            assert images[str(frame)] == scout.digest(baseline / name)
    bundle["fceux_finish"] = {"measurement_sha256": scout.digest(finish_path), "movie_sha256": movie_sha,
                              "events": finish["events"], "displayed_finish": measured, "baseline_images": images}
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = HERE / "evidence.json"
    payload = json.dumps(catalog(), indent=2) + "\n"
    if args.write:
        path.write_text(payload)
    else:
        assert path.read_text() == payload
    print("E167 evidence verified.")


if __name__ == "__main__":
    main()
