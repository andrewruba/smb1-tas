#!/usr/bin/env python3
"""Replay the four west-floor launches and match new roof support states."""

import argparse
from collections import defaultdict
import importlib.util
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
OUT = ROOT / "local/experiments/E400"
E311 = EXPERIMENTS / "E311-four-two-native-remake-start"
SOURCE = E311 / "candidates/remake-from-r000.fm2"
PILOT = ROOT / "local/experiments/E311/fceux-transfer-001"
VERIFY = EXPERIMENTS / "E105-eight-four-nearer-fish/verify.py"
BRANCH, FIRST_END, ROOF_END = 7473, 7524, 7560
LAUNCHES = (7484, 7485, 7486, 7487)
RB, A = 65, 128


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


stairs = module("west_floor_movement", EXPERIMENTS / "E310-four-two-early-main-roof/stairs.py")
stairs.OUT = OUT
digest = stairs.roof.digest


def load(file):
    return json.loads(file.read_text())


def report(file, value):
    file.write_text(json.dumps(value, indent=2) + "\n")


def describe(frame, ram):
    p = stairs.pose(ram)
    return dict(frame=frame, x=p.x / 16, y=p.y, state=p.state, raw=p.motion[0], force=p.motion[1],
                cache=p.motion[2], facing=p.motion[3], moving=p.motion[4], running=p.motion[5],
                timer=p.motion[6], vy=p.vy, y_force=p.force, y_fraction=p.fraction, fall=p.fall,
                sides=ram[0x490], side_timer=ram[0x785], pad=ram[0x6FC])


def stock_control():
    terrain = stairs.setup_terrain()
    previous = load(E311 / "evidence.json")
    control, trace_hash = stairs.pinned(PILOT, SOURCE, BRANCH, FIRST_END)
    assert previous["transferred_sha256"] == digest(SOURCE)
    assert previous["transferred_trace_sha256"] == trace_hash
    compare_control(control)
    poses = {frame: describe(frame, control[frame]) for frame in (7473, 7478, 7486, 7501)}
    assert (poses[7473]["x"], poses[7473]["y"], poses[7473]["state"], poses[7473]["raw"]) == (574.5625, 176, 0, 40)
    assert (poses[7478]["x"], poses[7478]["y"], poses[7478]["state"], poses[7478]["vy"]) == (587.0625, 155, 1, 1)
    assert (poses[7486]["x"], poses[7486]["y"], poses[7486]["state"]) == (607.0625, 176, 0)
    assert (poses[7501]["x"], poses[7501]["y"], poses[7501]["state"]) == (644.5625, 144, 0)
    solid = stairs.wall.solid
    assert solid(607, 160) and not solid(608, 160)
    assert not solid(607, 176) and all(solid(x, 208) for x in range(560, 641, 16))
    assert not solid(703, 128) and solid(704, 128) and not solid(705, 120)
    return control, dict(movie_sha256=digest(SOURCE), trace_sha256=trace_hash, terrain_sha256=terrain,
                         checked_updates=FIRST_END - BRANCH, poses=poses)


def compare_control(rows):
    current = stairs.pose(rows[min(rows)])
    for frame in range(min(rows) + 1, max(rows) + 1):
        current = stairs.wall.step(current, rows[frame][0x6FC])
        assert current == stairs.pose(rows[frame]), (frame, current, stairs.pose(rows[frame]))


def first_trial(launch):
    inputs = {f: RB | (A if launch <= f < launch + 32 else 0) for f in range(BRANCH + 1, FIRST_END + 1)}
    return stairs.edited_trial(f"hold32-{launch}", inputs, stairs.movie_pads(SOURCE))


def movie_for(folder, case):
    path = OUT / f"{folder}-001/candidates/{case}.fm2"
    receipt = load(path.parents[1] / "run.json")
    assert receipt["candidate_sha256"][path.name] == digest(path)
    return path


def pin(movie, folder, start, end):
    for count, qt in enumerate(("offscreen", "offscreen", "minimal")):
        path = OUT / (folder if count == 0 else f"{folder}-retry-{count}")
        validation = path / "validation.json"
        if not validation.is_file():
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(path),
                            "--start", str(start), "--end", str(end)], cwd=ROOT,
                           env=dict(os.environ, QT_QPA_PLATFORM=qt, SDL_VIDEODRIVER="dummy"), check=False)
        if validation.is_file() and load(validation)["status"] == "complete":
            return stairs.pinned(path, movie, start, end)
        trace = path / "trace.csv"
        if trace.exists() and trace.stat().st_size:
            raise RuntimeError(f"Partial FCEUX replay at {path}")
    raise RuntimeError(f"No original-start FCEUX trace for {folder}")


def first_stage(pinned):
    original, proof = stock_control()
    cases = [first_trial(date) for date in LAUNCHES]
    samples = stairs.run_native("floor", SOURCE, BRANCH, FIRST_END, cases, 12_000)
    observations = []
    for launch, trial in zip(LAUNCHES, cases):
        name = trial["id"]
        movie = movie_for("floor", name)
        native = samples[name]
        assert native[BRANCH] == original[BRANCH]
        compare_control(native)
        support_frame = next(f for f in range(launch + 1, FIRST_END + 1) if native[f][0x1D] == 0)
        assert all(stairs.pose(native[f]).x == stairs.pose(original[f]).x for f in range(BRANCH, support_frame + 1))
        trace_hash = None
        if pinned:
            checked, trace_hash = pin(movie, f"fceux-{name}-001", BRANCH, FIRST_END)
            assert checked == native, name
        observations.append(dict(launch=launch, case=name, first_support=describe(support_frame, native[support_frame]),
                                 movie_sha256=digest(movie), pinned_trace_sha256=trace_hash))
    receipt = load(OUT / "floor-001/run.json")
    result = dict(control=proof, native_trace_sha256=receipt["outputs_sha256"]["trace.csv"],
                  native_counters=receipt["counters"], trials=observations)
    report(OUT / ("first.json" if pinned else "native.json"), result)
    print(json.dumps(result, indent=2))


def climb(raw_root, frame, inputs, budget, height):
    current = raw_root
    for date in range(frame + 1, ROOF_END + 1):
        budget["updates"] += 1
        assert budget["updates"] <= 24_000
        current = stairs.wall.step(current, inputs[date])
        if current.state == 0 and current.y == height:
            return date, current
    return None


def inspect_roofs():
    stock_control()
    old_movie = EXPERIMENTS / "E310-four-two-early-main-roof/candidates/early-main-roof.fm2"
    old, _ = stairs.pinned(stairs.LOCAL / "E310/fceux-pilot-001", old_movie, 7510, ROOF_END)
    compare_control(old)
    archive = module("west_floor_roof_archive", EXPERIMENTS / "E397-four-two-archived-roof-roots/roots.py")
    archived, _ = archive.read_origins()
    archive_class = archive.jump.envelope.falls.signature
    signatures = {archive_class(phase): phase for phase in (0, 248)}
    first = load(OUT / "first.json")
    eligible = []
    for row in first["trials"]:
        p = row["first_support"]
        if p["frame"] <= 7521 and (p["y"], p["raw"], p["cache"], p["state"]) == (96, 40, 40, 0):
            eligible.append(row)
    eligible = sorted(eligible, key=lambda r: (r["first_support"]["frame"], r["launch"]))[:2]
    budget, found = dict(updates=0, first_schedules=0, full_schedules=0, roof_schedules=0), {}
    for row in eligible:
        start = row["first_support"]["frame"]
        movie = movie_for("floor", row["case"])
        trace, proof = pin(movie, f"fceux-{row['case']}-001", BRANCH, FIRST_END)
        assert proof == row["pinned_trace_sha256"]
        support = stairs.pose(trace[start])
        for launch, held in product(range(7522, 7528), range(1, 4)):
            budget["first_schedules"] += 1
            pads = {date: RB | (A if launch <= date < launch + held else 0) for date in range(start + 1, ROOF_END + 1)}
            lower = climb(support, start, pads, budget, 64)
            if lower is None:
                continue
            lower_date, lower_pose = lower
            for delay, next_held in product(range(1, 4), repeat=2):
                budget["full_schedules"] += 1
                second = lower_date + delay
                if pads[second - 1] & A or second + next_held - 1 > ROOF_END:
                    continue
                complete = pads | {date: RB | A for date in range(second, second + next_held)}
                upper = climb(lower_pose, lower_date, complete, budget, 32)
                if upper is None:
                    continue
                roof_date, roof_pose = upper
                if (not 7546 <= roof_date <= ROOF_END or not 756 * 16 <= roof_pose.x < 957 * 16
                        or roof_pose.fall != 144 or roof_pose.sides != 3 or roof_pose.vy or roof_pose.force):
                    continue
                budget["roof_schedules"] += 1
                phase = signatures[archive_class(roof_pose.fraction)]
                key = phase, roof_date, roof_pose.x, roof_pose.motion
                if key in found:
                    continue
                known = (roof_pose.x, roof_pose.motion) in archived.get((phase, roof_date), {})
                found[key] = dict(first=row["case"], first_frame=start, launch=launch, hold=held, Y64=lower_date,
                                  second=second, second_hold=next_held, frame=roof_date, x=roof_pose.x / 16,
                                  motion=roof_pose.motion, fraction=roof_pose.fraction, phase=phase, known=known,
                                  pads=complete)
    assert budget["full_schedules"] <= 324
    novel = [row for row in found.values() if not row["known"]]
    novel.sort(key=lambda row: (row["frame"], -row["x"], -row["motion"][0], row["motion"]))
    choices = []
    for row in novel:
        if all(prior["phase"] != row["phase"] for prior in choices):
            choices.append(row)
    if len(choices) < 2 and novel:
        choices.extend(row for row in novel if row not in choices[:1])
    selected = []
    for i, row in enumerate(choices[:2], 1):
        base = movie_for("floor", row["first"])
        family = f"roof-{i}"
        case = stairs.edited_trial(family, row["pads"], stairs.movie_pads(base))
        native = stairs.run_native(family, base, row["first_frame"], ROOF_END, [case], 10_000)[family]
        movie = movie_for(family, family)
        pinned, trace_hash = pin(movie, f"fceux-{family}-001", row["first_frame"], ROOF_END)
        assert pinned == native
        played = describe(row["frame"], pinned[row["frame"]])
        assert (played["x"], played["y"], played["state"], played["y_fraction"]) == (row["x"], 32, 0, row["fraction"])
        assert stairs.pose(pinned[row["frame"]]).motion == row["motion"]
        selected.append({k: v for k, v in row.items() if k != "pads"} | dict(movie=str(movie.relative_to(ROOT)),
                         movie_sha256=digest(movie), trace_sha256=trace_hash, observed=played))
    result = dict(roots=len(eligible), work=budget, distinct=len(found), new=len(novel), selected=selected)
    report(OUT / "roofs.json", result)
    print(json.dumps(result, indent=2))


def match_release(remainder=False):
    roots = load(OUT / "roofs.json")["selected"]
    if remainder:
        first_path = Path(__file__).with_name("evidence-first.json")
        first = load(first_path)
        assert first["roofs"]["selected"] == roots
        assert first["releases"]["phases"]["248"]["result"]["interrupted"] == {"date": 7620, "limit": "movement"}
        assert first["releases"]["phases"]["0"]["result"]["counts"]["matches"] == 0
        roots = [row.copy() for row in roots if row["phase"] == 248]
        assert len(roots) == 1 and (roots[0]["frame"], roots[0]["x"], roots[0]["fraction"]) == (7546, 757.0625, 136)
        retained = first_path.parent / first["retained_movies"]["248"]["path"]
        assert digest(retained) == first["retained_movies"]["248"]["sha256"] == roots[0]["movie_sha256"]
        roots[0]["movie"] = str(retained.relative_to(ROOT))
    archive = module("west_floor_release_archive", EXPERIMENTS / "E397-four-two-archived-roof-roots/roots.py")
    _, tiles, control = archive.first.prelock.controls()
    benchmark, baseline = archive.first.support()
    seeds = defaultdict(dict)
    for row in roots:
        movie = ROOT / row["movie"]
        assert digest(movie) == row["movie_sha256"]
        x = round(row["x"] * 16)
        key = row["phase"], row["frame"]
        seeds[key][x, tuple(row["motion"])] = row
    remaining, end = (45_000_000 if remainder else 35_000_000), monotonic() + 120
    archive.MAX_WIDTH = 220_000
    results, unfunded = {}, []
    for phase in sorted({phase for phase, _ in seeds}):
        if remaining <= 0 or monotonic() >= end:
            unfunded.append(phase)
            continue
        if phase == 0:
            goals, fall = archive.zero.backwards(tiles)
        else:
            goals, fall = archive.first.phases.grounded.backward_falls(tiles)
        archive.MAX_MOVES = remaining
        archive.MAX_SECONDS = max(0, end - monotonic())
        if not archive.MAX_SECONDS:
            unfunded.append(phase)
            continue
        result = archive.search(phase, goals, seeds, benchmark.x)
        results[phase] = dict(goals=sum(len(value) for value in goals.values()), archived_gates=fall, result=result)
        remaining -= result["counts"].get("advances", 0)
    result = dict(verified_control=control, benchmark=baseline, phases=results, untested_phases=unfunded)
    if remainder:
        result["initial_evidence_sha256"] = digest(first_path)
    report(OUT / ("release-final.json" if remainder else "releases.json"), result)
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("native", "pin", "roofs", "release", "final"))
    args = parser.parse_args()
    if args.stage == "roofs":
        inspect_roofs()
    elif args.stage in ("release", "final"):
        match_release(remainder=args.stage == "final")
    else:
        first_stage(pinned=args.stage == "pin")


if __name__ == "__main__":
    main()
