#!/usr/bin/env python3
"""Verify the earliest A4 reland and compare three immediate running drops."""

import argparse
import importlib.util
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
OUT = ROOT / "local/experiments/E415"
E402 = EXPERIMENTS / "E402-four-two-left-facing-zero-roof"
E410 = EXPERIMENTS / "E410-four-two-early-left-hop-envelope"
SOURCE = E402 / "candidates/left-facing-zero-roof.fm2"
FIRST, LAND, SECOND, LAST = 7546, 7572, 7573, 7574
CELLS = {30: (7628, 0), 31: (7628, 0), 32: (7629, 316)}

spec = importlib.util.spec_from_file_location("short_second_origin", E410 / "left_hops.py")
first = importlib.util.module_from_spec(spec)
spec.loader.exec_module(first)
prior, left, jump = first.prior_hops, first.start_model, first.jump
stairs, floor, archive = left.stairs, left.floor, left.archive
stairs.OUT = floor.OUT = OUT


def observe():
    root, phases, controls = first.roots_and_controls()
    assert root.motion == (40, 164, 40, 2, 1, True, 0) and len(phases) == 64
    archive_rows, archive_hash = stairs.pinned(ROOT / "local/experiments/E402/fceux-left-b-001", SOURCE, 7534, FIRST)
    assert archive_hash == controls["E402"]["trace_sha256"]
    assert stairs.pose(archive_rows[FIRST]) == root
    age, vertical = jump.arc(jump.CLASSES[0], 4)
    assert (age, vertical[age - 1][0], vertical[age - 1][3]) == (26, 34, 112)
    assert all(stairs.wall.solid(x, 64) for x in range(768, 833, 16))

    pads = {f: 193 if f <= 7550 or f == SECOND else 65 for f in range(FIRST + 1, LAST)}
    pads[LAST] = 194
    trial = stairs.edited_trial("a4-then-air-brake", pads, stairs.movie_pads(SOURCE))
    native = stairs.run_native("hop", SOURCE, FIRST, LAST, [trial], 10_000)[trial["id"]]
    assert native[FIRST] == archive_rows[FIRST]
    floor.compare_control(native)
    movie = floor.movie_for("hop", trial["id"])
    pinned, sha = floor.pin(movie, "fceux-hop-001", FIRST, LAST)
    assert pinned == native and all(pinned[f][0x6FC] == raw for f, raw in pads.items())
    measured = {f: stairs.pose(row) for f, row in pinned.items()}
    land, brake = measured[LAND], measured[LAST]
    eligible = (next(f for f in range(FIRST + 1, LAST + 1) if measured[f].state == 0) == LAND
                and (land.x / 16, land.y, land.state, land.fraction) == (822.0625, 32, 0, 112)
                and land.motion == (40, 244, 40, 2, 1, True, 0)
                and (brake.x / 16, brake.motion[:5], brake.state) == (826.9375, (38, 244, 38, 2, 1), 1))
    result = dict(controls=controls, movie=str(movie.relative_to(ROOT)), movie_sha256=floor.digest(movie), trace_sha256=sha,
                  matched_samples=len(pinned), native_counters=floor.load(OUT / "hop-001/run.json")["counters"],
                  eligible=eligible, poses={f: floor.describe(f, pinned[f]) for f in (FIRST, 7550, LAND, SECOND, LAST)})
    floor.report(OUT / "observation.json", result)
    return result, archive_rows, measured, pads


def preparations(source, measured, pads):
    original, original_pads, _, _, _ = left.phase.pinned_arrival()
    paths, control = left.preparations(original, original_pads, source)
    receipt = floor.load(E402 / "evidence.json")
    assert control == receipt["preparation"] and json.loads(json.dumps(paths)) == receipt["paths"]
    seeds, phases = {}, {}
    work = control["updates"]
    root = measured[FIRST]
    for force, _ in paths.items():
        p = root._replace(motion=(root.motion[0], force, *root.motion[2:]))
        for f in range(FIRST + 1, LAND + 1):
            p = stairs.wall.step(p, pads[f])
            actual = measured[f]
            assert p == actual._replace(motion=(actual.motion[0], p.motion[1], *actual.motion[2:])), (f, force)
            work += 1
        landed = p.motion[1]
        assert landed == (force + 80) % 256
        seeds[p.motion] = p.x
        phases[landed] = force
    assert len(seeds) == 64 and work <= 20_000
    return seeds, dict(total_updates=work, source_updates=control["updates"], phases=phases,
                       source_paths_sha256=floor.digest(E402 / "evidence.json"))


def checked_cohorts():
    e356 = EXPERIMENTS / "E356-four-two-prelock-jump-composition"
    e374 = EXPERIMENTS / "E374-four-two-earlier-first-hop-relands"
    e356_receipt = floor.load(e356 / "evidence.json")
    archive_direct = ROOT / "local/experiments/E356/direct.json"
    archive_remaining = ROOT / "local/experiments/E374/remaining.json"
    assert floor.digest(archive_direct) == e356_receipt["direct_sha256"]
    assert floor.digest(archive_remaining) == floor.load(e374 / "remaining-evidence.json")["screen_sha256"]
    old_direct = {row["hold"]: (row["gate"], row["exact_gates"]) for row in floor.load(archive_direct)["E310"]["exact"]["reports"]
                  if row["launch"] == SECOND}
    old_double = {row["hold"]: row["admitted"] for row in floor.load(archive_remaining)["second"]["reports"]
                  if row["launch"] == SECOND}
    assert old_direct == CELLS and old_double == {h: 0 for h in CELLS}

    prelock = prior.prelock
    _, tiles, controls = prelock.controls()
    original, stock = prelock.earlier_control()
    groups, relaxed = prelock.relaxed(original, FIRST, (SECOND,), tiles)
    assert not relaxed["interrupted"] and relaxed["advances"] <= 8_000_000
    (launch, low, high), cells = next(iter(groups.items()))
    assert len(groups) == 1 and (launch, low, high) == (SECOND, 25, 40)
    assert {hold: launch + age - 1 for (age, _), (hold, _, _, _) in cells.items()} == {
        hold: date for hold, (date, _) in CELLS.items()}
    return original, tiles, cells, dict(prelock=controls, original=stock, relaxed=relaxed,
                                        old_exact_counts=old_direct, old_second_counts=old_double)


def compare():
    observation, source, measured, pads = observe()
    if not observation["eligible"]:
        return dict(observation=observation, comparison=None)
    seeds, prep = preparations(source, measured, pads)
    original, tiles, cells, previous = checked_cohorts()
    ages = {age for age, _ in cells}
    old_work = prior.Budget(18_000_000, 150_000, 120)
    old, interrupted_old = {}, None
    try:
        ground = prior.prelock.exact_ground(original, FIRST, LAND, old_work)
        old = jump.exact_gate_maxima(ground[LAND], ages, 25, 40, old_work)
    except prior.prelock.direct.LimitReached as error:
        interrupted_old = dict(stage=old_work.stage, cause=str(error))
    new_work = prior.Budget(15_000_000, 150_000, 120)
    rows, interrupted_new = [], None
    try:
        arrivals = jump.exact_gate_maxima(seeds, ages, 25, 40, new_work)
        for (age, signature), (hold, gravity, vertical, targets) in sorted(cells.items(), key=lambda row: row[1][0]):
            gate = SECOND + age - 1
            known = jump.compare_gates(old[age], targets) if age in old else set()
            subtracted = not interrupted_old and len(known) == CELLS[hold][1]
            reached = jump.compare_gates(arrivals[age], targets)
            novel = reached - known if subtracted else reached
            lead = supports = bypasses = None
            if novel:
                lead, supports, bypasses = jump.exact_drop(novel, gate, vertical, gravity, len(signature), tiles, new_work)
            entry = dict(hold=hold, gate=gate, relaxation=len(targets), reconstructed=len(known),
                         used_prior_overlap=subtracted, reached=len(reached), old_overlap=len(reached) - len(novel),
                         new=len(novel), best=lead, supports=supports, bypasses=bypasses)
            if lead and lead[0] <= jump.MOUTH:
                print(f"Projected World 8 release for A{hold} on {gate}: {lead}", file=sys.stderr, flush=True)
            rows.append(entry)
    except prior.prelock.direct.LimitReached as error:
        interrupted_new = dict(stage=new_work.stage, cause=str(error))
    result = dict(observation=observation, preparation=prep, archived_controls=previous,
                  reconstruction=old_work.receipt(), reconstruction_interruption=interrupted_old,
                  comparison=new_work.receipt(), interrupted=interrupted_new, cells=rows)
    floor.report(OUT / "comparison.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("observe", "compare"))
    args = parser.parse_args()
    result = observe()[0] if args.stage == "observe" else compare()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
