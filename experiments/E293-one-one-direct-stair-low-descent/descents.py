#!/usr/bin/env python3
"""Check two previously unplayed stock NES 1-1 running jumps from E290."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E293"
sys.path.insert(0, str(ROOT / "experiments/E248-one-one-stair-jump-holds"))
import stair

earlier, scout, physics = stair.earlier, stair.scout, stair.physics
e290_spec = spec_from_file_location("e290", ROOT / "experiments/E290-one-one-direct-high-stair/scout.py")
e290 = module_from_spec(e290_spec)
e290_spec.loader.exec_module(e290)

START, APPROACH, CONTACT = 1211, 1272, 1278
MOVIES = {
    "coast": "1ddd9b90cac7df87197ebcf640d0721db340b2fd40ac9e22831629720bb0e7ca",
    "run": "21fe7cadf52666e0ea6f4585f170e2cc848312372c1435feb01117efc883c26d",
}
JUMPS = {"y149": (1215, 17, 149, 168), "y150": (1216, 16, 150, 32)}
STOCK, STOCK_SHA = scout.PARENTS["stock"]
LEFT_B, RIGHT_B = ".L....B.", "R.....B."


def parent(name):
    movie = e290.OUT / "pilot/candidates" / f"j1175-32-{name}.fm2"
    assert e290.sha(movie) == MOVIES[name]
    return movie


def pilot_job():
    trials = []
    for name, (first, hold, _, _) in JUMPS.items():
        edits = [dict(frame=START + 1, length=first - START - 1, buttons=RIGHT_B)]
        edits.extend(e290.jump(first, hold, CONTACT, True))
        trials.append(dict(id=name, edits=edits))
    return e290.config(START, CONTACT, trials, 48)


def approach_job():
    trials = []
    for directions in product("RL", repeat=CONTACT - APPROACH):
        edits = [dict(frame=frame, length=1, buttons=RIGHT_B if direction == "R" else LEFT_B)
                 for frame, direction in enumerate(directions, APPROACH + 1)]
        trials.append(dict(id="".join(directions), edits=edits))
    return e290.config(APPROACH, CONTACT, trials, 48)


def run(tag, movie, job):
    OUT.mkdir(parents=True, exist_ok=True)
    config = OUT / f"{tag}.json"
    with config.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(config), "--out", str(OUT / tag), "--timeout", "180"],
                   cwd=ROOT, check=True)


def pilot():
    roots, observations = {}, {}
    archived, old = e290.read_run(e290.OUT / "pilot", e290.pilot_config(), e290.PARENT)
    for source in MOVIES:
        tag = f"pilot-{source}"
        data, receipt = e290.read_run(OUT / tag, pilot_job(), parent(source))
        for trial in ("baseline", *JUMPS):
            assert data[trial][START] == archived[f"j1175-32-{source}"][START]
        assert old["candidate_sha256"][parent(source).name] == MOVIES[source]
        for trial, (first, _, y, fraction) in JUMPS.items():
            frames = data[trial]
            path = OUT / tag / "candidates" / f"{trial}.fm2"
            checksum = receipt["candidate_sha256"][path.name]
            assert e290.sha(path) == checksum
            contact = e290.pose(CONTACT, frames[CONTACT])
            launch = next((e290.pose(frame, ram) for frame, ram in frames.items()
                           if ram[0x1D] == 1 and ram[0x9F] >= 128), None)
            upper = next((frame for frame, ram in frames.items()
                          if ram[0x1D] == 0 and ram[0xCE] == 48), None)
            expected = (3149.0625, y, 40, 40, 1, 1, 4, fraction, 0, 8)
            qualified = launch is not None and launch["frame"] == first and tuple(contact[k] for k in (
                "x", "y", "speed", "cache", "facing", "moving", "y_speed", "y_fraction", "y_force", "engine",
            )) == expected
            key = f"{source}-{trial}"
            observations[key] = dict(launch=launch, upper_support=upper, contact=contact, qualified=qualified,
                                     sha256=checksum, updates=receipt["counters"]["emulated_frames"])
            if qualified:
                roots[key] = (path, frames)
    return roots, observations


def model(roots):
    physics.motion = earlier.motion
    checks = earlier.validate_model()
    earlier.check_cut()
    e248_groups, _ = stair.roots(stair.archive())
    grouped = {height: {} for height in (149, 150)}
    counts = {}
    job = approach_job()
    for root, (movie, frames) in roots.items():
        tag = f"approach-{root}"
        data, receipt = e290.read_run(OUT / tag, job, movie)
        assert data["baseline"] == {frame: frames[frame] for frame in range(APPROACH, CONTACT + 1)}
        assert data["RRRRRR"] == data["baseline"]
        overlaps = 0
        for trial, trace in data.items():
            if trial == "baseline":
                continue
            assert trace[APPROACH] == frames[APPROACH]
            for frame in range(APPROACH + 1, CONTACT + 1):
                actual = trace[frame]
                predicted = physics.step(physics.pose(trace[frame-1]), actual[0x6FC])
                assert predicted == (physics.pose(actual), actual[0x0E]), (root, trial, frame)
            pose = physics.pose(trace[CONTACT])
            if pose in e248_groups.get(pose.y, {}):
                overlaps += 1
                continue
            path = OUT / tag / "candidates" / f"{trial}.fm2"
            checksum = receipt["candidate_sha256"][path.name]
            assert e290.sha(path) == checksum
            grouped[pose.y].setdefault(pose, dict(root=root, trial=trial, episode=f"{root}-{trial}", sha256=checksum))
        counts[root] = dict(rows=len(job["trials"]), matched_updates=len(job["trials"]) * (CONTACT-APPROACH),
                            e248_overlap_rows=overlaps, native_updates=receipt["counters"]["emulated_frames"])

    earlier.MAX_STATES, earlier.MAX_UPDATES = 500_000, 6_000_000
    arms = {f"Y{y}": earlier.scan(poses, vertical_bound=True) for y, poses in grouped.items() if poses}
    return dict(validated_controls=checks, approach=counts, arms=arms)


def timing_job(roots, results):
    stock = scout.movie_rows(STOCK)
    job = scout.timing(stock, [])
    comparator = min(roots, key=lambda name: (not name.endswith("y150"), name))
    movies = {"approach-comparator": (roots[comparator][0], [])}
    selected = earlier.selected(results)[:3]
    for index, lead in enumerate(selected, 1):
        root = lead["root"]
        path = OUT / f"approach-{root['root']}" / "candidates" / f"{root['trial']}.fm2"
        assert e290.sha(path) == root["sha256"]
        movies[f"contact-{index:02d}"] = path, lead["pads"]

    for label, (movie, pads) in movies.items():
        inputs = scout.movie_rows(movie)
        assert len(stock) == len(inputs) and inputs[:scout.TIMING_BRANCH] == stock[:scout.TIMING_BRANCH]
        assert inputs[earlier.END:scout.TIMING_END] == stock[earlier.END:scout.TIMING_END]
        assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(stock, inputs, strict=True))
        edits = {frame: inputs[frame - 1][1] for frame in range(scout.TIMING_BRANCH + 1, earlier.END + 1)}
        edits.update({frame: earlier.fm2_pad(mask) for frame, mask in enumerate(pads, CONTACT + 1)})
        job["trials"].append(scout.trial(label, edits, stock))

    job["milestones"].extend([
        scout.event("first-shaft", 1279, 1350, {**scout.ACTIVE, "0x001d": 3}),
        scout.event("direct-flag", 1279, 1289, scout.FLAG),
    ])
    job["trace_windows"] = [dict(start_frame=a, end_frame=b) for a, b in ((1211, 1293), (1413, 1414),
                                                                         (1816, 1817), (2465, 2465),
                                                                         (2486, 2486))]
    count = len(job["trials"])
    job["limits"] = dict(max_episodes=count + 1, max_emulated_frames=scout.TIMING_BRANCH + (
        count + 2) * (scout.TIMING_END - scout.TIMING_BRANCH))
    assert job["limits"]["max_emulated_frames"] <= 11_352
    return job, comparator, selected


def timing_result(job):
    folder = OUT / "timing"
    receipt = json.loads((folder / "run.json").read_text())
    path = folder / "milestones.csv"
    assert receipt["status"] == "complete" and receipt["config"] == job
    assert receipt["outputs_sha256"][path.name] == e290.sha(path)
    trace = folder / "trace.csv"
    assert receipt["outputs_sha256"][trace.name] == e290.sha(trace)
    events = {}
    for row in e290.rows(path):
        trial = row["episode_id"]
        label = row["milestone_id"]
        events.setdefault(trial, {}).setdefault(label, (int(row["frame"]), bytes.fromhex(row["ram_hex"])))
    def time(milestones, label):
        return milestones.get(label, (9999, None))[0]
    assert time(events["baseline"], "one-two") == 2486
    assert time(events["stock-repeat"], "one-two") == 2486
    qualifying = [name for name in events if time(events[name], "one-two") < 2486 or
                  time(events[name], "timer-write") <= 1816]
    retained = min(qualifying, key=lambda name: (time(events[name], "one-two"),
                                                time(events[name], "timer-write"), name),
                   default="approach-comparator")
    return retained, events, receipt


def timing_probes():
    sample_frames = (1278, 1281, 1282, 1283, 1284, 1285, 1288, 1413, 1414)
    selected = {}
    for row in e290.rows(OUT / "timing/trace.csv"):
        trial, frame = row["episode_id"], int(row["frame"])
        if trial not in ("baseline", "stock-repeat") and frame in sample_frames:
            selected.setdefault(trial, []).append(e290.pose(frame, bytes.fromhex(row["ram_hex"])))
    assert all([sample["frame"] for sample in group] == list(sample_frames) for group in selected.values())
    return selected


def pinned_result(trial, comparator, events, receipt, *, replay):
    source = OUT / "timing/candidates" / f"{trial}.fm2"
    fallback = trial == "approach-comparator"
    name = (f"right-facing-{comparator.split('-')[-1]}" if fallback
            else f"direct-grab-{trial.removeprefix('contact-')}")
    movie = HERE / "candidates" / f"{name}.fm2"
    assert e290.sha(source) == receipt["candidate_sha256"][source.name]
    pinned = OUT / ("pinned" if fallback else f"pinned-{trial}")
    if replay and not (pinned / "validation.json").exists():
        movie.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, movie)
        subprocess.run([sys.executable, "-B", "experiments/E105-eight-four-nearer-fish/verify.py",
                        "--movie", str(movie), "--out", str(pinned), "--start", str(START),
                        "--end", str(scout.TIMING_END)], cwd=ROOT, check=True)
    assert e290.sha(source) == e290.sha(movie)
    validation = json.loads((pinned / "validation.json").read_text())
    tc = json.loads((ROOT / "toolchain.json").read_text())
    path = pinned / "trace.csv"
    assert validation["status"] == "complete" and validation["hashes"]["movie"] == e290.sha(movie)
    assert validation["hashes"]["rom"] == tc["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == tc["fceux"]["binary_sha256"]
    assert validation["trace_sha256"] == e290.sha(path)
    frames = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in e290.rows(path)}
    assert list(frames) == list(range(START, scout.TIMING_END + 1))
    samples = dict(events[trial].values())
    for row in e290.rows(OUT / "timing/trace.csv"):
        if row["episode_id"] == trial:
            frame, ram = int(row["frame"]), bytes.fromhex(row["ram_hex"])
            assert frame not in samples or samples[frame] == ram
            samples[frame] = ram
    assert all(frames[frame] == ram for frame, ram in samples.items())
    return dict(movie=str(movie.relative_to(HERE)), sha256=e290.sha(movie), trace_sha256=e290.sha(path),
                matched_ram_frames=len(samples), trial=trial, approach=e290.pose(CONTACT, frames[CONTACT]))


def direct_timing_leader(events):
    direct = {trial: milestones for trial, milestones in events.items() if trial.startswith("contact-")
              and "direct-flag" in milestones and "one-two" in milestones}
    return min(direct, key=lambda trial: (direct[trial]["one-two"][0], direct[trial]["castle"][0], trial),
               default=None)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("check", "pilot", "approach", "model", "timing", "verify", "report"))
    stage = cli.parse_args().stage
    assert e290.sha(STOCK) == STOCK_SHA
    if stage == "check":
        stock = scout.movie_rows(STOCK)
        for name in MOVIES:
            inputs = scout.movie_rows(parent(name))
            assert inputs[:scout.TIMING_BRANCH] == stock[:scout.TIMING_BRANCH]
            assert inputs[earlier.END:scout.TIMING_END] == stock[earlier.END:scout.TIMING_END]
            for job in (pilot_job(), approach_job()):
                stair.validate_config(job, stair.h.read_movie(parent(name))[3])
        assert sum(pilot_job()["limits"]["max_emulated_frames"] for _ in MOVIES) == 2958
        assert approach_job()["limits"]["max_emulated_frames"] * 4 == 6672
        earlier.validate_model()
        print("Checked exact parent movies, four jump layouts and 256 possible steering layouts.")
    elif stage == "pilot":
        for name in MOVIES:
            run(f"pilot-{name}", parent(name), pilot_job())
        print(json.dumps(pilot()[1], indent=2))
    else:
        roots, observations = pilot()
        if not roots:
            print(json.dumps(dict(pilot=observations, message="No jump met its predicted approach."), indent=2))
            return
        if stage == "approach":
            for name, (movie, _) in roots.items():
                run(f"approach-{name}", movie, approach_job())
        elif stage == "model":
            results = model(roots)
            with (OUT / "model.json").open("x") as stream:
                json.dump(results, stream, indent=2)
                stream.write("\n")
            for name, arm in results["arms"].items():
                print(name, len(arm["starts"]), arm["layers"][-1]["advances"], len(arm["results"]), arm["complete"])
        else:
            results = json.loads((OUT / "model.json").read_text())
            job, comparator, selected = timing_job(roots, results)
            if stage == "timing":
                run("timing", STOCK, job)
            retained, events, receipt = timing_result(job)
            observed = {trial: {label: {**e290.pose(frame, ram),
                        "clock": sum(digit * place for digit, place in zip(ram[0x7F8:0x7FB], (100, 10, 1)))}
                        for label, (frame, ram) in records.items()} for trial, records in events.items()}
            if stage == "timing":
                print({trial: {label: data["frame"] for label, data in records.items()}
                       for trial, records in observed.items()})
            else:
                primary = pinned_result(retained, comparator, events, receipt, replay=stage == "verify")
                direct = direct_timing_leader(events)
                secondary = None
                if direct is not None and direct != retained:
                    secondary = pinned_result(direct, comparator, events, receipt, replay=stage == "verify")
                for arm in results["arms"].values():
                    arm["roots"] = len(arm.pop("starts"))
                print(json.dumps(dict(pilot=observations, model=results, selected=selected, comparator=comparator,
                                      timing=observed, timing_probes=timing_probes(),
                                      timing_native_updates=receipt["counters"]["emulated_frames"],
                                      pinned=primary, pinned_direct=secondary), indent=2))


if __name__ == "__main__":
    main()
