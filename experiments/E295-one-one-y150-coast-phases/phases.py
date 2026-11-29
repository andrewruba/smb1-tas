#!/usr/bin/env python3
"""Measure all running acceleration phases on the E293 stock NES Y150 arc."""

import argparse
from dataclasses import asdict, replace
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E295"
E293 = ROOT / "experiments/E293-one-one-direct-stair-low-descent"
spec = spec_from_file_location("e293", E293 / "descents.py")
previous = module_from_spec(spec)
spec.loader.exec_module(previous)
e290, earlier, physics = previous.e290, previous.earlier, previous.physics
scout, stair = previous.scout, previous.stair

FIRST, APPROACH, CONTACT = 1216, 1272, 1278
PARENTS = ("coast-y150", "run-y150")
CAP_FORCE = dict(zip(PARENTS, (88, 76), strict=True))
STOCK, STOCK_SHA = previous.STOCK, previous.STOCK_SHA
STEERING = {"R": 65, "L": 66}
PINNED_PARENT = E293 / "candidates/right-facing-y150.fm2"


def load_json(path):
    return json.loads(path.read_text())


def write_json(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")


def parents():
    archived, observed = previous.pilot()
    selected = {name: archived[name] for name in PARENTS}
    evidence = load_json(E293 / "evidence.json")
    for name, (movie, frames) in selected.items():
        assert e290.sha(movie) == observed[name]["sha256"] == evidence["pilot"][name]["sha256"]
        start = e290.pose(FIRST, frames[FIRST])
        branch = e290.pose(APPROACH, frames[APPROACH])
        assert (start["x"], start["y"], start["speed"], start["cache"], start["facing"], start["state"]) == (
            2994.0625, 59, 40, 40, 1, 1)
        assert (branch["x"], branch["y"], branch["force"]) == (3134.0625, 126, CAP_FORCE[name])
    coast = selected[PARENTS[0]][0]
    assert e290.sha(coast) == e290.sha(PINNED_PARENT) == evidence["pinned"]["sha256"]
    return selected


def phase_plan():
    choices = {}
    for count in range(APPROACH - FIRST + 1):
        for name in PARENTS:
            phase = (CAP_FORCE[name] - count * 228) % 256
            choices.setdefault(phase, (name, count))
    assert set(choices) == set(range(0, 256, 4)) and sum(count == 0 for _, count in choices.values()) == 2
    return {name: {phase: count for phase, (parent, count) in sorted(choices.items()) if parent == name}
            for name in PARENTS}


def phase_id(phase):
    return f"force-{phase:03d}"


def phase_config(rows, plan):
    trials = []
    for phase, count in plan.items():
        last = FIRST + count
        edits = []
        for first, limit, pad in ((1217, 1231, "R.....BA"), (1232, APPROACH, "R.....B.")):
            end = min(last, limit)
            if first <= end:
                assert all(row[1] == pad for row in rows[first-1:end])
                edits.append(dict(frame=first, length=end-first+1, buttons="." + pad[1:]))
        trials.append(dict(id=phase_id(phase), edits=edits))
    return e290.config(FIRST, APPROACH, trials, 48)


def run(tag, movie, job):
    OUT.mkdir(parents=True, exist_ok=True)
    config = OUT / f"{tag}.json"
    write_json(config, job)
    subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(config), "--out", str(OUT / tag), "--timeout", "180"],
                   cwd=ROOT, check=True)


def checked_phases(saved, plans):
    seeds, runs = {}, {}
    for name, (movie, archived) in saved.items():
        tag = f"phases-{name}"
        config = phase_config(scout.movie_rows(movie), plans[name])
        traces, receipt = e290.read_run(OUT / tag, config, movie)
        assert traces["baseline"] == {frame: archived[frame] for frame in range(FIRST, APPROACH + 1)}
        assert traces[phase_id(CAP_FORCE[name])] == traces["baseline"]
        reference = physics.pose(archived[APPROACH])
        for phase, count in plans[name].items():
            trial = phase_id(phase)
            frames = traces[trial]
            assert frames[FIRST] == archived[FIRST]
            pose = physics.pose(frames[APPROACH])
            assert pose == replace(reference, movement=replace(reference.movement, force=phase)), (name, phase)
            path = OUT / tag / "candidates" / f"{trial}.fm2"
            checksum = receipt["candidate_sha256"][path.name]
            assert e290.sha(path) == checksum
            seeds[phase] = (pose, dict(parent=name, coasts=count, force=phase, sha256=checksum))
        runs[name] = dict(rows=len(plans[name]), native_updates=receipt["counters"]["emulated_frames"],
                          trace_sha256=receipt["outputs_sha256"]["trace.csv"])
    assert len(seeds) == 64 and sum(row["native_updates"] for row in runs.values()) == 6240
    return seeds, runs


def archived_approaches(saved):
    e293_samples = 0
    known = set()
    for name, (movie, archived) in saved.items():
        data, _ = e290.read_run(previous.OUT / f"approach-{name}", previous.approach_job(), movie)
        assert data["baseline"] == {frame: archived[frame] for frame in range(APPROACH, CONTACT + 1)}
        for trial, trace in data.items():
            if trial == "baseline":
                continue
            for frame in range(APPROACH + 1, CONTACT + 1):
                observed = trace[frame]
                assert physics.step(physics.pose(trace[frame - 1]), observed[0x6FC]) == (
                    physics.pose(observed), observed[0x0E])
                e293_samples += 1
            known.add(physics.pose(trace[CONTACT]))
    e248_groups, _ = stair.roots(stair.archive())
    prior = set(e248_groups[150])
    assert len(known) == 78 and len(prior) == 8 and e293_samples == 768
    return known, prior, e293_samples


def steering(seeds, e293_known, e248_known):
    outcomes, distinct = {}, set()
    prior_e293, prior_e248, updates = 0, 0, 0
    for phase, (initial, source) in sorted(seeds.items()):
        layer = [(initial, "")]
        for _ in range(APPROACH + 1, CONTACT + 1):
            next_layer = []
            for pose, prefix in layer:
                for name, pad in STEERING.items():
                    after, engine = physics.step(pose, pad)
                    assert engine == 8 and after.movement.facing == 1 and after.movement.collision == 255
                    next_layer.append((after, prefix + name))
            updates += len(next_layer)
            layer = next_layer
        for pose, directions in layer:
            assert pose.y == 150 and pose.y_speed == 4 and pose.movement.moving == 1
            distinct.add(pose)
            if pose in e293_known:
                prior_e293 += 1
                continue
            if pose in e248_known:
                prior_e248 += 1
                continue
            witness = dict(**source, directions=directions, episode=f"{phase_id(phase)}-{directions}",
                           movement=asdict(pose))
            outcomes.setdefault(pose, witness)
    assert updates == 8064
    counts = dict(histories=4096, advances=updates, unique=len(distinct), e293_covered_histories=prior_e293,
                  e248_covered_histories=prior_e248, contact_roots=len(outcomes))
    return outcomes, counts


def model(saved, plans):
    seeds, runs = checked_phases(saved, plans)
    physics.motion = earlier.motion
    control_updates = earlier.validate_model()
    earlier.check_cut()
    known, prior, comparisons = archived_approaches(saved)
    starts, counts = steering(seeds, known, prior)
    earlier.MAX_STATES, earlier.MAX_UPDATES = 750_000, 12_000_000
    arm = earlier.scan(starts, vertical_bound=True)
    arm.pop("starts")
    return dict(phases=runs, force_schedule=[seeds[force][1] for force in sorted(seeds)], steering=counts,
                calibrated=dict(pinned=control_updates, e293_updates=comparisons), arms={"Y150": arm})


def selected_leaders(model_result):
    leads = earlier.selected(model_result)[:3]
    all_leads = model_result["arms"]["Y150"]["results"]
    qualifiers = [lead for lead in all_leads if lead["frame"] < 1288 or lead["y"] != 164 or
                  lead["projected_timer_start"] is not None and lead["projected_timer_start"] <= 1816]
    if not qualifiers and not any(lead["moving"] == 1 for lead in leads):
        rightward = [lead for lead in all_leads if lead["moving"] == 1]
        if rightward:
            leads = [min(rightward, key=lambda lead: (lead["projected_timer_start"], -lead["projected_castle_x"]))]
    return dict(zip((f"contact-{n:02d}" for n in range(1, len(leads) + 1)), leads, strict=True))


def timing_job(leaders):
    stock = scout.movie_rows(STOCK)
    job = scout.timing(stock, [])
    for trial, lead in leaders.items():
        root = lead["root"]
        path = OUT / f"phases-{root['parent']}" / "candidates" / f"{phase_id(root['force'])}.fm2"
        assert e290.sha(path) == root["sha256"]
        inputs = scout.movie_rows(path)
        assert len(stock) == len(inputs) and inputs[:scout.TIMING_BRANCH] == stock[:scout.TIMING_BRANCH]
        assert inputs[earlier.END:scout.TIMING_END] == stock[earlier.END:scout.TIMING_END]
        assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(stock, inputs, strict=True))
        overlay = {f: inputs[f-1][1] for f in range(scout.TIMING_BRANCH + 1, earlier.END + 1)}
        overlay.update({f: earlier.fm2_pad(STEERING[d]) for f, d in enumerate(root["directions"], APPROACH + 1)})
        overlay.update({f: earlier.fm2_pad(pad) for f, pad in enumerate(lead["pads"], CONTACT + 1)})
        job["trials"].append(scout.trial(trial, overlay, stock))
    job["milestones"].extend([
        scout.event("first-shaft", 1279, 1350, {**scout.ACTIVE, "0x001d": 3}),
        scout.event("direct-flag", 1279, 1289, scout.FLAG),
    ])
    job["trace_windows"] = [dict(start_frame=a, end_frame=b) for a, b in (
        (1216, 1216), (1272, 1290), (1413, 1414), (1816, 1817), (2465, 2465), (2486, 2486))]
    n = len(job["trials"])
    job["limits"] = dict(max_episodes=n+1, max_emulated_frames=scout.TIMING_BRANCH + (
        n + 2) * (scout.TIMING_END - scout.TIMING_BRANCH))
    assert job["limits"]["max_emulated_frames"] <= 9880
    return job


def timing_result(job, leaders):
    folder = OUT / "timing"
    receipt = load_json(folder / "run.json")
    assert receipt["status"] == "complete" and receipt["config"] == job
    files = {name: folder / f"{name}.csv" for name in ("milestones", "trace")}
    assert all(e290.sha(path) == receipt["outputs_sha256"][path.name] for path in files.values())
    samples, milestones = {}, {}
    for row in e290.rows(files["milestones"]):
        milestones.setdefault(row["episode_id"], {})[row["milestone_id"]] = (
            int(row["frame"]), bytes.fromhex(row["ram_hex"]))
    for row in e290.rows(files["trace"]):
        samples.setdefault(row["episode_id"], {})[int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    assert milestones["baseline"] == milestones["stock-repeat"]
    assert milestones["baseline"]["one-two"][0] == 2486
    outcome = {}
    probe_frames = (1272, 1278, 1281, 1282, 1283, 1284, 1285, 1288, 1413, 1414, 1816, 1817)
    for trial, lead in leaders.items():
        trace, marks = samples[trial], milestones.get(trial, {})
        arrival_matches = asdict(physics.pose(trace[CONTACT])) == lead["root"]["movement"]
        flag = marks.get("direct-flag")
        model_contact = (lead["frame"], lead["x"], lead["y"], lead["moving"])
        native_contact = None
        if flag:
            frame, ram = flag
            pose = e290.pose(frame, ram)
            native_contact = (frame, pose["x"], pose["y"], pose["moving"])
        outcome[trial] = dict(approach_matches=arrival_matches, direct_matches=native_contact == model_contact,
                              events={label: {**e290.pose(frame, ram),
                                      "clock": 100*ram[0x7F8] + 10*ram[0x7F9] + ram[0x7FA]}
                                      for label, (frame, ram) in marks.items()},
                              probes={frame: e290.pose(frame, trace[frame]) for frame in probe_frames})
    return outcome, samples, milestones, receipt


def pinned(leader, samples, milestones, receipt, replay):
    source = OUT / "timing/candidates" / f"{leader}.fm2"
    assert e290.sha(source) == receipt["candidate_sha256"][source.name]
    movie = HERE / "candidates/right-facing-y150-contact.fm2"
    folder = OUT / "pinned"
    if replay:
        movie.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, movie)
        subprocess.run([sys.executable, "-B", "experiments/E105-eight-four-nearer-fish/verify.py",
                        "--movie", str(movie), "--out", str(folder), "--start", str(FIRST),
                        "--end", str(scout.TIMING_END)], cwd=ROOT, check=True)
    assert e290.sha(movie) == e290.sha(source)
    validation = load_json(folder / "validation.json")
    tc = load_json(ROOT / "toolchain.json")
    trace = folder / "trace.csv"
    assert validation["status"] == "complete" and validation["trace_sha256"] == e290.sha(trace)
    assert validation["hashes"]["movie"] == e290.sha(movie)
    assert validation["hashes"]["emulator"] == tc["fceux"]["binary_sha256"]
    assert validation["hashes"]["rom"] == tc["baseline"]["rom_file_sha256"]
    observed = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in e290.rows(trace)}
    assert list(observed) == list(range(FIRST, scout.TIMING_END + 1))
    expected = dict(samples[leader])
    for frame, ram in milestones.get(leader, {}).values():
        assert frame not in expected or expected[frame] == ram
        expected[frame] = ram
    assert all(observed[frame] == ram for frame, ram in expected.items())
    return dict(movie=str(movie.relative_to(HERE)), sha256=e290.sha(movie), trace_sha256=e290.sha(trace),
                trial=leader, matched_ram_frames=len(expected))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("check", "phases", "model", "timing", "verify", "report"))
    stage = cli.parse_args().stage
    saved, plans = parents(), phase_plan()
    assert e290.sha(STOCK) == STOCK_SHA
    if stage in ("check", "phases"):
        total = 0
        for name, (movie, _) in saved.items():
            config = phase_config(scout.movie_rows(movie), plans[name])
            total += config["limits"]["max_emulated_frames"]
            stair.validate_config(config, stair.h.read_movie(movie)[3])
            if stage == "phases":
                run(f"phases-{name}", movie, config)
        assert total == 6240
        if stage == "phases":
            seeds, runs = checked_phases(saved, plans)
            print(len(seeds), runs)
        else:
            stair.validate_config(timing_job({}), stair.h.read_movie(STOCK)[3])
            print("Checked two exact parents and all 64 coasting layouts without playback.")
    elif stage == "model":
        result = model(saved, plans)
        write_json(OUT / "model.json", result)
        arm = result["arms"]["Y150"]
        print(result["steering"], arm["layers"][-1], "contacts", len(arm["results"]), "complete", arm["complete"])
    else:
        result = load_json(OUT / "model.json")
        leaders = selected_leaders(result)
        if not leaders:
            print(json.dumps(dict(model=result, timing=None, pinned=None), indent=2))
            return
        job = timing_job(leaders)
        if stage == "timing":
            run("timing", STOCK, job)
        outcome, samples, marks, receipt = timing_result(job, leaders)
        def rank(trial):
            events = outcome[trial]["events"]
            return (events.get("one-two", {}).get("frame", 9999),
                    events.get("timer-write", {}).get("frame", 9999),
                    -outcome[trial]["probes"][1413]["x"], trial)
        strongest = min(leaders, key=rank)
        if stage == "timing":
            print({trial: {label: event["frame"] for label, event in info["events"].items()}
                   for trial, info in outcome.items()})
        else:
            verification = pinned(strongest, samples, marks, receipt, stage == "verify")
            print(json.dumps(dict(model=result, leaders=leaders, timing=outcome, pinned=verification,
                                  timing_native_updates=receipt["counters"]["emulated_frames"]), indent=2))


if __name__ == "__main__":
    main()
