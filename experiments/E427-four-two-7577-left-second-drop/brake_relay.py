#!/usr/bin/env python3
"""Pin one grounded brake and compare four later stock roof-drop holds."""

import argparse
import importlib.util
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
LOCAL = HERE.parents[1] / "local/experiments"
OUT = LOCAL / "E427"
PARENT = EXPERIMENTS / "E425-four-two-7576-left-second-drop"
SOURCE = PARENT / "candidates/left-a6.fm2"
FIRST, LAND, SECOND = 7546, 7576, 7577
EXPECTED = (38, 172, 38, 2, 1, True, 0)
CELLS = {29: (7631, 1658, 0), 30: (7632, 2266, 32),
         31: (7632, 2266, 32), 32: (7633, 2494, 24)}

spec = importlib.util.spec_from_file_location("a6_relay", PARENT / "a6_relay.py")
a6 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a6)
prior, jump, stairs, floor = a6.prior, a6.jump, a6.stairs, a6.floor
stairs.OUT = floor.OUT = OUT
a6.SOURCE, a6.LAND, a6.GATE = SOURCE, LAND, 7633
a6.earlier.LAND = LAND


def observe():
    archive = floor.load(PARENT / "evidence.json")["observation"]
    base, base_sha = stairs.pinned(LOCAL / "E425/fceux-hop-001", SOURCE, LAND - 1, LAND - 1)
    assert a6.floor.digest(SOURCE) == archive["movie_sha256"] and base_sha == archive["trace_sha256"]
    assert floor.describe(LAND - 1, base[LAND - 1]) == archive["poses"][str(LAND - 1)]
    terrain = stairs.setup_terrain()
    assert terrain == archive["controls"]["E402"]["terrain_sha256"]
    assert stairs.wall.solid(832, 64) and not stairs.wall.solid(832, 56)
    inputs = {LAND: 66}
    trial = stairs.edited_trial("left-ground-brake", inputs, stairs.movie_pads(SOURCE))
    native = stairs.run_native("brake", SOURCE, LAND - 1, LAND, [trial], 8_000)[trial["id"]]
    movie = floor.movie_for("brake", trial["id"])
    edited = a6.verify_edits(movie, inputs)
    pinned, trace_sha = floor.pin(movie, "fceux-brake-001", LAND - 1, LAND)
    assert edited == [LAND] and pinned[LAND][0x6FC] == inputs[LAND]
    assert pinned == native and pinned[LAND - 1] == base[LAND - 1]
    floor.compare_control(pinned)
    pose = stairs.pose(pinned[LAND])
    expected_contact = (831.9375, 32, 0, 216, 144, 0, 0)
    eligible = ((pose.x / 16, pose.y, pose.state, pose.fraction, pose.fall, pose.vy, pose.force) == expected_contact
                and pose.motion == EXPECTED and pinned[LAND][0x490] == 255 and not pinned[LAND][0x785])
    counters = floor.load(OUT / "brake-001/run.json")["counters"]
    result = dict(source_movie_sha256=archive["movie_sha256"], source_trace_sha256=base_sha,
                  terrain_sha256=terrain, movie_sha256=floor.digest(movie), trace_sha256=trace_sha,
                  matched_samples=len(pinned), changed_rows=edited, counters=counters, eligible=eligible,
                  poses={date: floor.describe(date, ram) for date, ram in pinned.items()})
    floor.report(OUT / "observation.json", result)
    return result, pose


def archived_cells():
    e356 = EXPERIMENTS / "E356-four-two-prelock-jump-composition"
    e374 = EXPERIMENTS / "E374-four-two-earlier-first-hop-relands"
    direct_path, reland_path = LOCAL / "E356/direct.json", LOCAL / "E374/remaining.json"
    direct_sha, reland_sha = floor.digest(direct_path), floor.digest(reland_path)
    assert direct_sha == floor.load(e356 / "evidence.json")["direct_sha256"]
    assert reland_sha == floor.load(e374 / "remaining-evidence.json")["screen_sha256"]
    direct = floor.load(direct_path)["E310"]["exact"]
    relands = floor.load(reland_path)["second"]
    assert direct["interrupted"] is None and relands["interrupted"] is None
    for hold, (gate, direct_count, added_count) in CELLS.items():
        for archive, label, count in ((direct, "exact_gates", direct_count), (relands, "admitted", added_count)):
            row, = [item for item in archive["reports"] if (item["launch"], item["hold"]) == (SECOND, hold)]
            assert (row["gate"], row[label]) == (gate, count)

    _, tiles, tools = prior.prelock.controls()
    stock, origin = prior.prelock.earlier_control()
    options, relaxed = prior.prelock.relaxed(stock, FIRST, (SECOND,), tiles)
    assert not relaxed["interrupted"] and relaxed["advances"] <= 8_000_000
    cells = {key: row for key, row in options[SECOND, 25, 40].items() if row[0] in CELLS}
    assert {hold: SECOND + age - 1 for (age, _), (hold, _, _, _) in cells.items()} == {
        hold: date for hold, (date, _, _) in CELLS.items()}
    needed, flight, backward = a6.earlier.required(cells, relaxed["advances"])
    return stock, tiles, cells, needed, flight, dict(direct_sha256=direct_sha, reland_sha256=reland_sha,
                                                   controls=tools, opening=origin, relaxed=relaxed, backward=backward)


def reconstruct(stock, cells, needed, flight, pose):
    budget = prior.Budget(24_000_000, 150_000, 120)
    ages = {age for age, _ in cells}
    old, additional, first, maximum, stopped = {}, {}, None, None, None
    try:
        ground = prior.prelock.exact_ground(stock, FIRST, LAND, budget)[LAND]
        old = prior.bounded_gate_maxima(ground, ages, 25, 40, budget, flight)
        relands, first = a6.earlier_relands(stock, needed, budget)
        maximum = max(ground.get(pose.motion, 0), relands.get(pose.motion, 0))
        additional = prior.bounded_gate_maxima(relands, ages, 25, 40, budget, flight)
    except prior.prelock.direct.LimitReached as error:
        stopped = dict(stage=budget.stage, reason=str(error))

    rows, union = {}, {}
    for key, (hold, _, _, targets) in cells.items():
        age, _ = key
        direct = jump.compare_gates(old[age], targets) if age in old else set()
        extra = jump.compare_gates(additional[age], targets) - direct if age in additional else set()
        _, direct_count, extra_count = CELLS[hold]
        direct_verified = age in old and len(direct) == direct_count
        extra_verified = direct_verified and age in additional and not stopped and len(extra) == extra_count
        union[key] = direct | extra if extra_verified else direct if direct_verified else set()
        rows[hold] = dict(direct=len(direct), added=len(extra), direct_verified=direct_verified,
                          added_verified=extra_verified)
    return union, dict(cells=rows, first_relands=first, interrupted=stopped,
                       older_max_x=maximum / 16 if maximum else None,
                       measured_x=pose.x / 16,
                       measured_root_outside_maximum=maximum < pose.x if maximum is not None else None,
                       **budget.receipt())


def compare():
    observation, pose = observe()
    if not observation["eligible"]:
        return dict(observation=observation, comparison=None)
    stock, tiles, cells, needed, flight, archived = archived_cells()
    old, reconstruction = reconstruct(stock, cells, needed, flight, pose)
    print(f"Reconstructed {len(old)} old drop cells, prior X maximum {reconstruction['older_max_x']}",
          file=sys.stderr, flush=True)
    ages = {age for age, _ in cells}
    work = prior.Budget(8_000_000, 150_000, 120)
    rows, stopped = [], None
    try:
        new = prior.bounded_gate_maxima({pose.motion: pose.x}, ages, 25, 40, work, flight)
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
                             gravity=gravity, gates=sorted(novel), best=best))
                print(f"Projected World 8 qualifier for A{hold}: {best}", file=sys.stderr, flush=True)
            rows.append(dict(hold=hold, gate=gate, vertical=vertical, fall_profile=signature,
                             necessary_pairs=len(targets), admitted=len(reached), archived_overlap=len(reached & old[key]),
                             unmatched=len(novel), best=best, supports=supports, bypasses=bypasses))
    except prior.prelock.direct.LimitReached as error:
        stopped = dict(stage=work.stage, reason=str(error))
    return dict(observation=observation, archives=archived, reconstruction=reconstruction,
                launch=SECOND, comparison=rows, interrupted=stopped, new_movement=work.receipt())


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
