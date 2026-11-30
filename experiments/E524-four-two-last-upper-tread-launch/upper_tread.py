#!/usr/bin/env python3
"""Check the last cap-speed upper stair in the stock NES 4-2 warp room."""

import argparse
from collections import Counter, defaultdict
import importlib.util
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E524"
E518 = EXP / "E518-four-two-early-high-pipe-chain"
MOVIE = E518 / "candidates/third-high-pipe-repaired-suffix.fm2"
SOURCE = EXP / "E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
VERIFY = EXP / "E105-eight-four-nearer-fish/verify.py"
START, END, LATE, LOCK = 7540, 7600, 7587, 7596
RB, RBA = "R.....B.", "R.....BA"

sys.path.insert(0, str(EXP / "E320-four-two-fast-release-source"))
import carry
carry.OUT = OUT

spec = importlib.util.spec_from_file_location("dry_late_drop", EXP / "E469-four-two-delayed-roof-drop/drop.py")
drop = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drop)
stairs, jump, prior = drop.stairs, drop.jump, drop.prior


def summarize(frame, raw):
    pose = stairs.pose(raw)
    return dict(frame=frame, x=pose.x / 16, y=pose.y, state=pose.state, motion=pose.motion,
                fraction=pose.fraction, sides=raw[0x490], timer=raw[0x785], camera=carry.camera(raw),
                warp=raw[0x6d6], locked=bool(raw[0x723]))


def authenticate():
    terrain = stairs.setup_terrain()
    folder = LOCAL / "E518/fceux-repaired-minimal"
    stock, trace = carry.pin_samples(MOVIE, folder)
    proof = carry.load(E518 / "evidence.json")["force_matched_suffix"]
    assert (trace, carry.digest(MOVIE)) == (proof["trace_sha256"], proof["movie_sha256"])
    assert carry.fm2.read_movie(MOVIE)[3][:7161] == carry.fm2.read_movie(SOURCE)[3][:7161]
    root = stock[START]
    assert (carry.x16(root), root[0xce], root[0x1d], root[0x57], root[0x705]) == (11873, 48, 0, 40, 112)
    assert root[0x750:0x752] == bytes((47, 0))
    assert all(stairs.wall.step(stairs.pose(stock[f-1]), stock[f][0x6fc]) == stairs.pose(stock[f])
               for f in range(START+1, END+1))
    assert not stairs.wall.solid(767, 67) and stairs.wall.solid(768, 67) and not stairs.wall.solid(770, 62)
    assert stock[LOCK][0x6d6] == 6 and carry.camera(stock[LOCK]) == 770
    return stock, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=trace, terrain_sha256=terrain,
                       validated_updates=END-START, source_prefix=7161, start=summarize(START, root))


def collect(stock):
    plans = {f"j{j}-a{a}": tuple(RBA if j <= f < j+a else RB for f in range(START+1, END+1))
             for j, a in product(range(7541, 7546), range(13, 33))}
    job = carry.job_for(MOVIE, START, END, plans.items(), ((START, END),))
    assert len(plans) == 100 and job["limits"]["max_emulated_frames"] <= 15_000
    rows, receipt = carry.batch("upper", MOVIE, job, True)
    assert rows.pop("baseline") == {f: stock[f] for f in range(START, END+1)}
    phases, all_dates, updates = {}, Counter(), 0
    for name, frames in rows.items():
        before = stairs.pose(frames[START])
        first = None
        for f in range(START+1, END+1):
            observed = stairs.pose(frames[f])
            assert stairs.wall.step(before, frames[f][0x6fc]) == observed, (name, f)
            updates += 1
            before = observed
            if first is None and (observed.state, observed.y) == (0, 32) and observed.x >= 756*16:
                first = f, observed
        if first is None:
            continue
        f, pose = first
        all_dates[f] += 1
        if (f >= LATE and pose.motion[0] == 40 and pose.x == carry.x16(stock[f])
                and frames[f][0x490] == 255 and not frames[f][0x785]):
            assert frames[LOCK][0x6d6] == 6 and carry.camera(frames[LOCK]) == 770
            phases.setdefault(first, name)
    return (rows, phases, receipt,
            dict(trace_sha256=receipt["trace_sha256"], tapes=receipt["trials"], advances=receipt["advances"],
                 movement_updates_checked=updates, first_roof_dates=dict(sorted(all_dates.items())),
                 distinct_late_roots=len(phases)))


def rehop(phases, finished=None):
    _, tiles, controls = drop.prelock.controls()
    base, earlier = drop.prelock.earlier_control()
    tests = prior.Budget(4_000_000 if finished is not None else 8_000_000, 150_000, 120)
    tests.stage = "ground_before_rehop"
    launches = defaultdict(dict)
    for date, pose in phases:
        current = {pose.motion: pose.x}
        for delay in (1, 2, 3):
            if delay > 1 or not pose.previous_a:
                for motion, x in current.items():
                    launches[date+delay][motion] = max(launches[date+delay].get(motion, 0), x)
            if delay == 3:
                continue
            following = {}
            for motion, x in current.items():
                for moved in jump.ground_moves(motion):
                    tests.move()
                    following[moved] = max(following.get(moved, 0), x+moved[0])
            current = following
    relaxed, proof = drop.prelock.relaxed(base, 7546, tuple(sorted(launches)), tiles)
    assert not proof["interrupted"]
    cells = {date: relaxed.get((date, 25, 40), {}) for date in launches}
    expected = {(date, value[0], date + key[0] - 1)
                for date, groups in cells.items() for key, value in groups.items()}
    assert len(expected) == sum(len(groups) for groups in cells.values())
    if finished is not None:
        assert finished <= expected
        cells = {date: {key: value for key, value in groups.items()
                        if (date, value[0], date + key[0] - 1) not in finished}
                 for date, groups in cells.items()}
        cells = {date: groups for date, groups in cells.items() if groups}
    launches = {date: motion for date, motion in launches.items() if date in cells}
    results, total, incomplete = drop.compare(cells, dict(sorted(launches.items())), tiles, tests, proof["advances"])
    assert total <= 8_000_000
    summary = [dict(launch=row["launch"], hold=row["hold"], gate=row["gate"], admitted=row["admitted"],
                    maximum_positions=row["maximum_positions"], best=row["best"]) for row in results]
    return dict(controls=controls, earlier_stair=earlier, tested_launches={f: len(rows) for f, rows in sorted(launches.items())},
                incomplete=incomplete, relaxed_backward=total, exact=tests.receipt(),
                cohort_total=len(expected), skipped=len(finished or ()), cohorts=len(results), admitted=sum(row["admitted"] for row in results),
                at_maximum=sum(row["maximum_positions"] for row in results),
                first_pipe_supports=sum(row["first_pipe_supports"] for row in results),
                bypasses=sum(row["bypasses"] for row in results), comparisons=summary)


def pin(rows, phases, receipt):
    f, pose = max(phases, key=lambda p: (p[0], p[1].x))
    name = phases[f, pose]
    movie = OUT / "upper/candidates" / f"{name}.fm2"
    assert carry.digest(movie) == receipt["candidates"][movie.name]
    for platform in ("minimal", "offscreen"):
        folder = OUT / f"fceux-{platform}"
        if not folder.exists():
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie),
                            "--out", str(folder), "--start", str(START), "--end", str(END)], cwd=ROOT,
                           env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"),
                           check=False, stdout=sys.stderr)
        if (folder / "complete.txt").is_file():
            samples, sha = carry.pin_samples(movie, folder)
            assert samples == rows[name]
            retained = HERE / "candidates/last-upper-tread.fm2"
            retained.parent.mkdir(exist_ok=True)
            if not retained.exists():
                shutil.copyfile(movie, retained)
            assert carry.digest(retained) == carry.digest(movie)
            return dict(tape=name, trace_sha256=sha, movie_sha256=carry.digest(movie),
                        matched_samples=len(samples), lip=[summarize(when, samples[when]) for when in (7544,7545,7546)],
                        warp=summarize(LOCK,samples[LOCK]), first_roof=summarize(f,samples[f]))
    raise RuntimeError(f"No complete pinned replay for {name}")


def report():
    first, finish = (carry.load(OUT / f"{name}.json") for name in ("initial", "finish"))
    for key in ("control", "native", "late_roots", "pinned"):
        assert first[key] == finish[key]
    compact = {key: first[key] for key in ("control", "native", "pinned")}
    compact["late_roof_dates"] = dict(sorted(Counter(row["frame"] for row in first["late_roots"]).items()))
    compact["rehops"] = {}
    for name, arm in (("initial", first["rehop"]), ("remaining", finish["rehop"])):
        summary = {key: value for key, value in arm.items()
                   if key not in ("comparisons", "controls", "earlier_stair", "cohort_total", "skipped")}
        summary["qualifying"] = [row for row in arm["comparisons"] if row["best"] is not None]
        compact["rehops"][name] = summary
    compact["rehop_controls"] = first["rehop"]["controls"]
    compact["total_cohorts"] = finish["rehop"]["cohort_total"]
    assert finish["rehop"]["skipped"] == first["rehop"]["cohorts"]
    assert first["rehop"]["cohorts"] + finish["rehop"]["cohorts"] == compact["total_cohorts"]
    return compact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pin", action="store_true")
    parser.add_argument("--finish", action="store_true")
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    if args.report:
        print(json.dumps(report(), indent=2))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    stock, old = authenticate()
    rows, phases, receipt, native = collect(stock)
    proof = dict(control=old, native=native,
                 late_roots=[dict(tape=name, **summarize(f, rows[name][f])) for (f, _), name in phases.items()])
    if phases:
        first = carry.load(OUT / "initial.json") if args.finish else None
        if first:
            assert first["native"] == json.loads(json.dumps(native))
            assert first["rehop"]["incomplete"] == {"launch": 7598, "stage": "descent", "reason": "movement limit"}
        finished = {(row["launch"], row["hold"], row["gate"]) for row in first["rehop"]["comparisons"]} if first else None
        proof["rehop"] = rehop(phases, finished)
        if args.pin:
            proof["pinned"] = pin(rows, phases, receipt)
    print(json.dumps(proof, indent=2))


if __name__ == "__main__":
    main()
