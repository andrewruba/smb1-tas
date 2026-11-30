#!/usr/bin/env python3
"""Test early short jumps at the stock NES 4-2 near pipe."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E510"
E130 = HERE.parent / "E130-four-two-shelf-descent"
E136 = HERE.parent / "E136-four-two-fast-pipe-crossing"
E500 = HERE.parent / "E500-four-two-before-second-strip-reset"
MOVIE = E130 / "candidates/fast-far-floor.fm2"
FIRST, NEAR, END, DEADLINE = 7038, 7081, 7110, 7160
CAP, PIXEL = 40, 16
HOLDS = (*range(1, 8), 9, 10, 12, 13, 15)
LATE = 7132

spec = spec_from_file_location("e510_composition", HERE.parent / "E503-four-two-faster-plant-free-composition/compose.py")
composition = module_from_spec(spec)
spec.loader.exec_module(composition)
source, carry = composition.source, composition.carry
sys.path.insert(0, str(HERE.parent / "E222-four-two-post-bridge-stop"))
import audit


def verified():
    source_hashes = {name: carry.digest(audit.GAME_DIR / name) for name in audit.GAME_SOURCE}
    assert source_hashes == audit.GAME_SOURCE
    films = (
        (MOVIE, "E130/fceux-fast-far-floor-001", "8c23971f57d6e03dba30d17df48478927963a3b8090bf3f12cd4bff99d7a6f01"),
        (E136 / "candidates/full-speed-crossing.fm2", "E136/fceux-fast-001", "ae899c4c411ed78b72e2e15289281b4ddfc104ccac67c1321d45d6d38766adec"),
        (E500 / "candidates/second-strip-gap123-source.fm2", "E500/fceux-wide-source", "5eb490d9acacabf928f8641b9e67852a688ae7f4f1d54aa8fcda05377edee9a3"),
        (E130 / "candidates/fast-pipe-run.fm2", "E130/fceux-fast-pipe-run-001", "6d96824a668407d9393666b76f4033f951864b872e4f599399d2c241acdcbed6"),
    )
    sampled = []
    for tape, folder, expected in films:
        rows, sha = carry.pin_samples(tape, OUT.parent / folder)
        assert sha == expected
        sampled.append(rows)
    start, fast, wide, interior = sampled
    assert start[FIRST] == fast[FIRST]
    assert (carry.x16(start[FIRST]), carry.camera(start[FIRST]), start[FIRST][0x57]) == (17649, 991, CAP)
    steps = Counter(carry.x16(fast[f])-carry.x16(fast[f-1]) for f in range(FIRST+1, 7122))
    assert steps == {CAP: 82, CAP-1: 1}
    assert carry.x16(fast[7121])-carry.x16(wide[7121]) == 586
    assert [audit.tile(start[FIRST], x, 160) for x in (1136, 1152, 1168, 1184)] == [0, 0x12, 0x13, 0]
    points = [[carry.pose(f, rows[f]) for f in dates] for rows, dates in zip(sampled, (
        (FIRST, 7044), (7069, 7081, 7110, 7121), (7052, 7081, 7110, 7121), (7062, 7089, 7110),
    ))]
    return start, fast, wide, interior, dict(source_hashes=source_hashes, e136_x16_steps=dict(sorted(steps.items())), pins=[dict(folder=folder, trace_sha256=sha,
                              movie_sha256=carry.digest(tape), points=p) for (tape, folder, sha), p in zip(films, points)])


def native(name, end, plans, control, budget):
    job = carry.job_for(MOVIE, FIRST, end, plans.items(), ((FIRST, end),))
    assert job["limits"]["max_emulated_frames"] <= budget
    rows, receipt = carry.batch(name, MOVIE, job, True)
    restored = rows.pop("baseline")
    assert all(restored[f] == control[f] for f in range(FIRST, max(control)+1))
    return rows, receipt


def first_set():
    tests = {}
    for f, length, left in product(range(7039, 7048), HOLDS, (False, True)):
        if f == FIRST+1 and left:
            continue
        before = [(f-1, f-1, carry.BRAKE)] if left else []
        name = f"near-{f}-a{length}-{int(left)}"
        tests[name] = carry.route(FIRST, NEAR, [(f, length)], before)
    assert len(tests) == 204
    return tests


def gap(ram):
    return carry.x16(ram)//PIXEL-carry.camera(ram)


def pose(item):
    if item is None:
        return None
    name, f, ram = item
    return carry.pose(f, ram) | {"trial": name}


def first_contacts(data, receipts, wide):
    stops, interior, shallow, wide_leads = {}, {}, {}, []
    for name, rows in data.items():
        for f, ram in rows.items():
            x = carry.x16(ram)
            if not carry.live(ram) or not 1134*PIXEL <= x <= 1192*PIXEL:
                continue
            if ram[0x57] == 0 and ram[0x785] == 16:
                stops.setdefault(name, (name, f, ram))
            if ram[0x1D] == 0 and not ram[0x6FC] & 128:
                if ram[0xCE] == 128:
                    shallow.setdefault(name, (name, f, ram))
                if ram[0xCE] == 144:
                    interior.setdefault(name, (name, f, ram))
            if f in wide and gap(ram) > 112 and x > carry.x16(wide[f]):
                wide_leads.append((name, f, ram))
    def take(records, key, number):
        distinct = {}
        for n, f, ram in sorted(records, key=key):
            distinct.setdefault((f, carry.x16(ram), ram[0xCE], ram[0x57], ram[0x490]), (n, f, ram))
        return list(distinct.values())[:number]

    stop_roots = take(stops.values(), lambda r: (r[1], -carry.x16(r[2]), r[0]), 3)
    support_roots = take(shallow.values(), lambda r: (r[1], -carry.x16(r[2]), r[0]), 2)
    support_roots += take(interior.values(), lambda r: (-carry.x16(r[2]), r[1], r[0]), 1)
    first_stop_dates = dict(sorted(Counter(f for _, f, _ in stops.values()).items()))
    lead = max(wide_leads, key=lambda r: (gap(r[2]), carry.x16(r[2])-carry.x16(wide[r[1]]), -r[1], r[0]), default=None)
    proof = {k: v for k, v in receipts.items() if k != "candidates"}
    return stop_roots, support_roots, dict(receipt=proof, initial_stops=len(stops), stop_dates=first_stop_dates,
                                          shallow_supports=len(shallow), interior_supports=len(interior),
                                          simultaneous_wide_lead=pose(lead), stops=[pose(r) for r in stop_roots],
                                          supports=[pose(r) for r in support_roots])


def continuations(initial, stops, supports):
    cases, checks = {}, {}
    for name, f, ram in stops:
        for (label, mask), n in product((("l", carry.BRAKE), ("lr", carry.BOTH), ("b", carry.NEUTRAL), ("r", carry.RIGHT)), range(1, 4)):
            trial = f"{name}-stop{f}-{label}{n}"
            cases[trial] = (*initial[name][:f-FIRST], *((mask,)*n), *((carry.RIGHT,)*(END-f-n)))
            checks[trial] = f, ram
    for name, f, ram in supports:
        for held in (6, 12, 18, 24):
            label = f"{name}-land{f}-jump-a{held}"
            a = min(END-f, held)
            cases[label] = (*initial[name][:f-FIRST], *(("R.....BA",)*a), *((carry.RIGHT,)*(END-f-a)))
            checks[label] = f, ram
    assert len(cases) <= 96
    return cases, checks


def end_score(data, receipt, wide, interior):
    good, caps, useful = [], [], []
    for label, rows in data.items():
        r = rows[END]
        if not carry.live(r) or r[0x750:0x752] != bytes((47, 0)):
            continue
        item = label, END, r
        good.append(item)
        if r[0x57] == CAP:
            caps.append(item)
            x = carry.x16(r)
            if (gap(r) > gap(interior[END]) and x > carry.x16(interior[END])) or (gap(r) > 112 and x > carry.x16(wide[END])):
                useful.append(item)
    best = max(good, key=lambda r: (carry.x16(r[2]), gap(r[2]), r[0]), default=None)
    widest = max(caps, key=lambda r: (gap(r[2]), carry.x16(r[2]), r[0]), default=None)
    proof = {k: v for k, v in receipt.items() if k != "candidates"}
    return useful, dict(receipt=proof, live=len(good), cap=len(caps), leads=len(useful), fastest=pose(best), widest_cap=pose(widest))


def pin(eligible, rows, receipt):
    if not eligible:
        return None
    name, scored, _ = max(eligible, key=lambda r: (gap(r[2]), carry.x16(r[2]), r[0]))
    f = max(rows[name])
    tape = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
    assert carry.digest(tape) == receipt["candidates"][tape.name]
    source.window.OUT, source.window.FIRST, source.window.LAST = OUT, FIRST, f
    pinned, sha = source.window.pin(tape, "short-near-pipe")
    assert pinned == rows[name]
    target = HERE / "candidates/short-near-pipe.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(tape, target)
    return dict(movie=target.relative_to(HERE).as_posix(), trace_sha256=sha, matched=len(pinned), trial=name,
                movie_sha256=carry.digest(target), points=[carry.pose(t, pinned[t])
                     for t in sorted({7053, 7062, 7069, NEAR, END, scored, f})])


def late_plans(initial, data):
    schedules, checked = {}, {}
    for trial, floor, held in product(("near-7039-a6-0", "near-7040-a6-1"), (7053, 7054), range(26, 41, 2)):
        prior = data[trial][floor]
        if not (carry.live(prior) and prior[0x1D] == 0 and prior[0xCE] == 128 and not prior[0x6FC] & 128):
            continue
        name = f"{trial}-floor{floor}-rip{held}"
        schedules[name] = (*initial[trial][:floor-FIRST], *(("R.....BA",)*held), *((carry.RIGHT,)*(LATE-floor-held)))
        checked[name] = floor, prior
    for hold, coast in product(range(17, 30, 2), (False, True)):
        name = f"side-a{hold}-coast{int(coast)}"
        schedule = list(carry.route(FIRST, LATE, [(7045, hold)], [(7044, 7044, carry.BRAKE)]))
        if coast:
            schedule[7054-FIRST-1] = "......BA"
        schedules[name] = tuple(schedule)
        checked[name] = 7053, data["near-7045-a15-1"][7053]
    assert len(schedules) <= 53
    return schedules, checked


def late_score(data, receipt, placements):
    crossings, kept, full, candidates, speeds, safe_mouth_pace = [], [], [], [], {}, []
    for name, rows in data.items():
        f, same = placements[name]
        assert rows[f] == same
        survived = None
        for f in range(7054, LATE+1):
            ram = rows[f]
            if not carry.live(ram):
                continue
            x = carry.x16(ram)
            if x >= 1171*16 and survived is None:
                survived = name, f, ram
                crossings.append(survived)
            if f == LATE and x >= 1171*16:
                kept.append((name, f, ram))
                if ram[0x57] == CAP:
                    full.append((name, f, ram))
                    if 132 <= gap(ram) and x+CAP*(DEADLINE-f) >= 1348*16:
                        safe_mouth_pace.append((name, f, ram))
            if f >= 7069 and x >= 1171*16 and gap(ram) > 112 and not ram[0x785]:
                candidates.append((name, f, ram))
        if name.startswith("side-"):
            speeds[name] = [[f, rows[f][0x57], rows[f][0x700], carry.x16(rows[f])] for f in range(7053, 7057)]
    earliest = min(crossings, key=lambda r: (r[1], -gap(r[2]), r[0]), default=None)
    widest = max(kept, key=lambda r: (gap(r[2]), carry.x16(r[2]), r[0]), default=None)
    full_best = max(full, key=lambda r: (gap(r[2]), carry.x16(r[2]), r[0]), default=None)
    report = {k: v for k, v in receipt.items() if k != "candidates"}
    return candidates, dict(receipt=report, crosses_near_plant=len(crossings), first_clearance=pose(earliest),
                            alive_beyond_plant_at_7132=len(kept), widest_survivor=pose(widest),
                            capped_survivors=len(full), widest_cap=pose(full_best),
                            ordinary_mouth_projection=len(safe_mouth_pace), side_cache=speeds)


def run():
    carry.OUT = OUT
    control, _, wide, interior, stamp = verified()
    initial = first_set()
    runs, proof = native("short", NEAR, initial, control, 16_000)
    stops, supports, opening = first_contacts(runs, proof, wide)
    choices, expected = continuations(initial, stops, supports)
    if not choices:
        return dict(control=stamp, first=opening, recovery=None, pinned=None)
    tested, receipt = native("recovery", END, choices, control, 14_000)
    for n, trace in tested.items():
        f, ram = expected[n]
        assert trace[f] == ram
    eligible, results = end_score(tested, receipt, wide, interior)
    follow, positions = late_plans(initial, runs)
    later, late_receipt = native("long-rehop", LATE, follow, control, 13_000)
    leads, follow_report = late_score(later, late_receipt, positions)
    pinned = pin(leads, later, late_receipt) if leads else pin(eligible, tested, receipt)
    return dict(control=stamp, first=opening, recovery=results, follow=follow_report, pinned=pinned)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
