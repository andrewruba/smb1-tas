#!/usr/bin/env python3
"""Verify seven stock A8 coasts and share three descent comparisons."""

import argparse
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E430"
CONTROL = EXPERIMENTS / "E429-four-two-7579-a31-roof-drop"
SOURCE = CONTROL / "candidates/left-a8-coast.fm2"
COASTS = {9: 156, 10: 212, 12: 68, 13: 124, 14: 180, 15: 236, 17: 92}
CELLS = {30: (7634, 2004, 20), 31: (7634, 2004, 20), 32: (7635, 1000, 4)}

spec = importlib.util.spec_from_file_location("a8_drop", CONTROL / "a8_drop.py")
a8 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a8)
relay, stairs, floor, jump = a8.relay, a8.stairs, a8.floor, a8.jump
prior = relay.prior
FIRST, LAND, SECOND = a8.FIRST, a8.LAND, a8.SECOND
stairs.OUT = floor.OUT = relay.OUT = OUT
relay.CELLS = CELLS
relay.a6.SOURCE, relay.a6.GATE = SOURCE, 7635


def baseline():
    observed = floor.load(CONTROL / "evidence.json")["observation"]
    assert observed["eligible"] and floor.digest(SOURCE) == observed["movie_sha256"]
    folder = next(path.parent for path in sorted((LOCAL / "E429").glob("fceux-hop-*/validation.json"))
                  if floor.load(path).get("trace_sha256") == observed["trace_sha256"])
    rows, trace_sha = stairs.pinned(folder, SOURCE, FIRST, LAND)
    assert trace_sha == observed["trace_sha256"]
    earlier = floor.load(a8.SOURCE.parents[1] / "evidence.json")["observation"]
    origin, sha = stairs.pinned(LOCAL / "E402/fceux-left-b-001", a8.SOURCE, FIRST, FIRST)
    assert earlier["changed_trace_sha256"] == sha and rows[FIRST] == origin[FIRST]
    assert floor.digest(a8.SOURCE) == earlier["changed_movie_sha256"]
    terrain = stairs.setup_terrain()
    assert earlier["terrain_sha256"] == observed["terrain_sha256"] == terrain
    assert stairs.pose(rows[FIRST]).motion == (40, 164, 40, 2, 1, True, 0)
    assert stairs.pose(rows[LAND]).motion == a8.EXPECTED
    floor.compare_control(rows)
    return rows, dict(movie_sha256=observed["movie_sha256"], trace_sha256=trace_sha,
                      E402_trace_sha256=sha, terrain_sha256=terrain, samples=len(rows))


def native_batch():
    base, proof = baseline()
    original = stairs.movie_pads(SOURCE)
    inputs = {coast: {date: 64 for date in range(LAND - coast + 1, LAND + 1)} for coast in COASTS}
    trials = [stairs.edited_trial(f"coast-{coast}", pads, original) for coast, pads in inputs.items()]
    native = stairs.run_native("coasts", SOURCE, FIRST, LAND, trials, 8_000)
    trace = OUT / "coasts-001/trace.csv"
    assert stairs.trace(trace, FIRST, LAND, "baseline") == base
    control = {date: stairs.pose(ram) for date, ram in base.items()}
    eligible, report = {}, {}
    for coast, force in COASTS.items():
        case = f"coast-{coast}"
        rows = native[case]
        movie = floor.movie_for("coasts", case)
        changed = relay.a6.verify_edits(movie, inputs[coast])
        assert changed == list(range(LAND - coast + 1, LAND - 7))
        assert all(rows[date][0x6FC] == inputs[coast].get(date, base[date][0x6FC]) for date in rows)
        assert rows[FIRST] == base[FIRST]
        floor.compare_control(rows)

        pose = stairs.pose(rows[LAND])
        matched = True
        for date, ram in rows.items():
            observed = stairs.pose(ram)
            expected = control[date]
            matched &= observed == expected._replace(motion=(40, observed.motion[1], *expected.motion[2:]))
            matched &= ram[0x490] == 255 and ram[0x785] == 0
        accepted = (matched and pose.motion == (40, force, 40, 2, 1, True, 0)
                    and (pose.x / 16, pose.y, pose.state, pose.fraction) == (837.0625, 32, 0, 48))
        assert force == (164 + (32 - coast) * 200) % 256
        if accepted:
            eligible[force] = pose
        report[force] = dict(case=case, coast=coast, movie_sha256=floor.digest(movie), changed_rows=changed,
                             eligible=accepted, matched_flight=matched, reland=floor.describe(LAND, rows[LAND]))

    receipt = floor.load(OUT / "coasts-001/run.json")
    result = dict(base=proof, counters=receipt["counters"], native_trace_sha256=floor.digest(trace), phases=report)
    floor.report(OUT / "observation.json", result)
    return result, eligible, native


def pin_representative():
    row = floor.load(OUT / "observation.json")["phases"]["236"]
    assert row["eligible"]
    movie = floor.movie_for("coasts", row["case"])
    assert floor.digest(movie) == row["movie_sha256"]
    native = stairs.trace(OUT / "coasts-001/trace.csv", FIRST, LAND, row["case"])
    label = "fceux-representative-001"
    folder = OUT / label
    if not folder.exists():
        subprocess.run([sys.executable, "-B", str(floor.VERIFY), "--movie", str(movie),
                        "--out", str(folder), "--start", str(FIRST), "--end", str(LAND)],
                       env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"),
                       cwd=ROOT, stdout=sys.stderr, check=False)
    pinned, trace_sha = floor.pin(movie, label, FIRST, LAND)
    assert pinned == native
    result = dict(force=236, case=row["case"], movie_sha256=row["movie_sha256"],
                  trace_sha256=trace_sha, matched_samples=len(pinned))
    floor.report(OUT / "representative.json", result)
    return result


def reconstruct(stock, cells, needed, flight, phases):
    budget = prior.Budget(24_000_000, 150_000, 120)
    ages = {age for age, _ in cells}
    old, extra, first, maxima, stopped = {}, {}, None, {}, None
    try:
        ground = prior.prelock.exact_ground(stock, FIRST, LAND, budget)[LAND]
        old = prior.bounded_gate_maxima(ground, ages, 25, 40, budget, flight)
        relands, first = relay.a6.earlier_relands(stock, needed, budget)
        for force, pose in phases.items():
            x = max(ground.get(pose.motion, 0), relands.get(pose.motion, 0))
            maxima[force] = dict(earlier_x=x / 16 if x else None, observed_x=pose.x / 16,
                                 outside_earlier_maximum=x < pose.x)
        extra = prior.bounded_gate_maxima(relands, ages, 25, 40, budget, flight)
    except prior.prelock.direct.LimitReached as error:
        stopped = dict(stage=budget.stage, reason=str(error))

    rows, union = {}, {}
    for key, (hold, _, _, targets) in cells.items():
        age, _ = key
        direct = jump.compare_gates(old[age], targets) if age in old else set()
        added = jump.compare_gates(extra[age], targets) - direct if age in extra else set()
        _, direct_count, added_count = CELLS[hold]
        direct_verified = age in old and len(direct) == direct_count
        added_verified = direct_verified and age in extra and not stopped and len(added) == added_count
        union[key] = direct | added if added_verified else direct if direct_verified else set()
        rows[hold] = dict(direct=len(direct), added=len(added), direct_verified=direct_verified,
                          added_verified=added_verified)
    return union, dict(cells=rows, first_relands=first, older_launch_maxima=maxima,
                       interrupted=stopped, **budget.receipt())


def compare():
    observation, phases, _ = native_batch()
    stock, tiles, cells, needed, flight, archives = relay.archived_cells()
    old, reconstruction = reconstruct(stock, cells, needed, flight, phases)
    ages = {age for age, _ in cells}
    work = prior.Budget(8_000_000, 150_000, 120)
    arrivals = {pose.motion: pose.x for pose in phases.values()}
    rows, stopped = [], None
    try:
        new = prior.bounded_gate_maxima(arrivals, ages, 25, 40, work, flight)
        for key, (hold, gravity, vertical, targets) in sorted(cells.items(), key=lambda item: item[1][0]):
            age, signature = key
            gate = SECOND + age - 1
            reached = jump.compare_gates(new[age], targets)
            novel = reached - old[key]
            print(f"A{hold} at {gate}: {len(reached):,} admitted, {len(novel):,} unmatched",
                  file=sys.stderr, flush=True)
            best = supports = bypasses = None
            if novel:
                best, supports, bypasses = jump.exact_drop(novel, gate, vertical, gravity, len(signature), tiles, work)
            if best and best[0] <= jump.MOUTH:
                floor.report(OUT / f"qualifier-a{hold}.json", dict(gate=gate, vertical=vertical,
                             gravity=gravity, starts=sorted(phases), gates=sorted(novel), best=best))
                print(f"Projected World 8 qualifier for A{hold}: {best}", file=sys.stderr, flush=True)
            rows.append(dict(hold=hold, gate=gate, vertical=vertical, fall_profile=signature,
                             necessary_pairs=len(targets), admitted=len(reached), archived_overlap=len(reached & old[key]),
                             unmatched=len(novel), best=best, supports=supports, bypasses=bypasses))
    except prior.prelock.direct.LimitReached as error:
        stopped = dict(stage=work.stage, reason=str(error))
    pin_path = OUT / "representative.json"
    representative = floor.load(pin_path) if pin_path.is_file() else None
    return dict(observation=observation, phases=sorted(phases), archives=archives, reconstruction=reconstruction,
                launch=SECOND, comparison=rows, interrupted=stopped, new_movement=work.receipt(),
                representative=representative)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("observe", "pin", "compare"))
    stage = parser.parse_args().stage
    if stage == "observe":
        result = native_batch()[0]
    elif stage == "pin":
        result = pin_representative()
    else:
        result = compare()
        floor.report(OUT / "comparison.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
