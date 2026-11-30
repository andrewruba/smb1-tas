#!/usr/bin/env python3
"""Replay the NES 4-2 vine and pipe moves from the earlier wide lift."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E540"
E536 = HERE.parent / "E536-four-two-earlier-wide-release"
E446 = HERE.parent / "E446-four-two-fast-shore-vine"
MOVIE = E536 / "candidates/earlier-wide-lift.fm2"
FIRST, SHORE, VINE_END, NEAR_END, END = 7002, 7044, 7080, 7106, 7160
RB, A = 65, 128

sys.path.insert(0, str(HERE.parent / "E532-four-two-capped-direct-return"))
from pace import carry, window

spec = spec_from_file_location("e446_vine", E446 / "vine.py")
vine = module_from_spec(spec)
spec.loader.exec_module(vine)


def pin(movie, name, end):
    window.OUT, window.FIRST, window.LAST = OUT, FIRST, end
    return window.pin(movie, name)


def controls():
    old = OUT.parent / "E536/fceux-earlier-wide-lift-6971-a5"
    known, known_sha = carry.pin_samples(MOVIE, old)
    previous = carry.load(E536 / "evidence.json")["pinned"]
    assert (carry.digest(MOVIE), known_sha) == (previous["movie_sha256"], previous["trace_sha256"])
    original, sha = pin(MOVIE, "lift-control", END)
    assert all(rows == known[f] for f, rows in original.items() if f in known)
    assert (carry.x16(original[SHORE]), carry.camera(original[SHORE])) == (17113, 938)
    assert lift_foot(original[FIRST]) and cap(original[FIRST], FIRST)

    control = E446 / "candidates/fast-shore-vine.fm2"
    folder = OUT.parent / "E446/early/fceux-a24-on-7005-retry"
    other, other_sha = carry.pin_samples(control, folder)
    witness = carry.load(E446 / "evidence-early.json")["witness"]["pin"]
    assert (carry.digest(control), other_sha) == (witness["movie_sha256"], witness["fceux_trace_sha256"])
    assert active_vine(other[7027]) and not active_vine(other[7026])
    return original, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=sha, e536_trace_sha256=known_sha,
                          e446_trace_sha256=other_sha, start=observe(FIRST, original[FIRST]))


def active_vine(ram):
    return ram[0x398] and ram[0x0f+5] and ram[0x16+5] == 47


def lift_foot(ram):
    return ram[0x1d] == 0 and ram[0xce] < 176 and not ram[0x0d] & A


def cap(ram, f):
    return (carry.live(ram) and ram[0x57] == 40
            and carry.x16(ram) == 17113 + 40 * (f-SHORE))


def observe(f, ram):
    return dict(carry.pose(f, ram), actors=vine.actors(ram), enemy_offset=ram[0x739],
                coin_brick=vine.tile(ram, 1008, 128), vine_block=vine.tile(ram, 1024, 80))


def route(end, jumps=()):
    return carry.route(FIRST, end, jumps=jumps)


def run_batch(name, end, plans, original, budget):
    carry.OUT = OUT
    named = ((label, route(end, jumps)) for label, jumps in plans.items())
    job = carry.job_for(MOVIE, FIRST, end, named, ((FIRST, end),))
    assert job["limits"]["max_emulated_frames"] <= budget
    rows, receipt = carry.batch(name, MOVIE, job, True)
    assert rows.pop("baseline") == {f: original[f] for f in range(FIRST, end+1)}
    return rows, receipt


def trimmed(receipt):
    return {key: value for key, value in receipt.items() if key != "candidates"}


def first_plant(rows):
    return next((f for f, ram in rows.items() if any(kind == 13 and x == 1352
                                                    for _, kind, x, _ in vine.actors(ram))), None)


def lift_screen(original):
    dates = [f for f in range(7003, 7013) if lift_foot(original[f-1])]
    plans = {f"j{f}-a{held}": ((f, held),) for f, held in
             product(dates, (16, 20, 22, 24, 26, 28, 32))}
    rows, receipt = run_batch("vine", VINE_END, plans, original, 14_000)
    qualified, hit_vine = [], 0
    for name, tape in rows.items():
        first = next((f for f, ram in tape.items() if active_vine(ram)), None)
        if first is None:
            continue
        hit_vine += 1
        shore = next((f for f in range(7020, 7067) if tape[f][0x1d] == 0 and tape[f][0xce] == 176
                      and carry.live(tape[f])), None)
        revealed = first_plant(tape)
        if shore and all(cap(tape[f], f) for f in range(FIRST, shore+1)) and revealed is None:
            qualified.append((shore, first, name))
    if not qualified:
        return (), original, dict(receipt=trimmed(receipt), lift_launches=dates, vine_count=hit_vine, plant_free=0)

    shore, first, chosen = min(qualified)
    tape = rows[chosen]
    return plans[chosen], tape, dict(receipt=trimmed(receipt), lift_launches=dates, vine_count=hit_vine,
                                    plant_free=len(qualified), label=chosen, first_vine=observe(first, tape[first]),
                                    shore=observe(shore, tape[shore]), allocation=observe(7068, tape[7068]))


def near_screen(prefix, trunk, original):
    plans = {f"j{f}-a{held}": prefix + ((f, held),)
             for f, held in product(range(7057, 7067), (17, 21, 24, 27, 29, 31))
             if trunk[f-1][0x1d] == 0 and carry.live(trunk[f-1]) and not trunk[f-1][0x0d] & A}
    rows, receipt = run_batch("near", NEAR_END, plans, original, 14_000)
    roots, seen = [], set()
    for name, tape in rows.items():
        launch, hold = plans[name][-1]
        dates = tuple(f for f in range(7086, 7107) if f >= launch+hold
                      and cap(tape[f-1], f-1) and tape[f-1][0x1d] == 0 and not tape[f-1][0x0d] & A)
        heights = tuple(tape[f-1][0xce] for f in dates)
        signature = (dates, heights)
        if dates and signature not in seen:
            seen.add(signature)
            roots.append((name, tuple(zip(dates, heights))))
    roots.sort(key=lambda root: (-len({h for _, h in root[1]}), -len(root[1]), root[1], root[0]))
    return plans, rows, roots[:2], dict(receipt=trimmed(receipt), distinct_footings=len(roots), chosen=roots[:2])


def far_screen(plans, near, roots, original, budget):
    far_plans, inherited = {}, {}
    max_schedules = (budget-FIRST)//(END-FIRST)-2
    phases = []
    for name, dates in roots:
        representative = sorted({height: f for f, height in reversed(dates)}.values())
        times = representative + [f for f, _ in dates if f not in representative]
        phases.append(tuple((name, f, hold) for f, hold in product(times[:10], (14, 18, 22, 26, 30))))
    schedules = sorted((i, *plan) for phase in phases for i, plan in enumerate(phase))
    for _, name, f, hold in schedules[:min(max_schedules, 100)]:
        label = f"{name}-to{f}-a{hold}"
        far_plans[label] = plans[name] + ((f, hold),)
        inherited[label] = name
    rows, receipt = run_batch("far", END, far_plans, original, budget)
    for name, tape in rows.items():
        inherited_rows = near[inherited[name]]
        takeoff = far_plans[name][-1][0]
        assert all(tape[f] == inherited_rows[f] for f in range(FIRST, takeoff))
    return far_plans, rows, receipt


def carry_to_source(plans, rows, receipt):
    full = {name: tape for name, tape in rows.items() if cap(tape[7152], 7152)
            and tuple(tape[7152][0x750:0x752]) == (47, 0)}
    safe = []
    for name, tape in full.items():
        for f in range(7146, END+1):
            ram = tape[f]
            if (carry.live(ram) and ram[0x1d] == 0 and ram[0xce] == 128
                    and carry.camera(ram) <= 1216 and tuple(ram[0x750:0x752]) == (47, 0)):
                safe.append((-carry.x16(ram), f, first_plant(tape) is not None, name))
    result = dict(receipt=trimmed(receipt), full_pace=len(full), safe_foot_count=len(safe),
                  plant_free_pace=sum(first_plant(tape) is None for tape in full.values()))
    if not safe:
        return result
    _, f, has_plant, name = min(safe)
    tape = rows[name]
    movie = OUT / "far/candidates" / f"{name}.fm2"
    assert carry.digest(movie) == receipt["candidates"][movie.name]
    source, selected = (carry.fm2.read_movie(p)[3] for p in (MOVIE, movie))
    assert selected[:FIRST] == source[:FIRST] and selected[END:] == source[END:]
    assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(source, selected, strict=True))
    pinned, sha = pin(movie, "wide-source", END)
    assert pinned == tape
    assert all(cap(tape[date], date) for date in range(FIRST, f+1))
    target = HERE / "candidates/wide-vine-source.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, target)
    report = dict(case=name, jumps=plans[name], movie=target.relative_to(HERE).as_posix(),
                  movie_sha256=carry.digest(target), trace_sha256=sha, matches=len(tape),
                  safe=observe(f, tape[f]), has_source_plant=has_plant,
                  rows=[observe(n, tape[n]) for n in (7044, 7057, 7068, 7106, 7146, 7152, END)])
    return dict(result, pinned=report)


def run():
    original, proof = controls()
    prefix, trunk, vine_result = lift_screen(original)
    plans, rows, roots, near = near_screen(prefix, trunk, original)
    report = dict(controls=proof, vine=vine_result, near=near)
    if roots:
        plans, rows, receipt = far_screen(plans, rows, roots, original, 32_000-near["receipt"]["advances"])
        report["far"] = carry_to_source(plans, rows, receipt)
    return report


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
