#!/usr/bin/env python3
"""Check ordinary stock NES flag inputs from the direct high-stair route."""

import argparse
from collections import defaultdict
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPERIMENTS = ROOT / "experiments"
OUT = ROOT / "local/experiments/E291"
VERIFY = EXPERIMENTS / "E105-eight-four-nearer-fish/verify.py"
BRANCH, CONTACT, END = 1213, 1278, 1289
TOTAL_LIMIT, GROUP_LIMIT = 48_000_000, 18_000_000
sys.path.insert(0, str(EXPERIMENTS / "E257-one-one-subpixel-flag-approach"))
import subpixels as shared

spec = importlib.util.spec_from_file_location(
    "direct_high_stair", EXPERIMENTS / "E290-one-one-direct-high-stair/scout.py")
stairs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stairs)

scout, physics, ground, earlier = shared.scout, shared.physics, shared.ground, shared.earlier
STOCK = scout.PARENTS["stock"][0]
PARENT = stairs.WITNESS
PHASE_FRAMES = tuple(range(BRANCH + 1, 1277))
WITNESS = HERE / "candidates/earlier-brake.fm2"


def load(path):
    return json.loads(path.read_text())


def compact_pose(pose):
    move = pose.movement
    return dict(x=move.x16 / 16, y=pose.y, state=move.state, speed=move.speed, cache=move.cache,
                facing=move.facing, moving=move.moving, force=move.force, y_speed=pose.y_speed,
                y_force=pose.y_force, y_fraction=pose.y_fraction, collision=move.collision)


def pinned_root():
    witness = stairs.verified_witness()
    trace = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in physics.rows(stairs.PINNED / "trace.csv")}
    assert trace[CONTACT][0x0E] == 8 and trace[CONTACT][0x787] == 10
    assert tuple(trace[CONTACT][0x7F8:0x7FB]) == (3, 7, 0)
    assert compact_pose(physics.pose(trace[1276])) == {
        "x": 3144.0625, "y": 144, "state": 1, "speed": 40, "cache": 40, "facing": 1, "moving": 1,
        "force": 232, "y_speed": 4, "y_force": 0, "y_fraction": 200, "collision": 255}
    return trace, witness


def phase_job():
    rows = scout.movie_rows(PARENT)
    assert len(PHASE_FRAMES) == 63
    assert all(pad.startswith("R") for pad in (rows[frame - 1][1] for frame in PHASE_FRAMES))
    trials = []
    for count in range(64):
        coasts = {frame: "." + rows[frame - 1][1][1:] for frame in PHASE_FRAMES[:count]}
        trials.append(scout.trial(f"run-{count:02d}", coasts, rows))
        trials.append(scout.trial(f"brake-{count:02d}", {**coasts, 1277: ".L....B.", 1278: ".L....B."}, rows))
    mark = scout.event("approach", CONTACT, CONTACT, {**scout.SURFACE, "0x000e": 8})
    job = scout.config(BRANCH, CONTACT, trials, [mark])
    assert len(job["trials"]) == 128 and job["limits"]["max_emulated_frames"] <= 10_000
    job["trace_windows"] = [dict(start_frame=BRANCH, end_frame=CONTACT)]
    return job


def model_checks(pinned):
    physics.motion = earlier.motion
    stock = earlier.validate_model()
    earlier.check_cut()
    observed = 0
    for frame in range(1277, END + 1):
        before, after = pinned[frame - 1], pinned[frame]
        if before[0x0E] != 8:
            break
        assert physics.step(physics.pose(before), after[0x6FC]) == (physics.pose(after), after[0x0E]), frame
        observed += 1
    return dict(older_controls=stock, pinned_descent_updates=observed)


def archived_roots():
    evidence = load(Path(stairs.__file__).with_name("evidence.json"))
    groups = {}
    for root in evidence["pilot"]["selected"]:
        label = root["trial"]
        parent = stairs.OUT / "pilot/candidates" / (label + ".fm2")
        data, receipt = stairs.read_run(stairs.OUT / label, stairs.carry_config(), parent)
        for trial, frames in data.items():
            if trial == "baseline":
                continue
            movie = stairs.OUT / label / "candidates" / (trial + ".fm2")
            checksum = receipt["candidate_sha256"][movie.name]
            assert scout.digest(movie) == checksum
            ram = frames[CONTACT]
            assert tuple(ram[i] for i in (0x0E, 0x787, 0x7F8, 0x7F9, 0x7FA)) == (8, 10, 3, 7, 0)
            groups[label, trial] = (movie, checksum, ram)
    assert len(groups) == 90
    return groups


def prepared_roots(pinned):
    receipt, trace, _ = shared.native("phase", out=OUT)
    assert receipt["config"] == phase_job()
    assert receipt["hashes_sha256"]["movie"] == scout.digest(PARENT)
    by_trial = defaultdict(dict)
    for row in trace:
        by_trial[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    assert by_trial.pop("baseline") == {frame: pinned[frame] for frame in range(BRANCH, CONTACT + 1)}
    assert len(by_trial) == 128
    phases = defaultdict(set)
    results = {}
    for name, frames in by_trial.items():
        assert list(frames) == list(range(BRANCH, CONTACT + 1))
        label, count = name.split("-")
        for frame in PHASE_FRAMES:
            a, b = frames[frame], pinned[frame]
            assert tuple(a[i] for i in (0x1D, 0x6D, 0x86, 0x400, 0x71A, 0x71C, 0xCE, 0x9F, 0x416,
                                        0x433, 0x57, 0x700, 0x33, 0x45, 0x490)) == tuple(
                    b[i] for i in (0x1D, 0x6D, 0x86, 0x400, 0x71A, 0x71C, 0xCE, 0x9F, 0x416,
                                    0x433, 0x57, 0x700, 0x33, 0x45, 0x490)), (name, frame)
        assert frames[1276][0x705] == (pinned[1276][0x705] + 28 * int(count)) % 256
        phases[label].add(frames[1276][0x705])
        for frame in (1277, 1278):
            state = physics.pose(frames[frame])
            assert physics.step(physics.pose(frames[frame - 1]), frames[frame][0x6FC]) == (state, 8)
            assert state.y == pinned[frame][0xCE] and state.movement.collision == 255
        movie = OUT / "phase-001/candidates" / (name + ".fm2")
        checksum = receipt["candidate_sha256"][movie.name]
        assert scout.digest(movie) == checksum
        results["phase", name] = (movie, checksum, frames[CONTACT])
    assert all(len(group) == 64 for group in phases.values())
    return results, receipt["outputs_sha256"]["trace.csv"]


def model():
    pinned, witness = pinned_root()
    checks = model_checks(pinned)
    stored = archived_roots()
    phases, phase_hash = prepared_roots(pinned)
    groups = defaultdict(dict)
    for (batch, episode), (_, checksum, ram) in (stored | phases).items():
        pose = ground.canonical(physics.pose(ram))
        groups[pose.y].setdefault(pose, dict(batch=batch, episode=episode, sha256=checksum,
                                             **compact_pose(pose)))
    total = 0
    arms = {}
    assert all(physics.tile(x, 208) == 0x54 for x in range(3080, 3233))
    physics.step = ground.update
    earlier.viable = ground.viable
    for height, group in sorted(groups.items()):
        remaining = TOTAL_LIMIT - total
        if not remaining:
            arms[str(height)] = dict(complete=False, starts=len(group), advances=0, results=[])
            continue
        earlier.MAX_UPDATES = min(remaining, GROUP_LIMIT)
        available = {p: witness for p, witness in group.items() if ground.viable(p, END - CONTACT)}
        arm = earlier.scan(available, vertical_bound=True)
        count = arm["layers"][-1]["advances"]
        total += count
        arms[str(height)] = dict(complete=arm["complete"], starts=len(group), live=len(available),
                                 advances=count, results=arm["results"])
        print(f"Y{height}: {len(group)} starts, {len(available)} viable, {count} advances, "
              f"{len(arm['results'])} direct classes, complete={arm['complete']}", file=sys.stderr, flush=True)
    return dict(control_checks=checks, original_starts=len(stored), prepared_starts=len(phases),
                prepared_trace_sha256=phase_hash, original_witness=witness["trace_sha256"],
                advances=total, arms=arms)


def timing_job(model_report):
    stock = scout.movie_rows(STOCK)
    branch, limit = scout.TIMING_BRANCH, scout.TIMING_END
    origin = scout.movie_rows(PARENT)
    source = {frame: origin[frame - 1][1] for frame in range(branch + 1, END + 1)}
    brake = {**source, **dict.fromkeys(range(1277, 1282), ".L....B.")}
    trials = [scout.trial("earlier-brake", brake, stock)]
    selected = earlier.selected(model_report)[:4]
    if not selected:
        trials.append(scout.trial("inherited-y152", source, stock))
    leaders = {}
    for index, lead in enumerate(selected, 1):
        root = lead["root"]
        batch, episode = root["batch"], root["episode"]
        folder = OUT / "phase-001" if batch == "phase" else stairs.OUT / batch
        movie = folder / "candidates" / (episode + ".fm2")
        assert scout.digest(movie) == root["sha256"]
        before = scout.movie_rows(movie)
        assert before[:branch] == stock[:branch]
        assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(before, stock, strict=True))
        assert before[END:limit] == stock[END:limit]
        pads = {frame: before[frame - 1][1] for frame in range(branch + 1, END + 1)}
        pads.update({frame: earlier.fm2_pad(raw) for frame, raw in enumerate(lead["pads"], CONTACT + 1)})
        name = f"contact-{index:02d}"
        leaders[name] = lead
        trials.append(scout.trial(name, pads, stock))
    assert origin[:branch] == stock[:branch] and origin[END:limit] == stock[END:limit]
    assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(origin, stock, strict=True))
    marks = scout.timing(stock, [])["milestones"]
    marks.extend((scout.event("ordinary-grab", 1279, 1405, {**scout.SURFACE, "0x000e": 4}),
                  scout.event("direct-grab", 1279, END, scout.FLAG),
                  scout.event("floor", 1279, 1310, {**scout.SURFACE, "0x000e": 8, "0x001d": 0, "0x00ce": 176})))
    job = scout.config(branch, limit, trials, marks)
    job["trace_windows"] = [dict(start_frame=1276, end_frame=1293), dict(start_frame=1413, end_frame=1413)]
    assert job["limits"]["max_emulated_frames"] <= 11_352
    return job, leaders


def timed(model_report):
    job, leaders = timing_job(model_report)
    receipt, trace, events = shared.native("timing", out=OUT)
    assert receipt["config"] == job
    frames, marks = defaultdict(dict), defaultdict(dict)
    for row in trace:
        frames[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    for row in events:
        marks[row["episode_id"]][row["milestone_id"]] = int(row["frame"]), bytes.fromhex(row["ram_hex"])
    assert marks["baseline"]["one-two"][0] == 2486
    outcomes, candidates = [], {}
    for trial in job["trials"]:
        name = trial["id"]
        actual = {kind: pair[0] for kind, pair in marks[name].items()}
        projected = leaders.get(name)
        if projected:
            frame, ram = marks[name]["direct-grab"]
            pose = physics.pose(ram)
            assert (frame, pose.y, pose.movement.x16 / 16, pose.movement.moving) == (
                projected["frame"], projected["y"], projected["x"], projected["moving"])
        early = physics.pose(frames[name][1281])
        castle_ram = frames[name][1413]
        outcomes.append(dict(trial=name, events=actual, approach_1281=compact_pose(early),
                             engine_1281=frames[name][1281][0x0E], castle_x_1413=physics.extract(castle_ram).x16 / 16))
        movie = OUT / "timing-001/candidates" / (name + ".fm2")
        assert scout.digest(movie) == receipt["candidate_sha256"][movie.name]
        candidates[name] = (movie, frames[name] | {frame: ram for frame, ram in marks[name].values()})
    ranking = sorted(outcomes, key=lambda row: (row["events"].get("one-two", 9999),
                     row["events"].get("timer-write", 9999), -row["castle_x_1413"], row["trial"]))
    return outcomes, ranking[0]["trial"], candidates


def pinned_timing(name, movie, expected, *, play):
    folder = OUT / f"fceux-{name}"
    if play and not (folder / "validation.json").is_file():
        subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                        "--start", "1276", "--end", str(scout.TIMING_END)], cwd=ROOT, check=True,
                       env=dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy"))
    if play and name == "earlier-brake":
        WITNESS.parent.mkdir(exist_ok=True)
        WITNESS.write_bytes(movie.read_bytes())
    receipt = load(folder / "validation.json")
    toolchain = load(ROOT / "toolchain.json")
    trace = folder / "trace.csv"
    assert receipt["status"] == "complete" and scout.digest(trace) == receipt["trace_sha256"]
    assert receipt["hashes"]["movie"] == scout.digest(movie)
    if name == "earlier-brake":
        assert scout.digest(movie) == scout.digest(WITNESS)
    assert receipt["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    cold = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in physics.rows(trace)}
    assert all(cold[frame] == ram for frame, ram in expected.items())
    result = dict(movie_sha256=scout.digest(movie), trace_sha256=receipt["trace_sha256"],
                  matched_samples=len(expected))
    if name == "earlier-brake":
        hooks = folder / "hooks.csv"
        geometry = [(int(row["frame"]), row["site"], int(row["cpu_a"]))
                    for row in physics.rows(hooks)
                    if 1281 <= int(row["frame"]) <= 1284 and row["site"] in ("foot_check", "ground_land")]
        assert geometry == [(1282, "foot_check", 0x61), (1283, "foot_check", 0x61),
                            (1284, "foot_check", 0x54), (1284, "ground_land", 0x54)]
        result.update(foot_checks=geometry, hooks_sha256=scout.digest(hooks))
    return result


def witness(model_report, play=False):
    outcomes, name, candidates = timed(model_report)
    selected = dict.fromkeys((name, "earlier-brake"))
    proofs = {trial: pinned_timing(trial, *candidates[trial], play=play) for trial in selected}
    return dict(timings=outcomes, selected=name, pinned=proofs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "phase", "model", "timing", "verify", "report"))
    args = parser.parse_args()
    if args.action == "check":
        print(json.dumps(model_checks(pinned_root()[0]), indent=2))
        print(f"{len(phase_job()['trials'])} preparation histories")
    elif args.action == "phase":
        shared.run("phase", PARENT, phase_job(), out=OUT)
    elif args.action == "model":
        shared.save(OUT / "model.json", model())
    else:
        values = load(OUT / "model.json")
        if args.action == "timing":
            shared.run("timing", STOCK, timing_job(values)[0], out=OUT)
        else:
            observed = witness(values, play=args.action == "verify")
            print(json.dumps(dict(model=values, replay=observed), indent=2))


if __name__ == "__main__":
    main()
