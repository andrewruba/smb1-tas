#!/usr/bin/env python3
"""Compare higher right-facing drops into the stock 1-1 flag base."""

import argparse
from collections import defaultdict
from itertools import zip_longest
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E259"
sys.path.insert(0, str(ROOT / "experiments/E258-one-one-right-facing-stairs"))
import right_stairs as stairs
from approach import enumerate_approaches


shared, phases, scout, physics = stairs.shared, stairs.phases, stairs.scout, stairs.physics
ground, earlier = stairs.ground, stairs.earlier
PARENT = stairs.PARENT
CANDIDATE = HERE / "candidates/leading-contact.fm2"
BRANCH, FIRST, CONTACT = stairs.BRANCH, stairs.FIRST, stairs.CONTACT
WINDOWS = (BRANCH, 1217, FIRST, CONTACT)
ARCS = {145: (1218, 12), 146: (1219, 11), 147: (1223, 8), 148: (1224, 7)}
CONTROLS = {f"e258-{phase:02d}": phase for phase in (0, 17)}
CAP = 768


def preparation(height, coasts):
    launch, hold = ARCS[height]
    pads = stairs.preparation(0)
    pads.update(dict.fromkeys(range(1218, CONTACT + 1), scout.RB))
    pads.update(dict.fromkeys(range(launch, launch + hold), scout.RB[:-1] + "A"))
    sequence = (*range(1200, 1217), *range(launch + 1, FIRST + 1))
    assert len(sequence) >= stairs.PHASES - 1
    for frame in sequence[:coasts]:
        assert pads[frame][0] == "R"
        pads[frame] = "." + pads[frame][1:]
    return pads


def phase_job():
    rows = scout.movie_rows(PARENT)
    trials = [scout.trial(f"y{height}-phase-{phase:02d}", preparation(height, phase), rows)
              for height in ARCS for phase in range(stairs.PHASES)]
    trials.extend(scout.trial(name, stairs.preparation(phase), rows) for name, phase in CONTROLS.items())
    mark = scout.event("arrival", CONTACT, CONTACT, {**scout.SURFACE, "0x000e": 8})
    job = scout.config(BRANCH, CONTACT, trials, [mark])
    assert len(trials) == len(job["trials"])
    job["trace_windows"] = [dict(start_frame=frame, end_frame=frame) for frame in WINDOWS]
    return job


def observed_phases(pinned):
    receipt, trace, events = shared.native("phases", out=OUT)
    config = phase_job()
    assert receipt["config"] == config
    by_episode = defaultdict(dict)
    for row in trace:
        by_episode[row["episode_id"]][int(row["frame"])] = row
    names = {trial["id"] for trial in config["trials"]}
    assert set(by_episode) == {"baseline", *names} and len(trace) == (len(names) + 1) * len(WINDOWS)
    assert len(events) == len(names) + 1
    baseline = by_episode.pop("baseline")
    for frame, row in baseline.items():
        ram = bytes.fromhex(row["ram_hex"])
        for field, address in stairs.BRANCH_FIELDS.items():
            assert ram[address] == int(pinned[frame][field]), (frame, field)

    _, _, e258, _ = stairs.observed_phases(pinned)
    for name, phase in CONTROLS.items():
        control = by_episode.pop(name)
        assert all(control[frame]["ram_hex"] == e258[f"phase-{phase:02d}"][frame]["ram_hex"]
                   for frame in WINDOWS)

    starts, finishes = defaultdict(dict), defaultdict(dict)
    for name, frames in by_episode.items():
        assert set(frames) == set(WINDOWS) and frames[BRANCH]["ram_hex"] == baseline[BRANCH]["ram_hex"]
        height, _ = source(name)
        upper = physics.pose(bytes.fromhex(frames[1217]["ram_hex"]))
        move = upper.movement
        assert (move.x16, upper.y, move.state, move.speed, move.cache, move.facing, move.moving) == (
            47945, 48, 0, 40, 40, 1, 1), (name, upper)
        before = bytes.fromhex(frames[FIRST]["ram_hex"])
        after = bytes.fromhex(frames[CONTACT]["ram_hex"])
        assert (before[0xCE], after[0xCE]) == (height - 24, height), (name, before[0xCE], after[0xCE])
        starts[height][name] = before
        finishes[height][name] = after
    evidence = dict(preparations=len(by_episode), restored_e258=len(CONTROLS),
                    trace_sha256=receipt["outputs_sha256"]["trace.csv"])
    return starts, finishes, by_episode, baseline, evidence


def source(episode):
    band, _, phase = episode.split("-")
    return int(band[1:]), int(phase)


def previous_positions():
    known = stairs.known_positions()
    receipt, trace, _ = shared.native("approaches", out=stairs.OUT)
    previous = phases.load_json(stairs.HERE / "evidence.json")
    assert receipt["outputs_sha256"]["trace.csv"] == previous["approaches_trace_sha256"]
    for row in trace:
        assert int(row["frame"]) == CONTACT
        known.add(ground.canonical(physics.pose(bytes.fromhex(row["ram_hex"]))))
    return known


def approach_plan(pinned, *, cap=CAP):
    first, last, rows, baseline, scout_evidence = observed_phases(pinned)
    known = previous_positions()
    plan, summaries = {}, {}
    for height in ARCS:
        groups, math = enumerate_approaches(first[height], last[height], height=height,
                                           min_x16=50368, min_speed=38)
        by_motion = defaultdict(list)
        for leader in groups[height]:
            pose = leader["pose"]
            move = pose.movement
            if ground.canonical(pose) not in known:
                by_motion[move.x16, move.speed, move.cache].append(leader)
        eligible = [leader for group in zip_longest(*by_motion.values()) for leader in group if leader is not None]
        plan[height] = selected = eligible[:cap]
        assert selected
        speed_counts = {str(speed): sum(leader["pose"].movement.speed == speed for leader in selected)
                        for speed in range(38, 41)}
        summaries[f"Y{height}"] = dict(**math, selected=len(selected), selected_by_speed=speed_counts,
            overlaps=len(groups[height]) - len(eligible), omitted=len(eligible) - len(selected))
    advances = sum(row["moves"] for row in summaries.values())
    assert advances <= 1_000_000
    evidence = dict(phases=scout_evidence, archived_poses=len(known), approach_advances=advances,
                    approaches=summaries)
    return plan, rows, baseline, evidence


def approach_job(leaders, height):
    rows = scout.movie_rows(PARENT)
    trials, expected = [], {}
    for index, leader in enumerate(leaders, 1):
        name = f"arrival-{index:03d}"
        band, phase = source(leader["episode"])
        assert band == height
        pads = preparation(height, phase)
        pads.update({frame: earlier.fm2_pad(64 | raw)
                     for frame, raw in enumerate(leader["directions"], FIRST + 1)})
        trials.append(scout.trial(name, pads, rows))
        expected[name] = leader
    mark = scout.event("arrival", CONTACT, CONTACT, {**scout.SURFACE, "0x000e": 8})
    job = scout.config(BRANCH, CONTACT, trials, [mark])
    assert len(job["trials"]) == len(leaders)
    job["trace_windows"] = [dict(start_frame=CONTACT, end_frame=CONTACT)]
    return job, expected


def positions(leaders, height, baseline):
    batch = f"approach-y{height}"
    receipt, trace, events = shared.native(batch, out=OUT)
    job, expected = approach_job(leaders, height)
    assert receipt["config"] == job and len(trace) == len(events) == len(leaders) + 1
    starts = {}
    for row in trace:
        assert int(row["frame"]) == CONTACT
        episode = row["episode_id"]
        if episode == "baseline":
            assert row["ram_hex"] == baseline[CONTACT]["ram_hex"]
            continue
        leader = expected[episode]
        pose = physics.pose(bytes.fromhex(row["ram_hex"]))
        assert pose == leader["pose"], (height, episode, pose, leader["pose"])
        movie = OUT / f"{batch}-001/candidates/{episode}.fm2"
        sha256 = scout.digest(movie)
        assert receipt["candidate_sha256"][movie.name] == sha256
        starts[ground.canonical(pose)] = dict(batch=batch, episode=episode, sha256=sha256,
            source=leader["episode"], steering=leader["directions"], **phases.source_pose(pose))
    assert len(starts) == len(leaders)
    return starts, receipt["outputs_sha256"]["trace.csv"]


def prepare_contact_model():
    physics.motion = earlier.motion
    checks = earlier.validate_model()
    earlier.check_cut()
    physics.step = ground.update
    earlier.viable = ground.viable
    earlier.MAX_STATES = 1_000_000
    earlier.MAX_UPDATES = 24_000_000
    return checks


def contact_model(plan):
    leaders, _, baseline, evidence = plan
    checks = prepare_contact_model()
    arms = {}
    for height, candidates in leaders.items():
        starts, checksum = positions(candidates, height, baseline)
        label = f"Y{height}"
        evidence["approaches"][label].update(matches=len(starts), trace_sha256=checksum)
        arm = earlier.scan(starts, vertical_bound=True)
        arms[label] = arm
        print(f"{label}: {len(starts)} starts, {arm['layers'][-1]['advances']} moves, "
              f"{len(arm['results'])} direct classes, complete={arm['complete']}", flush=True)
    return dict(**evidence, contact_checks=checks, arms=arms,
                contact_advances=sum(arm["layers"][-1]["advances"] for arm in arms.values()))


def omitted_model(pinned):
    all_poses, _, _, _ = approach_plan(pinned, cap=None)
    original = phases.load_json(OUT / "model.json")
    assert all(arm["complete"] and not arm["results"] for arm in original["arms"].values())
    checks = prepare_contact_model()
    groups = {}
    for height, candidates in all_poses.items():
        label = f"Y{height}"
        selected = original["approaches"][label]["matches"]
        assert selected == len(original["arms"][label]["starts"])
        starts = {ground.canonical(row["pose"]): dict(source=row["episode"], steering=row["directions"],
                  **phases.source_pose(row["pose"])) for row in candidates[selected:]}
        assert len(starts) == original["approaches"][label]["omitted"]
        arm = earlier.scan(starts, vertical_bound=True)
        advances = arm["layers"][-1]["advances"]
        print(f"{label} omitted: {len(starts)} modeled starts, {advances} moves, "
              f"{len(arm['results'])} direct classes, complete={arm['complete']}", flush=True)
        groups[label] = dict(starts=len(starts), advances=advances, complete=arm["complete"],
                             direct_classes=arm["results"])
    return dict(checks=checks, groups=groups,
                starts=sum(row["starts"] for row in groups.values()),
                advances=sum(row["advances"] for row in groups.values()))


def report(model, pinned, *, replay):
    outcomes, _, snapshots = shared.timed(model, out=OUT)
    _, _, preparations, _, _ = observed_phases(pinned)
    leading = outcomes[0]["root"]["source"]
    setup = [preparations[leading][frame] for frame in WINDOWS if frame < CONTACT]
    timing, verification = shared.verify(model, replay=replay, out=OUT, retained=CANDIDATE, setup=setup)
    contact_groups = {height: dict(complete=arm["complete"], starts=len(arm["starts"]),
                                  advances=arm["layers"][-1]["advances"], direct_classes=arm["results"])
                      for height, arm in model.pop("arms").items()}
    attachment = None
    for row in sorted(snapshots, key=lambda entry: int(entry["frame"])):
        ram = bytes.fromhex(row["ram_hex"])
        if ram[0x1D] == 3 and ram[0x0E] in (4, 5):
            attachment = dict(frame=int(row["frame"]), x=phases.x_position(ram), y=ram[0xCE], engine=ram[0x0E])
            break
    return dict(**model, contact_groups=contact_groups, timings=timing, first_attachment=attachment,
                pinned=verification)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "phases", "screen", "scout", "model", "omitted", "timing", "verify", "report"))
    args = parser.parse_args()
    pinned = stairs.parent_trace()
    if args.action == "phases":
        shared.run("phases", PARENT, phase_job(), out=OUT)
        print(json.dumps(observed_phases(pinned)[-1], indent=2))
    elif args.action == "check":
        job = phase_job()
        phases.stair.validate_config(job, shared.h.read_movie(PARENT)[3])
        print(f"Verified {len(job['trials'])} E259 descent and control layouts.")
    elif args.action in ("screen", "scout", "model"):
        plan = approach_plan(pinned)
        if args.action == "screen":
            print(json.dumps(plan[-1], indent=2))
        elif args.action == "scout":
            for height, leaders in plan[0].items():
                shared.run(f"approach-y{height}", PARENT, approach_job(leaders, height)[0], out=OUT)
        else:
            shared.save(OUT / "model.json", contact_model(plan))
    elif args.action == "omitted":
        shared.save(OUT / "model-omitted.json", omitted_model(pinned))
    else:
        model = phases.load_json(OUT / "model.json")
        if args.action == "timing":
            shared.run("timing", shared.STOCK, shared.timing_job(phases.choose(model), out=OUT), out=OUT)
        else:
            evidence = report(model, pinned, replay=args.action == "verify")
            if args.action == "report":
                evidence["omitted_pose_model"] = phases.load_json(OUT / "model-omitted.json")
                print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
