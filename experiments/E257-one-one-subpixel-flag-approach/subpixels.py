#!/usr/bin/env python3
"""Compare late NES 1-1 steering and the real flag and castle timing."""

import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E257"
sys.path.insert(0, str(ROOT / "experiments/E256-one-one-early-stair-phases"))
import phases


scout, physics, ground, earlier = phases.scout, phases.physics, phases.ground, phases.earlier
h = phases.stair.h
FIRST, CONTACT, END = 1272, 1278, 1289
CAP_ROOTS = 768
STOCK = phases.STOCK
PARENT = phases.PARENT
VERIFY = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
OLD_SCOUT = {
    "scout": "331ec63333addfcd65c0608f486849c48eb9cb8202cb1e8c36989842b64173e9",
    "scout-neighbor": "17ebe2c2cc7cdf2de6fbad7066563bda3e362822e124cac8264892ce15d5b40f",
}


def save(path, value):
    with path.open("x") as target:
        json.dump(value, target, indent=2)
        target.write("\n")


def run(name, parent, job, *, out=OUT):
    phases.stair.validate_config(job, h.read_movie(parent)[3])
    out.mkdir(parents=True, exist_ok=True)
    config = out / f"{name}.json"
    save(config, job)
    subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--movie", str(parent), "--config", str(config),
                    "--out", str(out / f"{name}-001"), "--timeout", "240"], cwd=ROOT, check=True)


def native(name, *, out=OUT):
    folder = out / f"{name}-001"
    report = json.loads((folder / "run.json").read_text())
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    for file in ("trace.csv", "milestones.csv"):
        assert report["outputs_sha256"][file] == scout.digest(folder / file)
    return report, list(physics.rows(folder / "trace.csv")), list(physics.rows(folder / "milestones.csv"))


def archive(group):
    report, rows, _ = phases.read_native(group)
    assert report["outputs_sha256"]["milestones.csv"] == OLD_SCOUT[group]
    folder = phases.OUT / f"{group}-001/candidates"
    episodes = {}
    for row in rows:
        episode = row["episode_id"]
        if episode == "baseline":
            continue
        assert int(row["frame"]) == CONTACT
        movie = folder / f"{episode}.fm2"
        assert scout.digest(movie) == report["candidate_sha256"][movie.name]
        episodes[episode] = scout.movie_rows(movie), bytes.fromhex(row["ram_hex"])
    assert len(episodes) == 64
    return episodes


def capture_job(group, episodes):
    branch, _ = phases.GROUPS[group]
    parent = scout.movie_rows(PARENT)
    trials = []
    for name, (rows, _) in episodes.items():
        assert rows[:branch] == parent[:branch]
        assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(rows[branch:CONTACT], parent[branch:CONTACT], strict=True))
        pads = {frame: rows[frame - 1][1] for frame in range(branch + 1, CONTACT + 1)}
        trials.append(scout.trial(name, pads, parent))
    arrival = scout.event("approach", CONTACT, CONTACT, {**scout.SURFACE, "0x000e": 8})
    job = scout.config(branch, CONTACT, trials, [arrival])
    job["trace_windows"] = [dict(start_frame=FIRST, end_frame=CONTACT)]
    return job


def captured(pinned):
    first, last, prefixes, controls = {}, {}, {}, {}
    for group in OLD_SCOUT:
        episodes = archive(group)
        report, trace, _ = native(f"root-{group}")
        assert report["config"] == capture_job(group, episodes)
        frames = {(row["episode_id"], int(row["frame"])): bytes.fromhex(row["ram_hex"]) for row in trace}
        assert frames["baseline", CONTACT] == pinned[CONTACT]
        assert len(frames) == (CONTACT - FIRST + 1) * 65
        for name, (rows, expected) in episodes.items():
            assert frames[name, CONTACT] == expected
            first[name], last[name], prefixes[name] = frames[name, FIRST], expected, rows
        controls[group] = dict(roots=len(episodes), trace_sha256=report["outputs_sha256"]["trace.csv"],
                               inherited_endpoints=len(episodes))
    return first, last, prefixes, controls


def approach_plan(pinned):
    import air

    first, last, prefixes, controls = captured(pinned)
    discovered, test = air.enumerate_air(first, last)
    _, known = phases.stair.known_roots()
    for group in phases.stair.roots(pinned)[0].values():
        known.update(group)
    known.update(ground.canonical(physics.pose(ram)) for ram in last.values())
    batches = {}
    for height, shaped in sorted(discovered.items()):
        eligible = [leader for leader in shaped if ground.canonical(leader["pose"]) not in known]
        # Preserve every displacement if the per-height export cap is reached.
        by_x = defaultdict(list)
        for leader in eligible:
            by_x[leader["pose"].movement.x16].append(leader)
        ordered = [group[index] for index in range(max(map(len, by_x.values()), default=0))
                   for _, group in sorted(by_x.items(), reverse=True) if index < len(group)]
        selected = ordered[:CAP_ROOTS]
        metadata = dict(modeled=len(shaped), overlaps=len(shaped) - len(eligible),
                        selected=len(selected), omitted=len(ordered) - len(selected))
        batches[height] = (selected, metadata)
    return prefixes, controls, test, batches


def explore_job(leaders, prefixes):
    branch = 1212
    parent = scout.movie_rows(PARENT)
    trials, expected = [], {}
    for index, leader in enumerate(leaders, 1):
        name = f"shift-{index:03d}"
        source = prefixes[leader["episode"]]
        assert source[:branch] == parent[:branch]
        pads = {frame: source[frame - 1][1] for frame in range(branch + 1, FIRST + 1)}
        pads.update({frame: earlier.fm2_pad(raw | 64)
                     for frame, raw in enumerate(leader["directions"], FIRST + 1)})
        trials.append(scout.trial(name, pads, parent))
        expected[name] = leader
    job = scout.config(branch, CONTACT, trials,
                       [scout.event("arrival", CONTACT, CONTACT, {**scout.SURFACE, "0x000e": 8})])
    job["trace_windows"] = [dict(start_frame=CONTACT, end_frame=CONTACT)]
    return job, expected


def collect_approaches(pinned, plan):
    prefixes, controls, arithmetic, batches = plan
    starts, comparisons = {}, {}
    for height, (leaders, metadata) in batches.items():
        if not leaders:
            comparisons[f"Y{height}"] = metadata
            continue
        tag = f"approach-y{height}"
        job, expected = explore_job(leaders, prefixes)
        report, trace, events = native(tag)
        assert report["config"] == job and len(trace) == len(events) == len(leaders) + 1
        starts[height] = {}
        for row in trace:
            assert int(row["frame"]) == CONTACT
            name, ram = row["episode_id"], bytes.fromhex(row["ram_hex"])
            if name == "baseline":
                assert ram == pinned[CONTACT]
                continue
            planned = expected[name]
            pose = physics.pose(ram)
            assert pose == planned["pose"], (height, name, pose, planned)
            movie = OUT / f"{tag}-001/candidates/{name}.fm2"
            checksum = scout.digest(movie)
            assert checksum == report["candidate_sha256"][movie.name]
            starts[height][ground.canonical(pose)] = dict(batch=tag, episode=name, sha256=checksum,
                 source=planned["episode"], steering=planned["directions"], **phases.source_pose(pose))
        assert len(starts[height]) == len(leaders)
        comparisons[f"Y{height}"] = dict(**metadata, matched=len(starts[height]),
                                          trace_sha256=report["outputs_sha256"]["trace.csv"])
    return starts, dict(captures=controls, approach_model=arithmetic, measurements=comparisons)


def contact_model(pinned, plan):
    starts, evidence = collect_approaches(pinned, plan)
    physics.motion = earlier.motion
    checks = earlier.validate_model()
    earlier.check_cut()
    physics.step = ground.update
    earlier.viable = ground.viable
    earlier.MAX_STATES = 1_000_000
    earlier.MAX_UPDATES = 24_000_000
    arms = {}
    for height, roots in sorted(starts.items()):
        arm = earlier.scan(roots, vertical_bound=True)
        arms[f"Y{height}"] = arm
        print(f"Y{height}: {len(roots)} starts, {arm['layers'][-1]['advances']} moves, "
              f"{len(arm['results'])} direct classes, complete={arm['complete']}", flush=True)
    return dict(**evidence, checks=checks, arms=arms,
                advances=sum(arm["layers"][-1]["advances"] for arm in arms.values()))


def timing_job(candidates, *, out=OUT):
    rows = scout.movie_rows(STOCK)
    branch = scout.TIMING_BRANCH
    trials = []
    for index, lead in enumerate(candidates, 1):
        seed = lead["root"]
        movie = out / f"{seed['batch']}-001/candidates/{seed['episode']}.fm2"
        assert scout.digest(movie) == seed["sha256"]
        before = scout.movie_rows(movie)
        assert before[:branch] == rows[:branch] and before[END:scout.TIMING_END] == rows[END:scout.TIMING_END]
        assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(before, rows, strict=True))
        pads = {frame: before[frame - 1][1] for frame in range(branch + 1, END + 1)}
        pads.update({frame: earlier.fm2_pad(raw) for frame, raw in enumerate(lead["pads"], CONTACT + 1)})
        trials.append(scout.trial(f"contact-{index:02d}", pads, rows))
    milestones = scout.timing(rows, [])["milestones"]
    milestones.append(scout.event("flag", CONTACT + 1, 1405, scout.FLAG))
    job = scout.config(branch, scout.TIMING_END, trials, milestones)
    job["trace_windows"] = [dict(start_frame=CONTACT, end_frame=END), dict(start_frame=1413, end_frame=1413)]
    return job


def timed(model, *, out=OUT):
    candidates = phases.choose(model)
    report, trace, events = native("timing", out=out)
    assert report["config"] == timing_job(candidates, out=out)
    by_episode, castle = defaultdict(dict), {}
    for row in events:
        by_episode[row["episode_id"]][row["milestone_id"]] = row
    for row in trace:
        if int(row["frame"]) == 1413:
            castle[row["episode_id"]] = phases.x_position(bytes.fromhex(row["ram_hex"]))
    assert int(by_episode["baseline"]["one-two"]["frame"]) == 2486
    outcomes = []
    for index, lead in enumerate(candidates, 1):
        name = f"contact-{index:02d}"
        milestones = by_episode[name]
        timing = {kind: int(row["frame"]) for kind, row in milestones.items()}
        if lead["pads"]:
            flag = bytes.fromhex(milestones["flag"]["ram_hex"])
            assert (timing["flag"], flag[0xCE], phases.x_position(flag), flag[0x45]) == (
                lead["frame"], lead["y"], lead["x"], lead["moving"])
        outcomes.append(dict(id=name, root=lead["root"], timing=timing, castle_x_1413=castle[name],
                             contact_inputs=lead["pads"]))
    outcomes.sort(key=lambda row: (row["timing"].get("one-two", 3000),
                                   row["timing"].get("timer-write", 3000), -row["castle_x_1413"], row["id"]))
    name = outcomes[0]["id"]
    witness = out / f"timing-001/candidates/{name}.fm2"
    assert scout.digest(witness) == report["candidate_sha256"][witness.name]
    return outcomes, witness, [row for row in trace + events if row["episode_id"] == name]


def verify(model, *, replay, out=OUT, retained=HERE / "candidates/leading-contact.fm2", setup=()):
    outcomes, witness, references = timed(model, out=out)
    references.extend(setup)
    first_frame = min(int(row["frame"]) for row in references)
    attempts = sorted(out.glob("fceux-leading-*"))
    completed = [folder for folder in attempts if (folder / "validation.json").exists()
                 and phases.load_json(folder / "validation.json")["status"] == "complete"]
    if completed:
        folder = completed[-1]
    elif replay:
        next_attempt = int(attempts[-1].name.rsplit("-", 1)[1]) + 1 if attempts else 1
        folder = out / f"fceux-leading-{next_attempt:03d}"
        env = dict(os.environ)
        env.setdefault("QT_QPA_PLATFORM", "minimal")
        env.setdefault("SDL_VIDEODRIVER", "dummy")
        subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(witness), "--out", str(folder),
                        "--start", str(first_frame), "--end", str(scout.TIMING_END)], cwd=ROOT, env=env, check=True)
    else:
        raise FileNotFoundError("Run verify to record a complete pinned FCEUX replay")
    report = json.loads((folder / "validation.json").read_text())
    path = folder / "trace.csv"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == scout.digest(path)
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["hashes"]["movie"] == scout.digest(witness)
    if retained.exists():
        assert scout.digest(retained) == report["hashes"]["movie"]
    observed = {int(row["frame"]): row["ram_hex"] for row in physics.rows(path)}
    assert list(observed) == list(range(first_frame, scout.TIMING_END + 1))
    assert all(observed[int(row["frame"])] == row["ram_hex"] for row in references)
    return outcomes, dict(movie_sha256=scout.digest(witness), trace_sha256=scout.digest(path),
                          matched_full_ram_samples=len(references))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("capture", "screen", "scout", "model", "timing", "verify", "report"))
    args = parser.parse_args()
    pinned = phases.archive()
    if args.action == "capture":
        for group in OLD_SCOUT:
            run(f"root-{group}", PARENT, capture_job(group, archive(group)))
        _, _, _, controls = captured(pinned)
        print(json.dumps(controls, indent=2))
        return
    if args.action in ("screen", "scout", "model"):
        plan = approach_plan(pinned)
        prefixes, _, count, batches = plan
        if args.action == "screen":
            print(json.dumps(dict(approach_model=count, batches={y: row[1] for y, row in batches.items()}), indent=2))
        elif args.action == "scout":
            for height, (leaders, meta) in batches.items():
                if leaders:
                    print(f"Y{height}: {meta['selected']} distinct new probe approaches", flush=True)
                    run(f"approach-y{height}", PARENT, explore_job(leaders, prefixes)[0])
        else:
            save(OUT / "model.json", contact_model(pinned, plan))
        return
    result = json.loads((OUT / "model.json").read_text())
    if args.action == "timing":
        run("timing", STOCK, timing_job(phases.choose(result)))
        return
    timings, verification = verify(result, replay=args.action == "verify")
    if args.action == "report":
        reports = {}
        for height, arm in result.pop("arms").items():
            classes = arm["results"]
            reports[height] = dict(starts=len(arm["starts"]), advances=arm["layers"][-1]["advances"],
                                   complete=arm["complete"], contacts=len(classes),
                                   rightward=sum(row["moving"] == 1 for row in classes),
                                   best=min(classes, key=lambda row: (row["projected_timer_start"] or 1800,
                                       -row["projected_castle_x"], row["frame"]), default=None))
        print(json.dumps(dict(**result, contact_groups=reports, timings=timings, pinned=verification), indent=2))


if __name__ == "__main__":
    main()
