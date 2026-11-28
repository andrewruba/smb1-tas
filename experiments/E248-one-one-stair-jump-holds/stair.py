#!/usr/bin/env python3
"""Check new stair descents and actual 1-1 flag timing in stock SMB."""

import argparse
from collections import defaultdict
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "experiments/E235-one-one-remaining-flag-roots"),
                str(ROOT / "experiments/E208-one-one-higher-flag-descent"),
                str(ROOT / "scripts")]
import remaining
import higher_approach
import ground
from try_inputs_v2 import h, validate_config


OUT = ROOT / "local/experiments/E248"
earlier, scout, physics = remaining.earlier, remaining.scout, remaining.physics
PARENT = ROOT / "experiments/E164-one-one-early-stair-descent/candidates/early-stair-floor.fm2"
PARENT_SHA = "3baf33bbd2b9119d2e8c024c133a7054df3ac6eaa7c5808590448a808fd3cf59"
ARCHIVE = earlier.ARCHIVE / "fceux-early-floor-001"
TRACE_SHA = "228ade95418842b4b49be0ab2b4ffc4f02d05c6700cdf3b834bbdab1534a679a"
START, CONTACT, END = 1226, 1278, 1289
MODEL_TOTAL, MODEL_GROUP = 96_000_000, 24_000_000
BRAKES = (("cap", {}), ("left75", {1275: scout.L}), ("left77", {1277: scout.L}),
          ("both77", {1277: scout.LR}))


def archive():
    record = json.loads((ARCHIVE / "validation.json").read_text())
    tc = json.loads((ROOT / "toolchain.json").read_text())
    path = ARCHIVE / "trace.csv"
    assert record["status"] == "complete" and record["hashes"]["movie"] == scout.digest(PARENT) == PARENT_SHA
    assert record["hashes"]["rom"] == tc["baseline"]["rom_file_sha256"]
    assert record["hashes"]["emulator"] == tc["fceux"]["binary_sha256"]
    assert record["trace_sha256"] == scout.digest(path) == TRACE_SHA
    observed = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in physics.rows(path)}
    ram = observed[START]
    pose = physics.pose(ram)
    assert (pose.movement.x16, pose.y, pose.movement.state, pose.movement.speed,
            pose.movement.cache, ram[0x33], ram[0x45], pose.y_fraction, pose.movement.force,
            pose.previous_a) == (48305, 48, 0, 40, 40, 1, 1, 96, 72, False)
    return observed


def scout_job():
    rows = scout.movie_rows(PARENT)
    trials = []
    for launch, hold, (name, brake) in product(range(1227, 1235), (2, 4, 5, 6), BRAKES):
        pads = {f: rows[f - 1][1][:7] + "." for f in range(1227, 1240)}
        pads.update(dict.fromkeys(range(launch, launch + hold), "R.....BA"))
        pads.update(brake)
        trials.append(scout.trial(f"j{launch}-h{hold}-{name}", pads, rows))
    marks = [scout.event("approach", CONTACT, CONTACT, {**scout.SURFACE, "0x000e": 8})]
    job = scout.config(START, CONTACT, trials, marks)
    assert len(job["trials"]) == 128
    return job


def run(tag, movie, job):
    validate_config(job, h.read_movie(movie)[3])
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{tag}.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(path), "--out", str(OUT / f"{tag}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


def native(tag, name):
    folder = OUT / f"{tag}-001"
    receipt = json.loads((folder / "run.json").read_text())
    path = folder / name
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["outputs_sha256"][name] == scout.digest(path)
    return physics.rows(path), receipt


def known_roots():
    known = set()
    for name in earlier.PINS:
        known.update(earlier.roots(name))
        known.update(remaining.starts(name))
        known.update(higher_approach.starts(name))
    return known, {ground.canonical(p) for p in known}


def roots(observed):
    known, equivalent = known_roots()
    samples, receipt = native("scout", "milestones.csv")
    grouped, overlaps, viable_count = defaultdict(dict), 0, 0
    for row in samples:
        name = row["episode_id"]
        ram = bytes.fromhex(row["ram_hex"])
        assert int(row["frame"]) == CONTACT
        if name == "baseline":
            assert ram == observed[CONTACT]
            continue
        pose = physics.pose(ram)
        canonical = ground.canonical(pose)
        if pose in known or canonical in equivalent:
            overlaps += 1
            continue
        if not ground.viable(canonical, END - CONTACT):
            continue
        viable_count += 1
        path = OUT / "scout-001/candidates" / f"{name}.fm2"
        assert scout.digest(path) == receipt["candidate_sha256"][path.name]
        grouped[pose.y].setdefault(canonical, dict(episode=name, source_sha256=scout.digest(path),
                                                   height=pose.y, x=pose.movement.x16 / 16,
                                                   speed=pose.movement.speed, force=pose.movement.force))
    return grouped, dict(overlap_rows=overlaps, viable_rows=viable_count,
                         roots=sum(map(len, grouped.values())))


def search(observed, checks):
    arms, total = {}, 0
    groups, catalog = roots(observed)
    assert END == earlier.END and CONTACT == earlier.BRANCH
    physics.step = ground.update
    earlier.viable = ground.viable
    for y, entries in sorted(groups.items()):
        if total == MODEL_TOTAL:
            break
        earlier.MAX_UPDATES = min(MODEL_GROUP, MODEL_TOTAL - total)
        arm = earlier.scan(entries, vertical_bound=True)
        advances = arm["layers"][-1]["advances"]
        total += advances
        arms[f"Y{y}"] = arm
        print(f"Y{y}: {len(entries)} roots, {advances} advances, "
              f"{len(arm['results'])} contact classes, complete={arm['complete']}", flush=True)
    return dict(checks=checks, roots=catalog, advances=total, arms=arms,
                complete=len(groups) == len(arms) and all(arm["complete"] for arm in arms.values()))


def replay_job(result, observed):
    candidates = earlier.selected(result)
    if not candidates:
        available, _ = roots(observed)
        flattened = [item for group in available.values() for item in group.values()]
        if flattened:
            fallback = min(flattened, key=lambda row: (
                row["height"] not in (146, 150), abs(row["height"] - 149), -row["x"], row["episode"]))
        else:
            # Bounded contact pruning can exclude the entire new descent family.
            # Replay one distinctive two-update jump as a route diagnostic.
            path = OUT / "scout-001/candidates/j1232-h2-cap.fm2"
            fallback = dict(episode=path.stem, source_sha256=scout.digest(path))
        candidates = [dict(root=fallback, pads=[])]

    stock, _ = scout.PARENTS["stock"]
    rows = scout.movie_rows(stock)
    trials = [scout.trial("stock-repeat", {}, rows)]
    for index, candidate in enumerate(candidates, 1):
        seed = candidate["root"]
        movie = OUT / "scout-001/candidates" / f"{seed['episode']}.fm2"
        assert scout.digest(movie) == seed["source_sha256"]
        changed = scout.movie_rows(movie)
        assert changed[:1048] == rows[:1048] and len(changed) == len(rows)
        assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(changed, rows))
        pads = {frame: changed[frame - 1][1] for frame in range(1049, END + 1)}
        pads.update({frame: earlier.fm2_pad(raw)
                     for frame, raw in enumerate(candidate["pads"], CONTACT + 1)})
        trials.append(scout.trial(f"contact-{index:02d}", pads, rows))
    milestones = scout.timing(rows, [])["milestones"]
    milestones.append(scout.event("flag", CONTACT + 1, 1405, scout.FLAG))
    job = scout.config(1048, 2520, trials, milestones)
    job["trace_windows"] = [dict(start_frame=CONTACT, end_frame=END)]
    return job, candidates


def evidence(result, observed):
    job, candidates = replay_job(result, observed)
    trace, native_receipt = native("contact", "trace.csv")
    assert native_receipt["config"] == job
    milestones, _ = native("contact", "milestones.csv")
    rows = [row for row in trace if row["episode_id"] == "contact-01"]
    events = [row for row in milestones if row["episode_id"] == "contact-01"]
    movie = Path(__file__).with_name("candidates") / "late-stair-grab.fm2"
    assert scout.digest(movie) == native_receipt["candidate_sha256"]["contact-01.fm2"]
    pinned = OUT / "fceux-leading-001"
    control = json.loads((pinned / "validation.json").read_text())
    path = pinned / "trace.csv"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert control["status"] == "complete" and control["trace_sha256"] == scout.digest(path)
    assert control["hashes"]["movie"] == scout.digest(movie)
    assert control["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert control["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    frames = {int(row["frame"]): row["ram_hex"] for row in physics.rows(path)}
    assert list(frames) == list(range(CONTACT, 2521))
    assert all(frames[int(row["frame"])] == row["ram_hex"] for row in rows + events)
    castle = bytes.fromhex(frames[1413])
    grab = bytes.fromhex(frames[1288])
    picked = dict(episode=candidates[0]["root"]["episode"], movie_sha256=scout.digest(movie),
                  trace_sha256=scout.digest(path), matched=len(rows) + len(events),
                  timing={row["milestone_id"]: int(row["frame"]) for row in events},
                  castle_x=castle[0x6D] * 256 + castle[0x86] + castle[0x400] / 256,
                  grab=dict(x=grab[0x6D] * 256 + grab[0x86] + grab[0x400] / 256,
                            y=grab[0xCE], moving=grab[0x45]))
    arms = {name: dict(roots=len(value["starts"]), complete=value["complete"],
                       advances=value["layers"][-1]["advances"], contacts=len(value["results"]))
            for name, value in result["arms"].items()}
    return dict(parent_sha256=PARENT_SHA, parent_trace_sha256=TRACE_SHA, controls=result["checks"],
                roots=result["roots"], complete=result["complete"], advances=result["advances"],
                arms=arms, pinned=picked, model_sha256=scout.digest(OUT / "model.json"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "scout", "model", "replay", "report"))
    args = parser.parse_args()
    observed = archive()
    if args.action in ("check", "scout"):
        job = scout_job()
        if args.action == "check":
            print(validate_config(job, h.read_movie(PARENT)[3])["bounds"])
        else:
            run("scout", PARENT, job)
        return
    physics.motion = earlier.motion
    checks = earlier.validate_model()
    earlier.check_cut()
    product_path = OUT / "model.json"
    if args.action == "model":
        result = search(observed, checks)
        with product_path.open("x") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
        return
    result = json.loads(product_path.read_text())
    assert checks == result["checks"]
    if args.action == "report":
        print(json.dumps(evidence(result, observed), indent=2))
        return
    job, _ = replay_job(result, observed)
    run("contact", scout.PARENTS["stock"][0], job)


if __name__ == "__main__":
    main()
