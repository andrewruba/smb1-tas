#!/usr/bin/env python3
"""Compare airborne brake-and-coast approaches to the stock 1-1 flag."""

import argparse
from dataclasses import asdict
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E331"
E295 = ROOT / "experiments/E295-one-one-y150-coast-phases"
spec = spec_from_file_location("e295", E295 / "phases.py")
previous = module_from_spec(spec)
spec.loader.exec_module(previous)
e290, earlier, physics, scout = previous.e290, previous.earlier, previous.physics, previous.scout
APPROACH, CONTACT = previous.APPROACH, previous.CONTACT
STEERING = {**previous.STEERING, "B": 64}
WITNESS = "LBBBBB"


def check_roots():
    assert e290.sha(previous.STOCK) == previous.STOCK_SHA
    saved = previous.parents()
    seeds, phases = previous.checked_phases(saved, previous.phase_plan())
    evidence = previous.load_json(E295 / "evidence.json")["model"]
    assert phases == evidence["phases"]
    physics.motion = earlier.motion
    control = earlier.validate_model()
    earlier.check_cut()
    e293, e248, updates = previous.archived_approaches(saved)
    assert dict(pinned=control, e293_updates=updates) == evidence["calibrated"]
    return seeds, phases, e293 | e248


def advancement(pose, pad):
    after, engine = physics.step(pose, pad)
    move = after.movement
    assert engine == 8 and (move.state, move.facing, move.moving, move.collision) == (1, 1, 1, 255)
    assert not after.previous_a and after.y_speed == 4 and move.speed == move.cache
    return after


def witness_case(seeds):
    initial, root = seeds[0]
    parent = previous.OUT / f"phases-{root['parent']}" / "candidates/force-000.fm2"
    assert e290.sha(parent) == root["sha256"]
    rows = scout.movie_rows(parent)
    assert rows[:scout.TIMING_BRANCH] == scout.movie_rows(previous.STOCK)[:scout.TIMING_BRANCH]
    poses = {APPROACH: initial}
    pads = {}
    for frame, label in enumerate(WITNESS, APPROACH + 1):
        pad = STEERING[label]
        pads[frame] = earlier.fm2_pad(pad)
        poses[frame] = advancement(poses[frame - 1], pad)
    pose = poses[CONTACT]
    move = pose.movement
    assert (move.x16, pose.y, move.speed, move.cache, move.force) == (50379, 150, 39, 39, 28)
    trials = [scout.trial("repeat", {}, rows), scout.trial("brake-coast", pads, rows)]
    job = e290.config(APPROACH, CONTACT, trials, 150)
    assert job["limits"]["max_emulated_frames"] <= 1400
    return parent, job, poses


def compare_witness(case):
    parent, job, poses = case
    traces, receipt = e290.read_run(OUT / "witness", job, parent)
    assert traces["baseline"] == traces["repeat"]
    assert traces["baseline"][APPROACH] == traces["brake-coast"][APPROACH]
    changed = traces["brake-coast"]
    assert {frame: physics.pose(ram) for frame, ram in changed.items()} == poses
    return dict(advances=receipt["counters"]["emulated_frames"],
                trace_sha256=receipt["outputs_sha256"]["trace.csv"],
                matches=len(poses), approach=e290.pose(CONTACT, changed[CONTACT]))


def approach_poses(seeds, archived):
    prior = set()
    coast = {}
    advances = histories = 0
    for phase, (initial, root) in sorted(seeds.items()):
        layer = [(initial, "")]
        for _ in range(APPROACH + 1, CONTACT + 1):
            layer = [(advancement(pose, pad), prefix + label)
                     for pose, prefix in layer for label, pad in STEERING.items()]
            advances += len(layer)
        for pose, directions in layer:
            assert pose.y == 150
            if "B" in directions:
                histories += 1
                coast.setdefault(pose, dict(**root, directions=directions, movement=asdict(pose),
                                             episode=f"{previous.phase_id(phase)}-{directions}"))
            else:
                prior.add(pose)
    assert (histories, advances, len(prior)) == (42560, 69888, 2166)
    covered = prior | archived
    novel = {pose: root for pose, root in coast.items() if pose not in covered}
    return novel, dict(histories=histories, advances=advances, distinct=len(coast),
                       prior_right_left=len(prior), contact_roots=len(novel))


def run(name, movie, job):
    previous.OUT = OUT
    previous.run(name, movie, job)


def timing_stage(stage, result):
    leaders = previous.selected_leaders(result)
    if not leaders:
        print(json.dumps(dict(model=result, timing=None, pinned=None), indent=2))
        return
    previous.STEERING = STEERING
    job = previous.timing_job(leaders)
    if stage == "timing":
        run("timing", previous.STOCK, job)
    previous.OUT = OUT
    outcome, samples, milestones, receipt = previous.timing_result(job, leaders)
    assert all(info["approach_matches"] and info["direct_matches"] for info in outcome.values())
    if stage == "timing":
        print({trial: {label: event["frame"] for label, event in info["events"].items()}
               for trial, info in outcome.items()})
        return

    def rank(trial):
        events = outcome[trial]["events"]
        return (events.get("one-two", {}).get("frame", 9999),
                events.get("timer-write", {}).get("frame", 9999),
                -outcome[trial]["probes"][1413]["x"], trial)

    previous.HERE = HERE
    pinned = previous.pinned(min(leaders, key=rank), samples, milestones, receipt, stage == "pin")
    print(json.dumps(dict(model=result, leaders=leaders, timing=outcome, pinned=pinned,
                          timing_native_updates=receipt["counters"]["emulated_frames"]), indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "witness", "model", "timing", "pin", "report"))
    stage = parser.parse_args().stage
    if stage in ("timing", "pin", "report"):
        timing_stage(stage, previous.load_json(OUT / "model.json"))
        return
    seeds, phases, archived = check_roots()
    case = witness_case(seeds)
    if stage == "check":
        parent, job, _ = case
        previous.stair.validate_config(job, previous.stair.h.read_movie(parent)[3])
        print("Checked E295 root evidence and the force-zero witness layout.")
        return
    if stage == "witness":
        run("witness", case[0], case[1])
        print(compare_witness(case))
        return
    witness = compare_witness(case)
    poses, steering = approach_poses(seeds, archived)
    assert case[2][CONTACT] in poses
    earlier.MAX_STATES, earlier.MAX_UPDATES = 1_000_000, 36_000_000
    arm = earlier.scan(poses, vertical_bound=True)
    arm.pop("starts")
    previous.write_json(OUT / "model.json", dict(phases=phases, witness=witness, steering=steering,
                                                 arms={"Y150": arm}))
    print(steering, arm["layers"][-1], "contacts", len(arm["results"]), "complete", arm["complete"])


if __name__ == "__main__":
    main()
