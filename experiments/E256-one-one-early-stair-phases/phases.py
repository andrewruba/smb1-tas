#!/usr/bin/env python3
"""Compare two early stock NES stair arcs and their 1-1 flag contact."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E256"
sys.path.insert(0, str(ROOT / "experiments/E248-one-one-stair-jump-holds"))
import stair  # noqa: E402


earlier, scout, physics, ground = stair.earlier, stair.scout, stair.physics, stair.ground
PARENT = stair.PARENT
ARCHIVE = stair.ARCHIVE
STOCK = scout.PARENTS["stock"][0]
CONTACT, END, SCOUT_END = 1278, 1289, 1282
CAP_GROUP = 24_000_000
B, LB, RBA = "......B.", ".L....B.", "R.....BA"
CANDIDATE = HERE / "candidates/early-stair-contact.fm2"
FCEUX = OUT / "fceux-leading-001"
NEIGHBOR_CANDIDATE = HERE / "candidates/neighbor-stair-contact.fm2"
NEIGHBOR_FCEUX = OUT / "fceux-neighbor-001"
PINS = {
    "experiments/E127-one-one-flag-contact-model/screen.py":
        "d8280cce22d5fdcee47b55eb4849e053880d568e6397956a768d97fd4d0ec539",
    "experiments/E167-one-one-early-stair-input-screen/screen_contact.py":
        "cf7aeea8d0e726a44e2c483b7517cddbf679faab0b9c264a94a26aa16822ca8f",
    "experiments/E235-one-one-remaining-flag-roots/ground.py":
        "e765d1ab9c86db21b0e0c92cdb0d885553477f3ea297516822a94a0a57c8ca82",
    "external/smb1-disassembly/src/prg.asm":
        "01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137",
}
OVERLAP_PINS = {
    "local/experiments/E164/scout-stock-001/milestones.csv":
        "6a64be2d97bc894d1ee99710e5f2b9b39b859d8dfd8d60eff5f52b05b48d3dc8",
    "local/experiments/E164/scout-lead-001/milestones.csv":
        "3e436214aad604053c34e5b51cddc8ede7938cf2cb32065a8ea1deaee0c18784",
    "local/experiments/E248/scout-001/milestones.csv":
        "f21f1e133ecd9a2c63dc606caf81edfa355630050fddf0aedea8ab9cf03fe714",
}


@dataclass(frozen=True)
class Arc:
    label: str
    launch: int
    hold: int
    face_left: bool
    height: int
    fraction: int
    force: int
    early_coast: tuple = ()


GROUPS = {
    "scout": (1217, (Arc("a", 1222, 8, True, 151, 48, 168),
                     Arc("b", 1223, 7, True, 152, 192, 196))),
    "scout-neighbor": (1212, (Arc("c", 1218, 11, False, 150, 216, 8),
                              Arc("d", 1221, 9, True, 149, 200, 108, (1213, 1216)))),
}


def load_json(path):
    return json.loads(path.read_text())


def archive():
    for rel, digest in PINS.items():
        assert scout.digest(ROOT / rel) == digest, rel
    pinned = stair.archive()
    initial = physics.pose(pinned[1217])
    motion = initial.movement
    assert (motion.x16, initial.y, motion.state, motion.speed, motion.cache,
            motion.facing, motion.moving, motion.force, initial.y_fraction,
            initial.previous_a) == (47945, 48, 0, 40, 40, 2, 1, 96, 96, False)
    return pinned


def scout_job(name):
    start, arcs = GROUPS[name]
    rows = scout.movie_rows(PARENT)
    trials = []
    for arc in arcs:
        for coast in range(32):
            pads = dict.fromkeys(range(start + 1, CONTACT + 1), scout.RB)
            if arc.early_coast:
                first, last = arc.early_coast
                pads.update(dict.fromkeys(range(first, last + 1), B))
            if arc.face_left:
                pads[arc.launch - 1] = LB
            pads.update(dict.fromkeys(range(arc.launch, arc.launch + arc.hold), RBA))
            pads.update(dict.fromkeys(range(1240, 1240 + coast), B))
            pads.update(dict.fromkeys(range(1279, 1282), scout.L))
            pads[1282] = scout.N
            trials.append(scout.trial(f"{arc.label}-{coast:02d}", pads, rows))
    marks = [scout.event("approach", CONTACT, CONTACT, {**scout.SURFACE, "0x000e": 8})]
    job = scout.config(start, SCOUT_END, trials, marks)
    assert len(job["trials"]) == 64
    job["trace_windows"] = [dict(start_frame=frame, end_frame=frame)
                            for frame in (CONTACT, 1281, 1282)]
    return job


def run(name, movie, job):
    stair.validate_config(job, stair.h.read_movie(movie)[3])
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / f"{name}.json"
    with target.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(movie),
                    "--config", str(target), "--out", str(OUT / f"{name}-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


def read_native(name):
    folder = OUT / f"{name}-001"
    receipt = load_json(folder / "run.json")
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    data = {}
    for filename in ("milestones.csv", "trace.csv"):
        path = folder / filename
        assert scout.digest(path) == receipt["outputs_sha256"][filename]
        data[filename] = list(physics.rows(path))
    return receipt, data["milestones.csv"], data["trace.csv"]


def source_pose(pose):
    move = pose.movement
    return dict(x=move.x16 / 16, y=pose.y, raw_speed=move.speed, cache=move.cache,
                force=move.force, facing=move.facing, moving=move.moving,
                y_fraction=pose.y_fraction, y_speed=pose.y_speed, collision=move.collision)


def new_roots(pinned):
    for rel, digest in OVERLAP_PINS.items():
        assert scout.digest(ROOT / rel) == digest, rel
    _, known = stair.known_roots()
    previous, _ = stair.roots(pinned)
    for group in previous.values():
        known.update(group)
    starts, runs = defaultdict(dict), {}
    for name, (_, arcs) in GROUPS.items():
        folder = OUT / f"{name}-001"
        receipt, observed, trace = read_native(name)
        assert receipt["config"] == scout_job(name)
        arcs_by_label = {arc.label: arc for arc in arcs}
        assert len(observed) == 65 and len(trace) == 3 * len(observed)
        by_frame = {(row["episode_id"], int(row["frame"])): row["ram_hex"] for row in trace}
        assert all(by_frame["baseline", frame] == pinned[frame].hex() for frame in (CONTACT, 1281, 1282))
        fixed, overlaps, matched = {}, 0, 0
        for row in observed:
            episode = row["episode_id"]
            if episode == "baseline":
                continue
            assert row["ram_hex"] == by_frame[episode, CONTACT]
            label, coast = episode.split("-")
            arc = arcs_by_label[label]
            ram = bytes.fromhex(row["ram_hex"])
            pose = physics.pose(ram)
            assert (ram[0x0E], ram[0x787], tuple(ram[0x7F8:0x7FB])) == (8, 10, (3, 7, 0))
            move = pose.movement
            expected = (50385, 40, 2, arc.height, arc.fraction, (arc.force + 56 * int(coast)) % 256)
            matched += (move.x16, move.speed, move.facing, pose.y, pose.y_fraction, move.force) == expected
            if coast == "00":
                fixed[label] = {str(frame): source_pose(physics.pose(bytes.fromhex(by_frame[episode, frame])))
                                for frame in (CONTACT, 1281, 1282)}
            state = ground.canonical(pose)
            if state in known:
                overlaps += 1
                continue
            movie = folder / "candidates" / f"{episode}.fm2"
            checksum = scout.digest(movie)
            assert receipt["candidate_sha256"][movie.name] == checksum
            starts[state.y].setdefault(state, dict(batch=name, episode=episode, sha256=checksum,
                                                    **source_pose(state)))
        runs[name] = dict(changed_histories=len(observed) - 1, matched_projected_approaches=matched,
                          old_overlaps=overlaps, checkpoints=fixed,
                          restored_controls=receipt["counters"]["control_replays"],
                          milestones_sha256=receipt["outputs_sha256"]["milestones.csv"])
    return starts, runs


def model(pinned):
    starts, runs = new_roots(pinned)
    physics.motion = earlier.motion
    checks = earlier.validate_model()
    earlier.check_cut()
    physics.step = ground.update
    earlier.viable = ground.viable
    earlier.MAX_STATES = 1_000_000
    earlier.MAX_UPDATES = CAP_GROUP
    assert len(starts) <= 4
    arms = {}
    for height, roots in sorted(starts.items()):
        result = earlier.scan(roots, vertical_bound=True)
        arms[f"Y{height}"] = result
        print(f"Y{height}: {len(roots)} roots, {result['layers'][-1]['advances']} moves, "
              f"{len(result['results'])} direct classes, complete={result['complete']}", file=sys.stderr)
    advances = sum(arm["layers"][-1]["advances"] for arm in arms.values())
    assert advances <= 4 * CAP_GROUP
    return dict(scouts=runs, model_checks=checks, advances=advances, arms=arms)


def choose(report):
    priorities = earlier.selected(report)
    roots, outcomes = set(), set()
    selected = []

    def add(lead):
        seed = lead["root"]
        key = seed["batch"], seed["episode"], tuple(lead["pads"])
        signature = tuple(lead.get(field) for field in (
            "frame", "y", "x", "moving", "projected_timer_start"))
        if key not in roots and (not lead["pads"] or signature not in outcomes):
            roots.add(key)
            outcomes.add(signature)
            selected.append(lead)

    for lead in priorities:
        add(lead)
    for arm in report["arms"].values():
        if len(selected) == 6:
            break
        if arm["results"]:
            ranked = sorted(arm["results"], key=lambda lead: (
                lead["projected_timer_start"] or 1800, -lead["projected_castle_x"], lead["frame"]))
            add(ranked[0])
        else:
            seed = min(arm["starts"], key=lambda row: (-row["x"], row["episode"]))
            add(dict(root=seed, pads=[]))
    assert 1 <= len(selected) <= 6
    return selected


def neighbor_leader(report):
    leads = [lead for arm in report["arms"].values() for lead in arm["results"]
             if lead["root"]["batch"] == "scout-neighbor"]
    assert leads
    return [min(leads, key=lambda lead: (
        lead["projected_timer_start"] or 1800, -lead["projected_castle_x"],
        lead["frame"], lead["root"]["y"], lead["root"]["episode"]))]


def timing_job(candidates):
    rows = scout.movie_rows(STOCK)
    branch = scout.TIMING_BRANCH
    trials = []
    for index, lead in enumerate(candidates, 1):
        seed = lead["root"]
        movie = OUT / f"{seed['batch']}-001" / "candidates" / f"{seed['episode']}.fm2"
        assert scout.digest(movie) == seed["sha256"]
        other = scout.movie_rows(movie)
        assert other[:branch] == rows[:branch] and len(other) == len(rows)
        assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(other, rows))
        assert other[END:scout.TIMING_END] == rows[END:scout.TIMING_END]
        pads = {frame: other[frame - 1][1] for frame in range(branch + 1, END + 1)}
        pads.update({frame: earlier.fm2_pad(mask)
                     for frame, mask in enumerate(lead["pads"], CONTACT + 1)})
        trials.append(scout.trial(f"contact-{index:02d}", pads, rows))
    milestones = scout.timing(rows, [])["milestones"]
    milestones.append(scout.event("flag", CONTACT + 1, 1405, scout.FLAG))
    job = scout.config(branch, scout.TIMING_END, trials, milestones)
    job["trace_windows"] = [dict(start_frame=CONTACT, end_frame=END),
                            dict(start_frame=1413, end_frame=1413)]
    return job


def x_position(ram):
    return ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256


def select(batch, candidates):
    receipt, events, trace = read_native(batch)
    assert receipt["config"] == timing_job(candidates)
    by_episode = defaultdict(dict)
    for row in events:
        by_episode[row["episode_id"]][row["milestone_id"]] = row
    assert int(by_episode["baseline"]["one-two"]["frame"]) == 2486
    trace_by_episode = {(row["episode_id"], int(row["frame"])): row["ram_hex"] for row in trace}
    outcomes = []
    for index, lead in enumerate(candidates, 1):
        name = f"contact-{index:02d}"
        milestones = by_episode[name]
        timed = {label: int(row["frame"]) for label, row in milestones.items()}
        castle_x = x_position(bytes.fromhex(trace_by_episode[name, 1413]))
        if lead["pads"]:
            ram = bytes.fromhex(milestones["flag"]["ram_hex"])
            assert (timed["flag"], ram[0xCE], x_position(ram), ram[0x45]) == (
                lead["frame"], lead["y"], lead["x"], lead["moving"]), name
        outcomes.append(dict(trial=name, source=lead["root"], modeled_pads=lead["pads"],
                             timing=timed, castle_x_1413=castle_x))
    best = min(outcomes, key=lambda result: (result["timing"].get("one-two", 3000),
               result["timing"].get("timer-write", 3000), -result["castle_x_1413"]))
    movie = OUT / f"{batch}-001" / "candidates" / f"{best['trial']}.fm2"
    assert scout.digest(movie) == receipt["candidate_sha256"][movie.name]
    return best, outcomes, movie, events + trace


def replay_evidence(best, snapshots, candidate, replay):
    receipt = load_json(replay / "validation.json")
    pins = load_json(ROOT / "toolchain.json")
    trace = replay / "trace.csv"
    checksum = scout.digest(candidate)
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == scout.digest(trace)
    assert receipt["hashes"]["movie"] == checksum
    assert receipt["hashes"]["rom"] == pins["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == pins["fceux"]["binary_sha256"]
    samples = {int(row["frame"]): row["ram_hex"] for row in physics.rows(trace)}
    assert list(samples) == list(range(CONTACT, scout.TIMING_END + 1))
    matched = 0
    for row in snapshots:
        if row["episode_id"] == best["trial"]:
            assert samples[int(row["frame"])] == row["ram_hex"]
            matched += 1
    assert matched >= END - CONTACT + 2
    return dict(movie_sha256=checksum, trace_sha256=receipt["trace_sha256"],
                matched_full_ram_samples=matched)


def witness(action, movie, candidate, replay, best, snapshots):
    if action == "select":
        candidate.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, candidate)
    assert scout.digest(movie) == scout.digest(candidate)
    if action == "verify":
        env = dict(os.environ)
        env.setdefault("QT_QPA_PLATFORM", "minimal")
        env.setdefault("SDL_VIDEODRIVER", "dummy")
        subprocess.run([sys.executable, "-B",
                        str(ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"),
                        "--movie", str(candidate), "--out", str(replay),
                        "--start", str(CONTACT), "--end", str(scout.TIMING_END)],
                       cwd=ROOT, env=env, check=True)
    if action in ("report", "verify"):
        return replay_evidence(best, snapshots, candidate, replay)
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "scout", "scout-neighbor", "model",
                                           "replay", "replay-neighbor", "select", "verify", "report"))
    action = parser.parse_args().action
    pinned = archive()
    if action in ("check", *GROUPS):
        for name in GROUPS if action == "check" else (action,):
            job = scout_job(name)
            if action == "check":
                print(name, stair.validate_config(job, stair.h.read_movie(PARENT)[3])["bounds"])
            else:
                run(name, PARENT, job)
        return
    report_path = OUT / "model.json"
    if action == "model":
        stair.remaining.write_json(report_path, model(pinned))
        return
    report = load_json(report_path)
    if action == "replay":
        run("contact", STOCK, timing_job(choose(report)))
        return
    if action == "replay-neighbor":
        run("neighbor-contact", STOCK, timing_job(neighbor_leader(report)))
        return
    best, outcomes, movie, snapshots = select("contact", choose(report))
    neighbor, neighbor_outcomes, neighbor_movie, neighbor_snapshots = select(
        "neighbor-contact", neighbor_leader(report))
    primary_pinned = witness(action, movie, CANDIDATE, FCEUX, best, snapshots)
    neighbor_pinned = witness(action, neighbor_movie, NEIGHBOR_CANDIDATE, NEIGHBOR_FCEUX,
                              neighbor, neighbor_snapshots)
    evidence = dict(parent_sha256=stair.PARENT_SHA, parent_trace_sha256=stair.TRACE_SHA,
                    compared_archives_sha256=OVERLAP_PINS, model_inputs_sha256=PINS,
                    scouts=report["scouts"], model_checks=report["model_checks"],
                    modeled_advances=report["advances"], model_sha256=scout.digest(report_path),
                    arms={name: dict(roots=len(arm["starts"]), complete=arm["complete"],
                                     advances=arm["layers"][-1]["advances"], direct_classes=len(arm["results"]))
                          for name, arm in report["arms"].items()},
                    best=best, timing=outcomes, neighbor_timing=neighbor_outcomes)
    if primary_pinned:
        evidence["pinned_fceux"] = {"primary": primary_pinned, "neighbor": neighbor_pinned}
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
