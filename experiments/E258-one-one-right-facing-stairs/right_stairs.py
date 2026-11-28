#!/usr/bin/env python3
"""Replay and score the right-facing running approach to the 1-1 flag."""

import argparse
from collections import defaultdict
import json
from itertools import zip_longest
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E258"
sys.path.insert(0, str(ROOT / "experiments/E257-one-one-subpixel-flag-approach"))
import subpixels as shared

from approach import enumerate_approaches


phases, scout, physics = shared.phases, shared.scout, shared.physics
ground, earlier = shared.ground, shared.earlier
PARENT = ROOT / "experiments/E090-one-one-surface-lead/candidates/faster-surface-start.fm2"
ARCHIVE = ROOT / "local/experiments/E090/fceux-surface-001/trace.csv"
CANDIDATE = HERE / "candidates/leading-contact.fm2"
BRANCH, FIRST, CONTACT = 1172, shared.FIRST, shared.CONTACT
WINDOWS = (BRANCH, 1198, 1217, FIRST, CONTACT)
COAST = (*range(1200, 1217), *range(1221, 1273))
PHASES = 64
CAP = 768
PINS = {
    PARENT: "31eb15d1049b77037f865c260caebc43293b5061f0e8f25aa1c4b014ed250efd",
    ARCHIVE: "8d5141f898a6425aa59d911eb185e04052defab6c7571b789afa57667138faba",
}
BRANCH_FIELDS = {
    "engine": 0x0E, "state": 0x1D, "x_page": 0x6D, "x": 0x86, "x_sub": 0x400,
    "x_speed": 0x57, "x_absolute": 0x700, "x_force": 0x705, "facing": 0x33,
    "moving": 0x45, "y": 0xCE, "collision": 0x490, "interval": 0x77F,
}


def parent_trace():
    for path, expected in PINS.items():
        assert scout.digest(path) == expected, path
    receipt = phases.load_json(ARCHIVE.parent / "validation.json")
    toolchain = phases.load_json(ROOT / "toolchain.json")
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == PINS[ARCHIVE]
    assert receipt["hashes"]["movie"] == PINS[PARENT]
    assert receipt["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    return {int(row["frame"]): row for row in physics.rows(ARCHIVE)}


def preparation(coasts):
    pads = dict.fromkeys(range(1173, 1186), ".......A")
    pads.update(dict.fromkeys(range(1186, 1199), scout.N))
    pads.update(dict.fromkeys(range(1199, CONTACT + 1), scout.RB))
    for frame in (*range(1199, 1207), *range(1220, 1230)):
        pads[frame] = scout.RB[:-1] + "A"
    for frame in COAST[:coasts]:
        assert pads[frame][0] == "R"
        pads[frame] = "." + pads[frame][1:]
    return pads


def phase_job():
    rows = scout.movie_rows(PARENT)
    trials = [scout.trial(f"phase-{k:02d}", preparation(k), rows) for k in range(PHASES)]
    arrival = scout.event("approach", CONTACT, CONTACT, {**scout.SURFACE, "0x000e": 8})
    floor = {**scout.SURFACE, "0x000e": 8, "0x001d": 0, "0x0057": 40}
    milestones = [scout.event("first-stair", 1198, 1201, {**floor, "0x00ce": 96}),
                  scout.event("upper-stair", 1217, 1231, {**floor, "0x00ce": 48}), arrival]
    job = scout.config(BRANCH, CONTACT, trials, milestones)
    assert len(job["trials"]) == PHASES
    job["trace_windows"] = [dict(start_frame=frame, end_frame=frame) for frame in WINDOWS]
    shared.phases.stair.validate_config(job, shared.h.read_movie(PARENT)[3])
    return job


def observed_phases(pinned):
    receipt, trace, events = shared.native("phases", out=OUT)
    assert receipt["config"] == phase_job()
    by_episode = defaultdict(dict)
    for row in trace:
        by_episode[row["episode_id"]][int(row["frame"])] = row
    assert len(trace) == (PHASES + 1) * len(WINDOWS)
    for frame, row in by_episode["baseline"].items():
        ram = bytes.fromhex(row["ram_hex"])
        for field, address in BRANCH_FIELDS.items():
            assert ram[address] == int(pinned[frame][field]), (frame, field)

    milestones = {(row["episode_id"], row["milestone_id"]): int(row["frame"]) for row in events}
    assert len(milestones) == 3 * (PHASES + 1)
    assert milestones["baseline", "first-stair"] == 1201
    assert milestones["baseline", "upper-stair"] == 1231
    assert set(by_episode) == {"baseline", *(f"phase-{k:02d}" for k in range(PHASES))}
    baseline = by_episode.pop("baseline")
    first, last = {}, {}
    for episode, rows in by_episode.items():
        assert set(rows) == set(WINDOWS) and rows[BRANCH]["ram_hex"] == baseline[BRANCH]["ram_hex"]
        for frame, x16, y in ((1198, 47185, 96), (1217, 47945, 48)):
            pose = physics.pose(bytes.fromhex(rows[frame]["ram_hex"]))
            motion = pose.movement
            assert (motion.x16, pose.y, motion.state, motion.speed, motion.cache, motion.facing, motion.moving) == (
                x16, y, 0, 40, 40, 1, 1), (episode, frame, pose)
        assert milestones[episode, "first-stair"] == 1198 and milestones[episode, "upper-stair"] == 1217
        first[episode] = bytes.fromhex(rows[FIRST]["ram_hex"])
        last[episode] = bytes.fromhex(rows[CONTACT]["ram_hex"])
    evidence = dict(preparations=len(first), old_first_stair=1201, first_stair=1198,
                    old_upper_stair=1231, upper_stair=1217, parent_checks=len(baseline) * len(BRANCH_FIELDS),
                    trace_sha256=receipt["outputs_sha256"]["trace.csv"])
    return first, last, by_episode, evidence


def known_positions():
    _, known = phases.stair.known_roots()
    for group in phases.stair.roots(phases.archive())[0].values():
        known.update(group)
    for label, expected in shared.OLD_SCOUT.items():
        receipt, rows, _ = phases.read_native(label)
        assert receipt["outputs_sha256"]["milestones.csv"] == expected
        for row in rows:
            if row["episode_id"] != "baseline":
                known.add(ground.canonical(physics.pose(bytes.fromhex(row["ram_hex"]))))
    e257 = shared.HERE / "evidence.json"
    previous = phases.load_json(e257)["measurements"]
    for height, evidence in previous.items():
        receipt, trace, _ = shared.native(f"approach-{height.lower()}")
        assert receipt["outputs_sha256"]["trace.csv"] == evidence["trace_sha256"]
        for row in trace:
            if row["episode_id"] != "baseline":
                assert int(row["frame"]) == CONTACT
                known.add(ground.canonical(physics.pose(bytes.fromhex(row["ram_hex"]))))
    return known


def approach_plan(pinned):
    first, last, starts, phases_evidence = observed_phases(pinned)
    groups, math = enumerate_approaches(first, last)
    known = known_positions()
    by_x = defaultdict(list)
    for leader in groups[149]:
        pose = leader["pose"]
        if ground.canonical(pose) not in known:
            by_x[pose.movement.x16].append(leader)
    eligible = [leader for group in zip_longest(*by_x.values()) for leader in group if leader is not None]
    leaders = eligible[:CAP]
    assert leaders and math["moves"] <= 1_000_000
    observations = dict(phases=phases_evidence, approach_model=math, archived_poses=len(known),
                        overlaps=len(groups[149]) - len(eligible), selected=len(leaders),
                        omitted=len(eligible) - len(leaders))
    return leaders, starts, observations


def approach_job(leaders):
    rows = scout.movie_rows(PARENT)
    trials, expected = [], {}
    for index, leader in enumerate(leaders, 1):
        name = f"arrival-{index:03d}"
        coasts = int(leader["episode"].split("-")[1])
        pads = preparation(coasts)
        pads.update({frame: earlier.fm2_pad(64 | raw)
                     for frame, raw in enumerate(leader["directions"], FIRST + 1)})
        trials.append(scout.trial(name, pads, rows))
        expected[name] = leader
    mark = scout.event("arrival", CONTACT, CONTACT, {**scout.SURFACE, "0x000e": 8})
    job = scout.config(BRANCH, CONTACT, trials, [mark])
    assert len(job["trials"]) == len(leaders)
    job["trace_windows"] = [dict(start_frame=CONTACT, end_frame=CONTACT)]
    return job, expected


def contact_model(plan):
    leaders, _, observations = plan
    job, expected = approach_job(leaders)
    receipt, trace, events = shared.native("approaches", out=OUT)
    assert receipt["config"] == job and len(trace) == len(events) == len(expected) + 1
    _, phase_trace, _ = shared.native("phases", out=OUT)
    baseline = next(row["ram_hex"] for row in phase_trace
                    if row["episode_id"] == "baseline" and int(row["frame"]) == CONTACT)
    starts = {}
    for row in trace:
        assert int(row["frame"]) == CONTACT
        episode = row["episode_id"]
        if episode == "baseline":
            assert row["ram_hex"] == baseline
            continue
        pose = physics.pose(bytes.fromhex(row["ram_hex"]))
        leader = expected[episode]
        assert pose == leader["pose"], (episode, pose, leader["pose"])
        movie = OUT / f"approaches-001/candidates/{episode}.fm2"
        sha256 = scout.digest(movie)
        assert receipt["candidate_sha256"][movie.name] == sha256
        starts[ground.canonical(pose)] = dict(batch="approaches", episode=episode, sha256=sha256,
            source=leader["episode"], steering=leader["directions"], **phases.source_pose(pose))
    assert len(starts) == len(leaders)

    physics.motion = earlier.motion
    checks = earlier.validate_model()
    earlier.check_cut()
    physics.step = ground.update
    earlier.viable = ground.viable
    earlier.MAX_STATES = 1_000_000
    earlier.MAX_UPDATES = 24_000_000
    arm = earlier.scan(starts, vertical_bound=True)
    advances = arm["layers"][-1]["advances"]
    print(f"Y149: {len(starts)} native poses, {advances} moves, {len(arm['results'])} direct classes, "
          f"complete={arm['complete']}", flush=True)
    return dict(**observations, native_matches=len(starts), contact_checks=checks,
                approaches_trace_sha256=receipt["outputs_sha256"]["trace.csv"],
                advances=advances, arms={"Y149": arm})


def report(model, pinned, *, replay):
    outcomes, _, _ = shared.timed(model, out=OUT)
    _, _, preparations, _ = observed_phases(pinned)
    source = outcomes[0]["root"]["source"]
    setup = [preparations[source][frame] for frame in WINDOWS if frame < CONTACT]
    timings, verification = shared.verify(model, replay=replay, out=OUT, retained=CANDIDATE, setup=setup)
    arm = model.pop("arms")["Y149"]
    results = arm["results"]
    return dict(**model, contact_complete=arm["complete"], contact_layers=arm["layers"],
                direct_classes=results, rightward_classes=sum(row["moving"] == 1 for row in results),
                timings=timings, pinned=verification)


def finish_evidence():
    folder = OUT / "full-timing-001"
    measurement = phases.load_json(folder / "measurement.json")
    runtime = phases.load_json(ROOT / "toolchain.json")
    hashes = measurement["hashes"]
    assert hashes["movie"] == scout.digest(CANDIDATE)
    assert hashes["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert hashes["emulator"] == runtime["fceux"]["binary_sha256"]
    assert measurement["status"] == "complete" and measurement["full_completion"]
    assert measurement["trace_sha256"] == scout.digest(folder / "trace.csv")
    events = measurement["events"]
    frame = measurement["published_convention_frame"]
    assert events["lua_start"] == 0 and events["axe_handler"] == events["victory_transition"] == frame - 1
    images = {f"frame-{number}.png": scout.digest(folder / f"frame-{number}.png")
              for number in range(frame - 1, frame + 2)}
    baseline = ROOT / "local/experiments/E001/calibration-001/baseline-a"
    baseline_frame = phases.load_json(baseline / "measurement.json")["published_convention_frame"]
    same_images = frame == baseline_frame and all(scout.digest(baseline / name) == digest
                                                  for name, digest in images.items())
    return dict(events=events, displayed=frame, water=measurement["underwater_ready_frame"],
                trace_sha256=measurement["trace_sha256"], images=images,
                images_match_baseline=same_images)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "phases", "screen", "scout", "model", "timing", "verify", "report"))
    args = parser.parse_args()
    pinned = parent_trace()
    if args.action == "check":
        job = phase_job()
        print(f"Verified the E090 parent and {len(job['trials'])} phase layouts.")
    elif args.action == "phases":
        shared.run("phases", PARENT, phase_job(), out=OUT)
        _, _, _, observations = observed_phases(pinned)
        print(json.dumps(observations, indent=2))
    elif args.action in ("screen", "scout", "model"):
        plan = approach_plan(pinned)
        if args.action == "screen":
            print(json.dumps(plan[2], indent=2))
        elif args.action == "scout":
            shared.run("approaches", PARENT, approach_job(plan[0])[0], out=OUT)
        else:
            shared.save(OUT / "model.json", contact_model(plan))
    else:
        model = phases.load_json(OUT / "model.json")
        if args.action == "timing":
            job = shared.timing_job(phases.choose(model), out=OUT)
            shared.run("timing", shared.STOCK, job, out=OUT)
        else:
            evidence = report(model, pinned, replay=args.action == "verify")
            if args.action == "report":
                evidence["full_replay"] = finish_evidence()
                print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
