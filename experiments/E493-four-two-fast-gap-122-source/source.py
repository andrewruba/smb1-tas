#!/usr/bin/env python3
"""Check stock 4-2 pipe timing from E492's faster dry shore."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E493"
PREVIOUS = HERE.parent / "E492-four-two-post-reset-floor-restart"
MOVIE = PREVIOUS / "candidates/second-strip-floor-restart.fm2"
EARLY, SHORE, NEAR, LATCH, END = 7051, 7055, 7089, 7160, 7163
CAP, PIXEL, MOUTH, CAMERA_MAX = 40, 16, 1348 * 16, 1216
RIGHT_DEST = bytes((47, 0))

spec = spec_from_file_location("e493_restart", PREVIOUS / "restart.py")
restart = module_from_spec(spec)
spec.loader.exec_module(restart)
carry, window = restart.carry, restart.window


def ceiling(shore):
    start_x = carry.x16(shore)
    gap = start_x // PIXEL - carry.camera(shore)
    safe_x = (CAMERA_MAX + gap + 1) * PIXEL - 1
    caps = {}
    for f in range(SHORE + 1, LATCH):
        post = min(start_x + CAP * (f - SHORE), safe_x) - PIXEL
        gain = sum(min(CAP, 2 * n) for n in range(1, LATCH - f + 1))
        caps[f] = post + gain
    return dict(samples=len(caps), ordinary_cap_x16=start_x + CAP * (LATCH - SHORE),
                ordinary_safe_x16=safe_x, first_reset_admitted={f: x for f, x in caps.items() if x >= MOUTH},
                best_at_7160_x16=max(caps.values()))


def verified_shore():
    proof = carry.load(PREVIOUS / "evidence.json")["pinned"]
    rows, sha = carry.pin_samples(MOVIE, restart.OUT / "fceux-restart")
    assert (sha, carry.digest(MOVIE)) == (proof["trace_sha256"], proof["sha256"])
    assert (carry.x16(rows[SHORE]), carry.camera(rows[SHORE]), rows[SHORE][0x57]) == (17735, 986, CAP)
    assert all(carry.live(rows[f]) and rows[f][0xCE] == 176 and rows[f][0x1D] == 0
               for f in range(EARLY, SHORE + 1))
    return rows


def near_batch(rows):
    tests = ((f"near-{f}-a{hold}", carry.route(EARLY, NEAR, [(f, min(hold, NEAR + 1 - f))]))
             for f, hold in product(range(7054, 7061), (23, 25, 27, 29, 30, 32)))
    job = carry.job_for(MOVIE, EARLY, NEAR, tests, ((EARLY, SHORE), (NEAR, NEAR)))
    data, receipt = carry.batch("near", MOVIE, job, True)
    restored = data.pop("baseline")
    assert all(restored[f] == rows[f] for f in range(EARLY, SHORE + 1))
    leads = [(name, trace[NEAR]) for name, trace in data.items()
             if carry.live(trace[NEAR]) and trace[NEAR][0x57] == CAP]
    leads.sort(key=lambda pair: (-carry.x16(pair[1]), carry.camera(pair[1]), pair[1][0x1D], pair[0]))
    distinct = {}
    for name, ram in leads:
        key = (carry.x16(ram), carry.camera(ram), ram[0xCE], ram[0x1D], ram[0x9F], ram[0x416], ram[0x705])
        distinct.setdefault(key, (name, ram))
    retained = list(distinct.values())[:4]
    summary = {k: v for k, v in receipt.items() if k != "candidates"}
    return retained, summary | dict(live_at_cap=len(leads), distinct=len(distinct),
                                   leaders={name: carry.pose(NEAR, ram) for name, ram in retained}), receipt


def source_batch(name, control, near_receipt):
    tape = OUT / "near/candidates" / f"{name}.fm2"
    assert carry.digest(tape) == near_receipt["candidates"][tape.name]
    windows = ((NEAR, NEAR), (7093, 7112), (7138, END))
    _, near_jump, near_hold = name.split("-")
    remaining = max(0, int(near_jump) + int(near_hold[1:]) - (NEAR + 1))
    near_tail = [(NEAR + 1, remaining)] if remaining else []
    tests = ((f"tall-{f}-a{hold}-{label}", carry.route(NEAR, END, [*near_tail, (f, hold)], [(f-1, f-1, brake)]))
             for f, hold, (label, brake) in product(range(7094, 7100), (6, 12, 16, 18, 20, 24, 29),
                                                     (("run", carry.RIGHT), ("left", carry.BRAKE))))
    job = carry.job_for(tape, NEAR, END, tests, windows)
    data, receipt = carry.batch(name, tape, job, True)
    assert data.pop("baseline")[NEAR] == control
    return data, receipt


def measured_launches(rows):
    windows = ((EARLY, SHORE), (7093, 7099))
    tests = ((f"near-{f}-a{hold}", carry.route(EARLY, 7099, [(f, hold)]))
             for f, hold in product(range(7054, 7060), range(29, 33)))
    job = carry.job_for(MOVIE, EARLY, 7099, tests, windows)
    data, receipt = carry.batch("support", MOVIE, job, True)
    baseline = data.pop("baseline")
    assert all(baseline[f] == rows[f] for f in range(EARLY, SHORE + 1))
    found = []
    for name, trace in data.items():
        for f in range(7093, 7100):
            ram = trace[f]
            if (safe(ram) and (ram[0x1D], ram[0xCE], ram[0x57]) == (0, 112, CAP)
                    and carry.x16(ram) >= 1205 * PIXEL and not ram[0x6FC] & 0x80):
                found.append((name, f, ram))
    found.sort(key=lambda item: (-carry.x16(item[2]) + CAP * (item[1] - SHORE), item[1], item[0]))
    distinct = {}
    for name, f, ram in found:
        distinct.setdefault(f, (name, f, ram))
    retained = list(distinct.values())[:6]
    if len(retained) < 6:
        keys = {(f, carry.x16(ram), ram[0x705]) for _, f, ram in retained}
        for item in found:
            _, f, ram = item
            key = f, carry.x16(ram), ram[0x705]
            if key not in keys and len(retained) < 6:
                retained.append(item)
                keys.add(key)
    summary = {k: v for k, v in receipt.items() if k != "candidates"}
    return retained, summary | dict(qualifying_samples=len(found), retained=[
        dict(trial=name, pose=carry.pose(f, ram)) for name, f, ram in retained
    ])


def retimed_batch(selected, rows):
    tests = {}
    for name, f, _ in selected:
        _, near_f, near_hold = name.split("-")
        for hold in (6, 12, 18, 20, 24, 29):
            tests[f"{name}-tall-{f+1}-a{hold}"] = carry.route(
                EARLY, END, [(int(near_f), int(near_hold[1:])), (f+1, hold)],
            )
    windows = ((EARLY, EARLY), (7093, 7112), (7138, END))
    job = carry.job_for(MOVIE, EARLY, END, tests.items(), windows)
    data, receipt = carry.batch("retimed", MOVIE, job, True)
    assert data.pop("baseline")[EARLY] == rows[EARLY]
    for name, f, control in selected:
        for trial, trace in data.items():
            if trial.startswith(f"{name}-tall-{f+1}-"):
                assert trace[f] == control
    return data, receipt


def safe(ram):
    return carry.live(ram) and ram[0x750:0x752] == RIGHT_DEST and carry.camera(ram) <= CAMERA_MAX


def plant_slots(ram):
    return [i for i in range(5) if ram[0x0F+i] and ram[0x16+i] == 13
            and 256 * ram[0x6E+i] + ram[0x87+i] == 1352]


def candidate_movie(name, receipt):
    tape = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
    assert carry.digest(tape) == receipt["candidates"][tape.name]
    return tape


def pin(tape, stage, start, end):
    window.OUT, window.FIRST, window.LAST = OUT, start, end
    return window.pin(tape, stage)


def late_summary(batches, theoretical):
    copies, best_safe, best_top, potential = [], [], [], []
    stops, plants, run_through, misses = set(), set(), set(), set()
    admitted = theoretical["first_reset_admitted"]
    for data, receipt in batches:
        copies.append({key: value for key, value in receipt.items() if key != "candidates"})
        for name, trace in data.items():
            live_route = (receipt["batch"], name)
            for f, ram in trace.items():
                item = (carry.x16(ram), f, name, trace, receipt)
                if f <= LATCH and safe(ram):
                    best_safe.append(item)
                    if ram[0xCE] == 128 and ram[0x1D] == 0:
                        best_top.append(item)
                        if carry.x16(ram) >= MOUTH:
                            potential.append(item)
                if plant_slots(ram):
                    plants.add(live_route)
                if (7138 < f <= LATCH and safe(ram) and carry.x16(ram) >= 1320 * PIXEL
                        and ram[0x57] == 0 and ram[0x785] == 16 and trace[f-1][0x57] != 0):
                    stops.add((live_route, f, carry.x16(ram), ram[0xCE], f in admitted))
                if 7138 <= f <= LATCH and carry.live(ram) and carry.x16(ram) >= 1339 * PIXEL:
                    run_through.add(live_route)
                if 7138 <= f <= END and ram[0x0E] == 0x0B:
                    misses.add(live_route)
    assert sum(r["trials"] for r in copies) <= 336

    def best(rows):
        row = max(rows, key=lambda item: (item[0], -item[1], item[4]["batch"], item[2]), default=None)
        return (carry.pose(row[1], row[3][row[1]]) | dict(batch=row[4]["batch"], trial=row[2])) if row else None

    return dict(batches=copies, observed_source_plant=len(plants), reach_camera_threshold=len(run_through),
                source_corridor_death=len(misses), camera_safe_stops=len(stops),
                pace_date_stops=sum(stop[-1] for stop in stops), stop_dates=sorted({stop[1] for stop in stops}),
                best_safe=best(best_safe), best_safe_top=best(best_top), mouth_histories=len(potential)), potential, best_safe, best_top


def confirm(rows, stage):
    eligible = [row for row in rows if row[0] >= 1338 * PIXEL]
    if not eligible:
        return None
    _, _, name, native, receipt = max(eligible, key=lambda row: (row[0], -row[1], row[2], row[4]["batch"]))
    tape = candidate_movie(name, receipt)
    observed, sha = pin(tape, "fast-source", min(native), END)
    assert all(observed[f] == ram for f, ram in native.items())
    retained = HERE / "candidates/fast-gap-122-source.fm2"
    retained.parent.mkdir(exist_ok=True)
    shutil.copyfile(tape, retained)
    crossed = next((f for f in range(7138, END + 1) if carry.camera(observed[f]) > CAMERA_MAX), None)
    changed = next((f for f in range(7138, END + 1) if observed[f][0x750:0x752] != RIGHT_DEST), None)
    first_plant = next((f for f, ram in observed.items() if plant_slots(ram)), None)
    death = next((f for f, ram in observed.items() if ram[0x0E] == 0x0B), None)
    return dict(stage=stage, tape=retained.relative_to(HERE).as_posix(), sha256=carry.digest(retained),
                samples=len(native), trace_sha256=sha, first_camera_crossing=crossed, destination_switch=changed,
                first_plant=first_plant, first_death=death,
                points=[carry.pose(f, observed[f]) for f in (7144, 7146, 7147, 7148, 7149, 7160)])


def run():
    carry.OUT = OUT
    rows = verified_shore()
    arithmetic = ceiling(rows[SHORE])
    selected, near, receipt = near_batch(rows)
    batches = [source_batch(n, ram, receipt) for n, ram in selected]
    late, potential, safe_rows, safe_top = late_summary(batches, arithmetic)
    advances = near["advances"] + sum(batch["advances"] for batch in late["batches"])
    assert advances <= 62_500
    support = retimed = None
    extra_advances = 0
    if not potential and late["best_safe_top"] is None:
        measured, support = measured_launches(rows)
        extra_advances = support["advances"]
        if measured:
            retimed, found, more_safe, more_top = late_summary([retimed_batch(measured, rows)], arithmetic)
            extra_advances += retimed["batches"][0]["advances"]
            assert extra_advances <= 25_000
            potential.extend(found)
            safe_rows.extend(more_safe)
            safe_top.extend(more_top)
    # A legal mouth earns a separate Down run before the source comparison can be closed.
    if potential:
        with (OUT / "mouths.json").open("w") as stream:
            json.dump([{"frame": f, "tape": str(candidate_movie(name, receipt))} for _, f, name, _, receipt in potential], stream)
        raise RuntimeError("Measured 47/0 footing at the mouth; replay actual Down and descent")
    pinned = confirm(safe_top, "shallow support") or confirm(safe_rows, "camera limit")
    return dict(shore=carry.pose(SHORE, rows[SHORE]), single_west=arithmetic, near=near, late=late, support=support, retimed=retimed,
                native_advances=advances + extra_advances, above_initial_budget=max(0, advances - 62_000), pinned=pinned)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
