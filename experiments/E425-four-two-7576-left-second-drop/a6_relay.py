#!/usr/bin/env python3
"""Replay the stock A6 reland and check one later direct roof drop."""

import argparse
from collections import defaultdict
import importlib.util
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E425"
FIRST, LAND, SECOND, GATE = 7546, 7575, 7576, 7632
CAP, AGE = 40, GATE - SECOND + 1
EXPECTED = (40, 76, 40, 2, 1, True, 0)
SOURCE = EXPERIMENTS / "E402-four-two-left-facing-zero-roof/candidates/left-facing-zero-roof.fm2"

spec = importlib.util.spec_from_file_location(
    "earlier_left_relay", EXPERIMENTS / "E418-four-two-7574-left-second-drop/delta.py")
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
prior, jump, stairs, floor = earlier.prior, earlier.jump, earlier.stairs, earlier.floor
stairs.OUT = floor.OUT = OUT
earlier.LAND = LAND


def verify_edits(movie, inputs):
    inherited, changed = SOURCE.read_bytes().splitlines(), movie.read_bytes().splitlines()
    assert len(inherited) == len(changed)
    date = 0
    edited = []
    for old, new in zip(inherited, changed):
        if not old.startswith(b"|"):
            assert old == new
            continue
        date += 1
        if old != new:
            orig, after = old.split(b"|"), new.split(b"|")
            assert orig[:2] == after[:2] and orig[3:] == after[3:]
            assert date in inputs and after[2].decode() == stairs.roof.mask(inputs[date])
            edited.append(date)
    assert date > LAND
    return edited


def observe():
    root, forces, checked = earlier.first.roots_and_controls()
    assert len(forces) == 64 and not root.previous_a
    base, base_sha = stairs.pinned(LOCAL / "E402/fceux-left-b-001", SOURCE, FIRST, FIRST)
    assert checked["E402"]["trace_sha256"] == base_sha and root == stairs.pose(base[FIRST])
    age, arc = jump.arc(jump.CLASSES[0], 6)
    assert age == LAND - FIRST and (arc[age - 1][0], arc[age - 1][3]) == (34, 216)
    assert all(stairs.wall.solid(x, 64) for x in range(768, 833, 16))
    inputs = {date: 193 if date <= FIRST + 6 else 65 for date in range(FIRST + 1, LAND + 1)}
    trial = stairs.edited_trial("left-a6", inputs, stairs.movie_pads(SOURCE))
    movie = OUT / "hop-001/candidates/left-a6.fm2"
    native = stairs.run_native("hop", SOURCE, FIRST, LAND, [trial], 8_000)[trial["id"]]
    assert movie == floor.movie_for("hop", trial["id"])
    edited = verify_edits(movie, inputs)
    pinned, trace_sha = floor.pin(movie, "fceux-hop-001", FIRST, LAND)
    measured = {date: stairs.pose(ram) for date, ram in pinned.items()}
    support = measured[LAND]
    assert pinned == native and pinned[FIRST] == base[FIRST]
    assert all(pinned[date][0x6FC] == pad for date, pad in inputs.items())
    floor.compare_control(pinned)
    eligible = ((support.x / 16, support.y, support.state, support.fraction) == (829.5625, 32, 0, 216)
                and support.motion == EXPECTED and all(measured[date].state for date in range(FIRST + 1, LAND)))
    counters = floor.load(OUT / "hop-001/run.json")["counters"]
    result = dict(controls=checked, trace_sha256=trace_sha, movie_sha256=floor.digest(movie),
                  matched_samples=len(pinned), changed_rows=edited, counters=counters,
                  eligible=eligible, poses={date: floor.describe(date, pinned[date])
                                            for date in (FIRST, FIRST + 6, LAND)})
    floor.report(OUT / "observation.json", result)
    return result, inputs, measured, forces


def seeds(inputs, measured, forces):
    phase_support = {}
    start = measured[FIRST]
    for q in sorted(forces):
        pose = start._replace(motion=(start.motion[0], q, *start.motion[2:]))
        for date, pad in inputs.items():
            pose = stairs.wall.step(pose, pad)
            observed = measured[date]
            assert pose == observed._replace(motion=(observed.motion[0], pose.motion[1], *observed.motion[2:]))
        phase_support[pose.motion] = pose.x
    assert len(phase_support) == 64
    phases = sorted(motion[1] for motion in phase_support if motion[1] % 8 == 4 and motion[1] > 44)
    assert len(phases) == 26
    return phase_support, dict(preparations=64, reland_updates=len(forces) * len(inputs),
                               predicted_new_left_phases=phases)


def archived_cell():
    e356 = EXPERIMENTS / "E356-four-two-prelock-jump-composition"
    e374 = EXPERIMENTS / "E374-four-two-earlier-first-hop-relands"
    old_direct = LOCAL / "E356/direct.json"
    old_relands = LOCAL / "E374/remaining.json"
    direct_sha = floor.digest(old_direct)
    reland_sha = floor.digest(old_relands)
    assert direct_sha == floor.load(e356 / "evidence.json")["direct_sha256"]
    assert reland_sha == floor.load(e374 / "remaining-evidence.json")["screen_sha256"]
    direct_receipt = floor.load(old_direct)["E310"]["exact"]
    reland_receipt = floor.load(old_relands)["second"]
    assert direct_receipt["interrupted"] is None and reland_receipt["interrupted"] is None
    direct, = [row for row in direct_receipt["reports"]
               if (row["launch"], row["hold"], row["gate"]) == (SECOND, 32, GATE)]
    extra, = [row for row in reland_receipt["reports"]
              if (row["launch"], row["hold"], row["gate"]) == (SECOND, 32, GATE)]
    assert (direct["exact_gates"], extra["admitted"]) == (2_242, 26)

    prelock = prior.prelock
    _, tiles, checked = prelock.controls()
    original, earlier_starts = prelock.earlier_control()
    cohorts, relaxed = prelock.relaxed(original, FIRST, (SECOND,), tiles)
    assert not relaxed["interrupted"] and relaxed["advances"] <= 8_000_000
    cells = {key: row for key, row in cohorts[SECOND, 25, 40].items() if row[0] == 32}
    (age, signature), (_, gravity, vertical, targets) = next(iter(cells.items()))
    assert len(cells) == 1 and (age, gravity) == (AGE, 144)
    needed, flight, backward = earlier.required(cells, relaxed["advances"])
    expected = dict(direct=direct["exact_gates"], relanded=extra["admitted"])
    archives = dict(direct_sha256=direct_sha, reland_sha256=reland_sha, controls=checked,
                    earlier_root=earlier_starts, relaxed=relaxed, backward=backward, expected=expected)
    return original, tiles, (signature, gravity, vertical, targets), needed, flight, archives


def earlier_relands(root, needed, budget):
    ground = {root.motion: root.x}
    maxima = defaultdict(dict)
    holds = prior.reland.landing_holds()
    earliest = FIRST + min(holds)
    assert earliest == 7567
    assert prior.WEST - 1 + CAP * (GATE - earliest) < jump.EDGE
    assert root.x + CAP * (LAND - FIRST) < jump.EDGE
    launch_rows = []
    for launch in range(FIRST + 1, LAND - min(holds) + 2):
        ages = {age for age in holds if launch + age - 1 <= LAND}
        lanes = {age: needed[launch + age - 1] for age in range(1, max(ages) + 1)}
        arrivals = prior.bounded_gate_maxima(ground, ages, 25, CAP, budget, lanes)
        for age, rows in arrivals.items():
            at = maxima[launch + age - 1]
            for motion, x in rows.items():
                if x >= prior.WEST:
                    at[motion] = max(at.get(motion, 0), x)
        launch_rows.append(dict(launch=launch, landing_ages=sorted(ages)))
        ground = prior.before_first(root, launch, ground, budget, 0, needed)
    blank = {date: {} for date in range(earliest, LAND + 1)}
    joined = prior.bounded_add_relands(maxima, blank, needed, budget)[LAND]
    return joined, dict(launches=launch_rows, relands={date: len(layer) for date, layer in sorted(maxima.items())},
                        reland_continuation_count=len(joined))


def old_gates(stock, targets, needed, flight, expected):
    budget = prior.Budget(24_000_000, 150_000, 120)
    direct, added, first, missing, stopped = set(), set(), None, None, None
    try:
        direct_ground = prior.prelock.exact_ground(stock, FIRST, LAND, budget)[LAND]
        old = prior.bounded_gate_maxima(direct_ground, (AGE,), 25, CAP, budget, flight)[AGE]
        direct = jump.compare_gates(old, targets)
        relanded, first = earlier_relands(stock, needed, budget)
        cap_x = stock.x + (LAND - FIRST) * CAP
        missing = [q for q in range(52, 256, 8)
                   if max(direct_ground.get((CAP, q, *EXPECTED[2:]), 0),
                          relanded.get((CAP, q, *EXPECTED[2:]), 0)) < cap_x]
        old_relands = prior.bounded_gate_maxima(relanded, (AGE,), 25, CAP, budget, flight)[AGE]
        added = jump.compare_gates(old_relands, targets) - direct
    except prior.prelock.direct.LimitReached as error:
        stopped = dict(stage=budget.stage, reason=str(error))

    direct_verified = len(direct) == expected["direct"]
    added_verified = direct_verified and len(added) == expected["relanded"] and not stopped
    covered = direct if direct_verified else set()
    return covered | added if added_verified else covered, dict(
        direct_states=len(direct), added_states=len(added), direct_verified=direct_verified,
        added_verified=added_verified, cap_left_phases_missing=missing,
        first_relands=first, interrupted=stopped, **budget.receipt())


def compare():
    observed, inputs, measured, phases = observe()
    if not observed["eligible"]:
        return dict(observation=observed, comparison=None)
    starts, preparation = seeds(inputs, measured, phases)
    stock, tiles, cell, needed, flight, archives = archived_cell()
    signature, gravity, vertical, targets = cell
    old, reconstructed = old_gates(stock, targets, needed, flight, archives["expected"])
    print(f"Reconstructed {reconstructed['direct_states']:,} E356 and "
          f"{reconstructed['added_states']:,} additional E374 states", file=sys.stderr, flush=True)

    work = prior.Budget(6_000_000, 150_000, 120)
    comparison, stopped = None, None
    try:
        arriving = prior.bounded_gate_maxima(starts, (AGE,), 25, CAP, work, flight)[AGE]
        new = jump.compare_gates(arriving, targets)
        novel = new - old
        print(f"Frame {GATE}: {len(new):,} admitted, {len(novel):,} unmatched", file=sys.stderr, flush=True)
        best = supports = bypasses = None
        if novel:
            best, supports, bypasses = jump.exact_drop(novel, GATE, vertical, gravity, len(signature), tiles, work)
            if best and best[0] <= jump.MOUTH:
                floor.report(OUT / "qualifier.json", dict(gate=GATE, vertical=vertical,
                             gravity=gravity, gates=sorted(novel), best=best))
                print(f"Projected World 8 qualifier on {GATE}: {best}", file=sys.stderr, flush=True)
        comparison = dict(launch=SECOND, hold=32, gate=GATE, vertical=vertical, fall_profile=signature,
                          targets=len(targets), admitted=len(new), archived_overlap=len(new & old),
                          unmatched=len(novel), best=best, supports=supports, bypasses=bypasses)
    except prior.prelock.direct.LimitReached as error:
        stopped = dict(stage=work.stage, reason=str(error))
    return dict(observation=observed, preparation=preparation, archives=archives,
                reconstruction=reconstructed, comparison=comparison,
                interrupted=stopped, new_movement=work.receipt())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("observe", "compare"))
    stage = parser.parse_args().stage
    result = observe()[0] if stage == "observe" else compare()
    if stage == "compare":
        floor.report(OUT / "comparison.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
