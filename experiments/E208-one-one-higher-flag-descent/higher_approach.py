#!/usr/bin/env python3
"""Compare observed higher stair descents in the original NES Super Mario Bros."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E208"
sys.path[:0] = [
    str(ROOT / "experiments/E167-one-one-early-stair-input-screen"),
    str(ROOT / "scripts"),
]
import screen_contact as contact  # noqa: E402
from try_inputs_v2 import h, validate_config  # noqa: E402


def starts(parent):
    older_roots = contact.roots(parent)
    results = {}
    for label, frame, ram, movie, checksum in contact.scout.events(f"scout-{parent}"):
        if label != "approach" or movie.stem == "baseline":
            continue
        assert frame == contact.BRANCH
        pose = contact.physics.pose(ram)
        if (pose.y, pose.y_speed, pose.y_fraction, pose.movement.speed) != (141, 4, 248, 40):
            continue
        assert pose not in older_roots
        assert contact.viable(pose, contact.END - frame)
        assert ram[0x0E] == 8 and tuple(ram[0x7F8:0x7FB]) == (3, 7, 0)
        if pose not in results:
            assert contact.scout.digest(movie) == checksum
            results[pose] = dict(
                parent=parent, episode=movie.stem, sha256=checksum,
                ram_sha256=sha256(ram).hexdigest(), height=pose.y,
                y_speed=pose.y_speed, y_fraction=pose.y_fraction,
                x=pose.movement.x16 / 16, speed=pose.movement.speed,
                force=pose.movement.force,
            )
    assert len(results) == 11
    return results


def archived_witnesses(arms):
    witnesses = []
    for parent, starts_for_parent in arms.items():
        witness = min(starts_for_parent.values(), key=lambda root: root["episode"])
        movie = contact.route_path(parent, witness["episode"])
        inputs = h.read_movie(movie)[3]
        pads = [row[1] for row in inputs[contact.BRANCH:contact.END]]
        witnesses.append(dict(root=witness, pads=pads))
    return witnesses


def replay_config(stock, witnesses, contacts):
    job = contact.replay_config(contact.scout.movie_rows(stock), witnesses + contacts)
    for trial, witness in zip(job["trials"][1:], witnesses):
        trial["id"] = f"archive-{witness['root']['parent']}"
    job["trace_windows"] = [dict(start_frame=1278, end_frame=1293)]
    job["milestones"].append(contact.scout.event(
        "near-floor", 1279, 1289,
        {**contact.scout.SURFACE, "0x000e": 8, "0x001d": 0,
         "0x00ce": 176, "0x006d": 12, "0x0086": {"min": 82, "max": 95}},
    ))
    assert job["limits"]["max_emulated_frames"] <= 17_240
    validate_config(job, h.read_movie(stock)[3])
    return job


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "model", "replay"))
    args = parser.parse_args()
    stock, checksum = contact.scout.PARENTS["stock"]
    assert contact.scout.digest(stock) == checksum
    contact.physics.motion = contact.motion
    arms = {parent: starts(parent) for parent in contact.PINS}
    witnesses = archived_witnesses(arms)
    if args.stage == "check":
        replay_config(stock, witnesses, [])
        print(dict(roots={parent: len(poses) for parent, poses in arms.items()},
                   validated=contact.validate_model()))
        contact.check_cut()
        return

    OUT.mkdir(parents=True, exist_ok=True)
    report = OUT / "model.json"
    if args.stage == "model":
        checked = contact.validate_model()
        contact.check_cut()
        findings = {}
        for parent, poses in arms.items():
            findings[parent] = contact.scan(poses, vertical_bound=True)
            result = findings[parent]
            print(parent, "complete", result["complete"], "advances",
                  result["layers"][-1]["advances"], "contact classes", len(result["results"]))
        with report.open("x") as stream:
            json.dump(dict(validated_updates=checked, arms=findings), stream, indent=2)
            stream.write("\n")
        return

    selected = contact.selected(json.loads(report.read_text()))
    job = replay_config(stock, witnesses, selected)
    config = OUT / "replay.json"
    with config.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"),
                    "--movie", str(stock), "--config", str(config),
                    "--out", str(OUT / "replay-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
