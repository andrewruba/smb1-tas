#!/usr/bin/env python3
"""Combine two verified stock NES 4-2 controller improvements."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E503"
E495 = HERE.parent / "E495-four-two-gap-122-vine"
E500 = HERE.parent / "E500-four-two-before-second-strip-reset"
FAST = E500 / "candidates/earlier-second-strip-reset.fm2"
VINE = E495 / "candidates/plant-free-cap.fm2"
FIRST, SHORE, NEAR, LATCH, END = 6972, 7055, 7100, 7160, 7163
TARGET_X16, TARGET_GAP = 17743, 122

spec = spec_from_file_location("vine_composition", E495 / "vine.py")
vine = module_from_spec(spec)
spec.loader.exec_module(vine)
source, carry = vine.previous, vine.carry


def clean(receipt):
    return {k: v for k, v in receipt.items() if k != "candidates"}


def candidate(name, receipt):
    tape = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
    assert carry.digest(tape) == receipt["candidates"][tape.name]
    return tape


def batch(name, movie, first, last, tests, windows, control, count, limit):
    job = carry.job_for(movie, first, last, tests, windows)
    assert len(job["trials"]) <= count and job["limits"]["max_emulated_frames"] <= limit
    data, receipt = carry.batch(name, movie, job, True)
    restored = data.pop("baseline")
    assert all(restored[f] == control[f] for f in set(restored) & set(control))
    return data, receipt


def authenticated():
    fast, fast_sha = carry.pin_samples(FAST, OUT.parent / "E500/fceux-approach")
    old, old_sha = carry.pin_samples(VINE, OUT.parent / "E495/fceux-plant-free-cap")
    proof = carry.load(E495 / "evidence.json")["pinned"]
    assert (carry.digest(VINE), old_sha) == (proof["movie_sha256"], proof["trace_sha256"])
    assert carry.digest(FAST) == "50ea0a850ccddb87ae2d327ae2ff0041a39329f1bece3650b6f1acd17548e3a1"
    assert (carry.x16(fast[SHORE]), carry.camera(fast[SHORE]), fast[SHORE][0x57]) == (TARGET_X16, 986, 40)
    assert carry.x16(fast[SHORE]) - carry.x16(old[SHORE]) == 8
    assert (fast[FIRST][0xCE], fast[FIRST][0x1D], fast[FIRST][0x57]) == (176, 0, 40)
    return fast, dict(fast_movie_sha256=carry.digest(FAST), fast_trace_sha256=fast_sha,
                      vine_movie_sha256=proof["movie_sha256"], vine_trace_sha256=old_sha)


def graft(control):
    base = vine.controller(FAST)
    cases, launch = {}, {}
    for release, (f, hold) in product(range(6980, 6983), ((0, 0), (6998, 18), (6998, 24), (6999, 16), (6999, 18), (6999, 20))):
        name = f"release-{release}-jump{f}-a{hold}"
        edits = ((release, release, carry.RIGHT),)
        if f:
            edits += ((f, f+hold-1, vine.RIGHT_A),)
        cases[name] = vine.sequence(base, 7058, edits, start=FIRST)
        launch[name] = f
    windows = ((FIRST, 7000), (7016, 7028), (7044, 7058))
    data, receipt = batch("graft", FAST, FIRST, 7058, cases.items(), windows, control, 18, 9_000)
    found, outcomes = [], {}
    for name, rows in data.items():
        r = rows[SHORE]
        f = launch[name]
        support = [date for date in range(6996, 7001) if vine.lift_support(rows[date])]
        blocked = not source.plant_slots(rows[7058]) and vine.occupied(rows[7058]) == 5
        made_vine = next((d for d, ram in rows.items() if vine.bump(ram)), None)
        outcomes[name] = dict(lift_support=support, jumped_from_lift=f-1 in support, vine=made_vine,
                              plant_slots=source.plant_slots(rows[7058]), ordinary_slots=vine.occupied(rows[7058]),
                              shore=carry.pose(SHORE, r))
        if (f-1 in support and made_vine and blocked and source.safe(r) and (r[0xCE], r[0x1D], r[0x57]) == (176, 0, 40)
                and carry.x16(r) >= TARGET_X16 and carry.x16(r)//16-carry.camera(r) >= TARGET_GAP):
            found.append((carry.x16(r), -carry.camera(r), name))
    winner = max(found, default=None)
    summary = dict(receipt=clean(receipt), useful=len(found), outcomes=outcomes)
    return (candidate(winner[2], receipt), data[winner[2]], winner[2], summary) if winner else (None, None, None, summary)


def near_pipe(movie, control):
    first = 7053
    tests = {f"near-{f}-a{hold}": (f, hold) for f, hold in product(range(7054, 7057), range(29, 33))}
    windows = ((first, 7058), (7093, NEAR))
    schedules = [(name, carry.route(first, NEAR, [jump])) for name, jump in tests.items()]
    data, receipt = batch("near", movie, first, NEAR, schedules, windows, control, 12, 8_000)
    supports = []
    for name, rows in data.items():
        for f in range(7093, NEAR):
            r = rows[f]
            expected_x = TARGET_X16 + 40 * (f-SHORE)
            if (source.safe(r) and not (r[0x6FC] & 128) and (r[0xCE], r[0x1D], r[0x57]) == (112, 0, 40)
                    and carry.x16(r) >= 1205*16):
                supports.append((expected_x-carry.x16(r), f, name, r))
    distinct = {}
    for _, f, name, r in sorted(supports):
        distinct.setdefault(f, (name, f, r))
    kept = list(distinct.values())[:4]
    return [(tests[name], name, f, r) for name, f, r in kept], dict(receipt=clean(receipt), supported=len(supports),
                                                                  selected=[carry.pose(f, r) | {"trial": n} for n, f, r in kept])


def source_pipe(movie, control, launches):
    first = 7053
    tests, expected = {}, {}
    for near_jump, name, f, r in launches:
        for h in (*range(16, 23), 15 if f == 7094 else 29):
            label = f"{name}-tall-{f+1}-a{h}"
            tests[label] = carry.route(first, END, (near_jump, (f+1, h)))
            expected[label] = f, r
    windows = ((first, 7058), (7093, NEAR), (7134, END))
    data, receipt = batch("source", movie, first, END, tests.items(), windows, control, 32, 11_000)
    safe, stops, mouths = [], [], []
    capped, crosses, absent = 0, 0, 0
    for label, rows in data.items():
        f, r = expected[label]
        assert rows[f] == r
        absent += not any(source.plant_slots(ram) for ram in rows.values())
        capped += carry.live(rows[LATCH]) and rows[LATCH][0x57] == 40
        crosses += any(carry.live(ram) and carry.x16(ram) >= source.MOUTH for f, ram in rows.items() if 7134 <= f <= LATCH)
        for f in range(7135, LATCH+1):
            r = rows[f]
            x = carry.x16(r)
            if not source.safe(r) or x < 1320*16:
                continue
            if r[0x785] == 16 and r[0x57] == 0 and not rows[f-1][0x785]:
                stops.append((x, f, label))
            if (r[0x1D], r[0xCE]) == (0, 128):
                safe.append((x, f, label))
                if x >= source.MOUTH:
                    mouths.append((x, f, label))
    if mouths:
        (OUT / "mouths.json").write_text(json.dumps([(f, str(candidate(n, receipt))) for _, f, n in mouths]))
        raise RuntimeError("A real safe source mouth earned a Down and full descent comparison")
    best = max(safe, key=lambda row: (row[0], -row[1], row[2]), default=None)
    latest = max(stops, key=lambda row: (row[0], -row[1], row[2]), default=None)
    # Keep the cap line with the best observed shallow pose, then the fastest alive alternative.
    winner = best[2] if best else max(data, key=lambda n: (carry.live(data[n][LATCH]), carry.x16(data[n][LATCH]), n))
    return winner, data[winner], receipt, dict(receipt=clean(receipt), no_plant=absent, capped_at_7160=capped,
            reaches_mouth_before_7161=crosses, stops=len(stops), safe_mouths=len(mouths),
            best_safe=carry.pose(best[1], data[best[2]][best[1]]) | {"trial": best[2]} if best else None,
            best_first_stop=carry.pose(latest[1], data[latest[2]][latest[1]]) | {"trial": latest[2]} if latest else None)


def confirm(tape, native, label, graft_rows):
    source.window.OUT, source.window.FIRST, source.window.LAST = OUT, FIRST, END
    rows, sha = source.window.pin(tape, "faster-plant-free")
    assert all(rows[f] == r for f, r in native.items())
    assert all(rows[f] == graft_rows[f] for f in range(FIRST, 7054) if f in graft_rows)
    assert not any(source.plant_slots(ram) for ram in rows.values())
    kept = HERE / "candidates/faster-plant-free.fm2"
    kept.parent.mkdir(exist_ok=True)
    shutil.copyfile(tape, kept)
    camera = next((f for f, r in rows.items() if carry.camera(r) > 1216), None)
    swap = next((f for f, r in rows.items() if r[0x750:0x752] != bytes((47, 0))), None)
    first_mouth = next((f for f, r in rows.items() if carry.live(r) and carry.x16(r) >= source.MOUTH
                        and (r[0x1D], r[0xCE]) == (0, 128)), None)
    dates = sorted({6998, 7055, 7058, 7094, 7144, 7145, 7146, 7147, 7151, LATCH, *([first_mouth] if first_mouth else [])})
    return dict(trial=label, tape=kept.relative_to(HERE).as_posix(), movie_sha256=carry.digest(kept), trace_sha256=sha,
                native_samples=len(native), first_camera_crossing=camera, destination_switch=swap, first_mouth=first_mouth,
                points=[carry.pose(f, rows[f]) for f in dates])


def run():
    carry.OUT = OUT
    control, proof = authenticated()
    movie, observed, root, graft_report = graft(control)
    if movie is None:
        return dict(parent=proof, graft=graft_report, near=None, source=None, pinned=None)
    launches, near = near_pipe(movie, observed)
    late = None
    tape, native, label = movie, observed, root
    if launches:
        label, native, receipt, late = source_pipe(movie, observed, launches)
        assert near["receipt"]["advances"] + receipt["advances"] <= 19_000
        tape = candidate(label, receipt)
    return dict(parent=proof, graft=graft_report, selected_graft=root, near=near, source=late,
                pinned=confirm(tape, native, label, observed))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
