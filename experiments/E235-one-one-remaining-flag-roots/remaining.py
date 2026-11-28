#!/usr/bin/env python3
"""Check the remaining measured stock NES approaches to the 1-1 flag."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "local/experiments/E235"
sys.path[:0] = [str(ROOT / "experiments/E167-one-one-early-stair-input-screen"),
                str(ROOT / "scripts")]
import screen_contact as earlier
from try_inputs_v2 import h, validate_config


physics, scout = earlier.physics, earlier.scout
ARM_LIMIT, PARENT_LIMIT = 24_000_000, 96_000_000
STOCK, STOCK_HASH = scout.PARENTS["stock"]


def starts(parent):
    folder = earlier.ARCHIVE / f"scout-{parent}-001"
    path = folder / "milestones.csv"
    run = json.loads((folder / "run.json").read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    assert earlier.PINS[parent] == run["outputs_sha256"][path.name] == scout.digest(path)
    archive = list(physics.rows(path))
    early_top = {row["episode_id"] for row in archive if row["milestone_id"] == "early-top"}
    all_poses = {}
    for row in archive:
        episode = row["episode_id"]
        if row["milestone_id"] != "approach" or episode not in early_top or episode == "baseline":
            continue
        ram = bytes.fromhex(row["ram_hex"])
        assert int(row["frame"]) == earlier.BRANCH
        assert (ram[0x0E], ram[0x787], tuple(ram[0x7F8:0x7FB])) == (8, 10, (3, 7, 0))
        pose = physics.pose(ram)
        movement = pose.movement
        if movement.x16 >= 50328 and 145 <= pose.y <= 176 and movement.speed >= 24 and pose.y_speed >= 0:
            all_poses.setdefault(pose, episode)
    covered = earlier.roots(parent)
    assert len(all_poses) == 81 and len(covered) == 12 and set(covered) <= set(all_poses)
    omitted = {}
    for pose, name in all_poses.items():
        if pose in covered:
            continue
        movie = earlier.route_path(parent, name)
        checksum = run["candidate_sha256"][movie.name]
        assert scout.digest(movie) == checksum
        omitted[pose] = dict(parent=parent, episode=name, sha256=checksum, height=pose.y,
                             x=pose.movement.x16 / 16, y_speed=pose.y_speed, speed=pose.movement.speed,
                             force=pose.movement.force)
    return omitted


def write_json(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")


def model(parent, roots):
    OUT.mkdir(parents=True, exist_ok=True)
    by_height = defaultdict(dict)
    for pose, source in roots.items():
        by_height[pose.y][pose] = source
    assert len(by_height) <= 6
    reports, remaining = {}, PARENT_LIMIT

    def arm(name, group):
        nonlocal remaining
        assert remaining > 0
        earlier.MAX_UPDATES = min(ARM_LIMIT, remaining)
        result = earlier.scan(group, vertical_bound=True)
        advances = result["layers"][-1]["advances"]
        remaining -= advances
        reports[name] = result
        print(name, len(group), advances, result["complete"], flush=True)
        return result["complete"]

    combined = arm("combined", roots)
    finished = combined
    if not combined:
        finished = True
        for height, group in sorted(by_height.items()):
            if remaining == 0:
                finished = False
                break
            finished = arm(f"Y{height}", group) and finished
    write_json(OUT / f"{parent}.json", dict(parent=parent, complete=finished, roots=len(roots),
                                           advances=PARENT_LIMIT - remaining, arms=reports))


def replay():
    arms = {}
    for parent in earlier.PINS:
        report = json.loads((OUT / f"{parent}.json").read_text())
        assert report["parent"] == parent
        arms.update({f"{parent}-{name}": arm for name, arm in report["arms"].items()})
    ground = OUT / "ground-stock.json"
    if ground.exists():
        arms["stock-ground-equivalent"] = json.loads(ground.read_text())["arm"]
    selected = earlier.selected(dict(arms=arms))
    if not selected:
        print("No direct contact to replay.")
        return
    job = earlier.replay_config(scout.movie_rows(STOCK), selected)
    assert job["limits"]["max_emulated_frames"] <= 14_296
    validate_config(job, h.read_movie(STOCK)[3])
    write_json(OUT / "selected.json", selected)
    path = OUT / "replay.json"
    write_json(path, job)
    subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(STOCK),
                    "--config", str(path), "--out", str(OUT / "replay-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "model", "replay"))
    parser.add_argument("parent", nargs="?", choices=tuple(earlier.PINS))
    args = parser.parse_args()
    if (args.parent is not None) != (args.action == "model"):
        parser.error("model requires a parent, while check and replay use both")
    physics.motion = earlier.motion
    assert scout.digest(STOCK) == STOCK_HASH
    verified = earlier.validate_model()
    earlier.check_cut()
    if args.action == "check":
        roots = {name: len(starts(name)) for name in earlier.PINS}
        print(dict(archived_roots=roots, verified_updates=verified, emulation=False))
    elif args.action == "model":
        model(args.parent, starts(args.parent))
    else:
        replay()


if __name__ == "__main__":
    main()
