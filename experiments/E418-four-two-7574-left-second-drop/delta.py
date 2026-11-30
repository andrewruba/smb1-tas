#!/usr/bin/env python3
"""Compare new stock roof relands into the four frame-7574 jump cells."""

from collections import defaultdict
import importlib.util
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E418"
E415 = ROOT / "experiments/E415-four-two-earliest-left-second-drop"
spec = importlib.util.spec_from_file_location("checked_second_drop", E415 / "second_drop.py")
checked = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checked)
first, prior, jump = checked.first, checked.prior, checked.jump
floor, stairs = checked.floor, checked.stairs
START, LAND, SECOND = 7546, 7573, 7574
LAUNCHES = range(START + 1, 7554)
CELLS = {29: (7628, 0), 30: (7629, 316), 31: (7629, 316), 32: (7630, 1030)}
checked.SECOND, checked.CELLS = SECOND, CELLS


def controls():
    root, phases, receipt = first.roots_and_controls()
    movie = E415 / "candidates/early-left-a4-relay.fm2"
    pinned = ROOT / "local/experiments/E415/fceux-hop-001"
    rows, sha = stairs.pinned(pinned, movie, START, 7574)
    old = floor.load(E415 / "evidence.json")["observation"]
    assert (sha, floor.digest(movie)) == (old["trace_sha256"], old["movie_sha256"])
    floor.compare_control(rows)
    measured = stairs.pose(rows[7572])
    assert (measured.x / 16, measured.y, measured.fraction) == (822.0625, 32, 112)
    assert measured.motion == (40, 244, 40, 2, 1, True, 0)
    receipt["E415"] = dict(movie_sha256=old["movie_sha256"], trace_sha256=sha,
                           reland=7572, x=measured.x / 16, motion=measured.motion, fraction=measured.fraction)
    return root, phases, receipt


def required(cells, relaxed_moves):
    budget = prior.Budget(8_000_000 - relaxed_moves, 150_000, 120)
    budget.stage = "direct_backward"
    ground_parents = prior.predecessors(jump.envelope.ground_choices)
    air_parents = prior.predecessors(jump.sky_options)
    by_age = defaultdict(dict)
    launch = {}
    for (age, _), (_, _, _, targets) in cells.items():
        current = {}
        for x, raw in targets:
            prior.new_minima(current, {raw: x})
        for left in range(age, 0, -1):
            prior.new_minima(by_age[left], current)
            current = prior.inverse_minima(current, air_parents, budget)
        prior.new_minima(launch, {raw: x for raw, x in current.items() if 25 <= abs(raw) <= 40})
    return prior.earlier_minima({LAND: launch}, ground_parents, budget), by_age, budget.receipt()


def first_hops(root, phases, needed, cells, budget):
    holds = defaultdict(list)
    for held in range(1, 33):
        age, arc = jump.arc(jump.CLASSES[0], held)
        if START + age <= LAND:
            assert held < age and 32 <= arc[age - 1][0] <= 36
            holds[age].append(held)
    earliest = START + min(holds)
    latest_downward = max(SECOND + age - 1 for age, _ in cells)
    east_if_missed = prior.WEST - 1 + jump.CAP * (latest_downward - earliest)
    assert east_if_missed < jump.EDGE
    assert root.x + jump.CAP * (LAND - START) < jump.EDGE

    ground = {(root.motion[0], force, *root.motion[2:]): root.x for force in sorted(phases)}
    maxima = defaultdict(dict)
    launches = []
    for launch in LAUNCHES:
        ages = {age for age in holds if launch + age - 1 <= LAND}
        assert ages
        lanes = {age: needed[launch + age - 1] for age in range(1, max(ages) + 1)}
        at = prior.bounded_gate_maxima(ground, ages, 25, 40, budget, lanes)
        for age, arrivals in at.items():
            output = maxima[launch + age - 1]
            for motion, x in arrivals.items():
                if x >= prior.WEST:
                    output[motion] = max(output.get(motion, 0), x)
        launches.append(dict(launch=launch, holds=sorted(h for age in ages for h in holds[age]),
                             reland_dates=sorted(launch + age - 1 for age in ages)))
        ground = prior.before_first(root, launch, ground, budget, 0, needed)

    reference = (40, 188, 40, 2, 1, True, 0)
    assert maxima[LAND][reference] == round(824.5625 * 16)
    baseline = {f: {} for f in range(earliest, LAND + 1)}
    joined = prior.bounded_add_relands(maxima, baseline, needed, budget)
    return joined[LAND], dict(launches=launches, reland_maxima={f: len(rows) for f, rows in sorted(maxima.items())},
                             first_updates=budget.advances, second_starts=len(joined[LAND]),
                             west_miss_maximum_at_last_gate=east_if_missed / 16,
                             projected_A5=dict(frame=LAND, x=maxima[LAND][reference] / 16, motion=reference))


def compare():
    root, phases, pins = controls()
    stock, tiles, cells, prior_controls = checked.checked_cohorts()
    needed, flight, backward = required(cells, prior_controls["relaxed"]["advances"])
    ages = {age for age, _ in cells}
    old_work = prior.Budget(18_000_000, 150_000, 120)
    old, failed_old = {}, None
    try:
        old_ground = prior.prelock.exact_ground(stock, START, LAND, old_work)
        old = jump.exact_gate_maxima(old_ground[LAND], ages, 25, 40, old_work)
    except prior.prelock.direct.LimitReached as error:
        failed_old = dict(stage=old_work.stage, cause=str(error))

    new_work = prior.Budget(16_000_000, 150_000, 120)
    report, partial, rows = None, None, []
    try:
        starting, report = first_hops(root, phases, needed, cells, new_work)
        new = prior.bounded_gate_maxima(starting, ages, 25, 40, new_work, flight)
        for (age, signature), (hold, gravity, vertical, targets) in sorted(cells.items(), key=lambda row: row[1][0]):
            gate = SECOND + age - 1
            # Both maxima are filtered through this exact age, gate Y state,
            # dry gravity, fall signature and admitted raw/position pairs.
            known = jump.compare_gates(old[age], targets) if age in old else set()
            eligible_overlap = not failed_old and len(known) == CELLS[hold][1]
            reached = jump.compare_gates(new[age], targets)
            delta = reached - known if eligible_overlap else reached
            best = support = bypass = None
            if delta:
                best, support, bypass = jump.exact_drop(delta, gate, vertical, gravity, len(signature), tiles, new_work)
            if best and best[0] <= jump.MOUTH:
                print(f"Projected f7710 candidate for A{hold} on {gate}: {best}", file=sys.stderr, flush=True)
            rows.append(dict(hold=hold, gate=gate, gate_vertical=vertical, target_pairs=len(targets),
                             fall_signature=signature, reconstructed=len(known), used_prior_overlap=eligible_overlap,
                             reached=len(reached), old_overlap=len(reached) - len(delta), new=len(delta),
                             best=best, supports=support, bypasses=bypass))
    except prior.prelock.direct.LimitReached as error:
        partial = dict(stage=new_work.stage, cause=str(error))
    return dict(controls=pins, archived_controls=prior_controls, backwards=backward,
                reconstruction=old_work.receipt(), reconstruction_interruption=failed_old,
                first_hop=report, comparison=new_work.receipt(), interrupted=partial, cells=rows)


if __name__ == "__main__":
    result = compare()
    OUT.mkdir(parents=True, exist_ok=True)
    floor.report(OUT / "comparison.json", result)
    print(json.dumps(result, indent=2))
