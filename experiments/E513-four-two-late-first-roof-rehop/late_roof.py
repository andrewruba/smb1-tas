#!/usr/bin/env python3
"""Observe late first NES 4-2 roof supports and screen their immediate rehops."""

import argparse
from collections import Counter, defaultdict
import importlib.util
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import shutil
import sys


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E513"
E310 = EXP / "E310-four-two-early-main-roof"
E122 = EXP / "E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
MOVIE = E310 / "candidates/early-main-roof.fm2"
VERIFY = EXP / "E105-eight-four-nearer-fish/verify.py"
START, LATE, END = 7534, 7570, 7597
LOCK = 7596
LAUNCHES = range(7535, 7540)
HOLDS = range(16, 33)
RB, A = 65, 128


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, filename)
    sourced = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sourced)
    return sourced


drop = module("roof_drop", EXP / "E469-four-two-delayed-roof-drop/drop.py")
stairs, jump, prior = drop.stairs, drop.jump, drop.prior
stairs.OUT = OUT
floor = drop.floor


def controls():
    terrain = stairs.setup_terrain()
    stock, sha = stairs.pinned(LOCAL / "E310/fceux-pilot-001", MOVIE, START, END)
    E310_proof = floor.load(E310 / "evidence.json")
    assert sha == E310_proof["pilot_trace_sha256"] and terrain == E310_proof["terrain_sha256"]
    _, _, _, source_inputs = stairs.h.read_movie(E122)
    _, _, _, movie_inputs = stairs.h.read_movie(MOVIE)
    assert source_inputs[:7161] == movie_inputs[:7161]
    assert (stairs.pose(stock[START]).x, stairs.pose(stock[START]).y, stairs.pose(stock[START]).motion[0]) == (
        727 * 16 + 1, 64, 40)
    for date in range(START + 1, END + 1):
        assert stairs.wall.step(stairs.pose(stock[date - 1]), stock[date][0x6fc]) == stairs.pose(stock[date]), date
    assert stock[LOCK][0x6d6] == 6 and stock[LOCK][0x723] == 1
    return stock, dict(movie_sha256=floor.digest(MOVIE), trace_sha256=sha, terrain_sha256=terrain,
                       inherited_updates=END - START, source_prefix=7161)


def describe(frame, raw):
    pose = stairs.pose(raw)
    return dict(frame=frame, x=pose.x / 16, y=pose.y, state=pose.state, motion=pose.motion,
                y_fraction=pose.fraction, y_force=pose.force, previous_a=pose.previous_a,
                camera=raw[0x71a] * 256 + raw[0x71c], warp=raw[0x6d6], lock=raw[0x723])


def first_contacts(stock):
    parent = stairs.movie_pads(MOVIE)
    recipes = {}
    for date, hold in product(LAUNCHES, HOLDS):
        name = f"j{date}-a{hold}"
        recipes[name] = {f: RB | (A if date <= f < date + hold else 0) for f in range(START + 1, END + 1)}
    trials = [stairs.edited_trial(name, pads, parent) for name, pads in recipes.items()]
    assert len(trials) == 85
    sample = stairs.run_native("late-stair", MOVIE, START, END, trials, 14_000)
    path = OUT / "late-stair-001"
    trace = path / "trace.csv"
    receipt = floor.load(path / "run.json")
    assert stairs.trace(trace, START, END, "baseline") == stock
    observed, roots = {}, {}
    model_updates = 0
    for name, frames in sample.items():
        assert frames[START] == stock[START] and all(frames[f][0x6fc] == pad for f, pad in recipes[name].items())
        before = stairs.pose(frames[START])
        contact = None
        for date in range(START + 1, END + 1):
            raw = frames[date]
            current = stairs.pose(raw)
            predicted = stairs.wall.step(before, recipes[name][date])
            assert predicted == current, (name, date, predicted, current)
            model_updates += 1
            before = current
            if contact is None and current.state == 0 and current.y == 32 and current.x >= 756 * 16:
                contact = date
        if contact is None:
            continue
        posed = stairs.pose(frames[contact])
        record = describe(contact, frames[contact])
        observed[name] = dict(first_roof=record, warp_at_7596=describe(LOCK, frames[LOCK]))
        if (contact >= LATE and posed.motion[0] == 40 and posed.x == stairs.pose(stock[contact]).x
                and frames[contact][0x490] == 255 and not frames[contact][0x785]):
            assert frames[LOCK][0x6d6] == 6 and frames[LOCK][0x723] == 1
            roots.setdefault((contact, posed), name)
    bound = dict(counters=receipt["counters"], trace_sha256=floor.digest(trace), tested=len(trials),
                 model_updates=model_updates, first_roofs=len(observed), distinct_late_roots=len(roots))
    return sample, receipt, observed, roots, bound


def compare(roots, stock):
    _, tiles, verified = drop.prelock.controls()
    work = prior.Budget(8_000_000, 150_000, 120)
    work.stage = "one_grounded_update"
    launches = defaultdict(dict)
    for date, pose in roots:
        if not pose.previous_a:
            launches[date + 1][pose.motion] = max(launches[date + 1].get(pose.motion, 0), pose.x)
        for moved in jump.ground_moves(pose.motion):
            work.move()
            launches[date + 2][moved] = max(launches[date + 2].get(moved, 0), pose.x + moved[0])
    if not launches:
        return dict(controls=verified, exact=work.receipt(), comparisons=[], launch_dates={})
    first = stairs.pose(stock[7546])
    relaxed, stats = drop.prelock.relaxed(first, 7546, tuple(sorted(launches)), tiles)
    assert not stats["interrupted"] and stats["advances"] <= 8_000_000
    cells = {date: relaxed.get((date, 25, 40), {}) for date in launches}
    rows, spent, incomplete = drop.compare(cells, dict(sorted(launches.items())), tiles, work, stats["advances"])
    assert spent <= 8_000_000
    return dict(controls=verified, relaxed_checks=stats["advances"], backward_plus_relaxed_checks=spent,
                exact=work.receipt(), comparisons=rows, incomplete=incomplete,
                launch_dates={f: len(values) for f, values in sorted(launches.items())},
                admitted_cohorts=sum(len(cell) for cell in cells.values()))


def pin(roots, sample, receipt):
    date, pose = min(roots, key=lambda key: (key[0], -key[1].x, -key[1].fraction))
    name = roots[date, pose]
    movie = OUT / "late-stair-001/candidates" / f"{name}.fm2"
    assert floor.digest(movie) == receipt["candidate_sha256"][movie.name]
    for platform in ("minimal", "offscreen"):
        path = OUT / f"fceux-{platform}"
        if not path.exists():
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(path),
                            "--start", str(START), "--end", str(END)], cwd=ROOT,
                           env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"),
                           check=False, stdout=sys.stderr)
        if (path / "complete.txt").is_file():
            rows, sha = stairs.pinned(path, movie, START, END)
            assert rows == sample[name]
            retained = HERE / "candidates/late-first-roof.fm2"
            retained.parent.mkdir(exist_ok=True)
            if not retained.exists():
                shutil.copyfile(movie, retained)
            assert floor.digest(retained) == floor.digest(movie)
            return dict(tape=name, movie_sha256=floor.digest(retained), trace_sha256=sha,
                        full_ram_samples=len(rows), first_roof=describe(date, rows[date]),
                        warp=describe(LOCK, rows[LOCK]))
    raise RuntimeError("No complete original-start replay of the late first roof contact")


def compact(full):
    measured = full["measured_late_roofs"]
    full["measured_late_roofs"] = dict(
        dates=dict(sorted(Counter(row["first_roof"]["frame"] for row in measured).items())),
        distinct_fractions=sorted({row["first_roof"]["y_fraction"] for row in measured}),
        warp_lock_7596=sum(row["warp_at_7596"]["warp"] == 6 and row["warp_at_7596"]["lock"] == 1 for row in measured))
    rehop = full["rehop"]
    rows = rehop.pop("comparisons")
    rehop.update(completed_cohorts=len(rows), admitted_pairs=sum(row["admitted"] for row in rows),
                 at_motion_maximum=sum(row["maximum_positions"] for row in rows),
                 first_pipe_supports=sum(row["first_pipe_supports"] for row in rows),
                 bypasses=sum(row["bypasses"] for row in rows),
                 qualifying=[row for row in rows if row["best"] is not None])
    return full


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pin", action="store_true")
    parser.add_argument("--first-only", action="store_true")
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    if args.report:
        print(json.dumps(compact(floor.load(OUT / "full.json")), indent=2))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    stock, proof = controls()
    sample, receipt, observed, roots, native = first_contacts(stock)
    result = dict(controls=proof, native=native, measured_late_roofs=[dict(tape=name, **observed[name])
                                                                    for name in roots.values()])
    if not args.first_only:
        result["rehop"] = compare(roots, stock)
    if args.pin and roots:
        result["pinned"] = pin(roots, sample, receipt)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
