#!/usr/bin/env python3
"""Measure stock NES 4-2 source contacts from the fast gap-122 approach."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E494"
E493 = HERE.parent / "E493-four-two-fast-gap-122-source"
MOVIE = E493 / "candidates/fast-gap-122-source.fm2"
BRANCH, LAST, END = 7094, 7160, 7163
PIXEL, CAP, CAMERA, MOUTH = 16, 40, 1216, 1348 * 16
WINDOWS = ((BRANCH, 7118), (7138, END))
OLD_HOLDS = (6, 12, 18, 20, 24, 29)

spec = spec_from_file_location("e494_source", E493 / "source.py")
source = module_from_spec(spec)
spec.loader.exec_module(source)
carry = source.carry
sys.path.insert(0, str(HERE.parent / "E222-four-two-post-bridge-stop"))
import audit


def source_terrain(ram):
    return {(x, y): audit.tile(ram, x, y) for x, y in product(range(1312, 1376, 16), range(32, 225, 16))}


def controls():
    proof = carry.load(E493 / "evidence.json")["pinned"]
    rows, sha = carry.pin_samples(MOVIE, source.OUT / "fceux-fast-source")
    assert (carry.digest(MOVIE), sha) == (proof["sha256"], proof["trace_sha256"])
    first = rows[BRANCH]
    assert source.safe(first) and (carry.x16(first), first[0xCE], first[0x57], first[0x1D]) == (19295, 112, 40, 0)
    assert all(carry.x16(rows[f]) - carry.x16(rows[f-1]) == CAP for f in range(BRANCH+1, 7149))
    checked = {file: carry.digest(audit.GAME_DIR / file) for file in audit.GAME_SOURCE}
    assert checked == audit.GAME_SOURCE
    terrain = source_terrain(rows[7146])
    assert [terrain[x, 160] for x in range(1312, 1376, 16)] == [0, 0, 0x10, 0x11]
    assert all(source_terrain(rows[f]) == terrain for f in range(7138, 7151))
    return rows, dict(movie_sha256=proof["sha256"], trace_sha256=sha, exact_cap_moves=7148-BRANCH,
                      start=carry.pose(BRANCH, first), source_files=checked)


def ordinary_recovery(updates):
    # The most favorable signed raw speed starts at zero with force 255.
    # Every ordinary friction step contributes at most 2*$e4 force units.
    return sum(min(CAP, (255 + 456 * n) // 256) for n in range(1, updates + 1))


def bound(rows):
    start = carry.x16(rows[7055])
    start_gap = start // PIXEL - carry.camera(rows[7055])
    safe_limit = (CAMERA + start_gap + 1) * PIXEL - 1
    dates = {}
    for f in range(7056, LAST):
        ceiling = min(start + CAP * (f - 7055), safe_limit)
        post = ceiling - PIXEL
        remaining = LAST - f
        dates[f] = dict(pre_x16=ceiling, west_x16=post, remaining=remaining,
                        no_block_x16=post+ordinary_recovery(remaining),
                        blocked_first_x16=post+ordinary_recovery(remaining-1))
    assert max(r["blocked_first_x16"] for r in dates.values()) < MOUTH
    return dict(checked_dates=len(dates), max_friction=456, max_initial_force=255,
                best_blocked_date=max(dates, key=lambda f: dates[f]["blocked_first_x16"]),
                no_block_possible=[f for f, r in dates.items() if r["no_block_x16"] >= MOUTH],
                window={f: dates[f] for f in range(7145, 7149)})


def native(name, tests, rows, budget, upper):
    cfg = carry.job_for(MOVIE, BRANCH, END, tests, WINDOWS)
    assert len(cfg["trials"]) <= upper and cfg["limits"]["max_emulated_frames"] <= budget
    data, receipt = carry.batch(name, MOVIE, cfg, True)
    baseline = data.pop("baseline")
    assert baseline == {f: rows[f] for a, b in WINDOWS for f in range(a, b+1)}
    return data, receipt


def missing_holds():
    timings = product(range(BRANCH+1, BRANCH+7), sorted(set(range(1, 41)) - set(OLD_HOLDS)))
    return {f"tall-{takeoff}-a{hold}": (takeoff, hold) for takeoff, hold in timings}


def rehop_cases(data, jump_rows, fresh):
    found = []
    for name, trace in data.items():
        if name not in fresh:
            continue
        start, hold = fresh[name]
        for f in range(max(start+hold, 7106), 7117):
            ram = trace.get(f)
            if (ram and source.safe(ram) and ram[0x57] == CAP and ram[0xCE] == 64 and ram[0x1D] == 0
                    and not ram[0x6FC] & 0x80 and carry.x16(ram) == jump_rows + CAP * (f-BRANCH)):
                found.append((f, start, hold, name, ram))
                break
    found.sort(key=lambda item: item[:4])
    unique = {}
    for f, launch, hold, name, ram in found:
        distinct = (f, ram[0x705], ram[0x416])
        unique.setdefault(distinct, (f, launch, hold, name, ram))
    chosen = list(unique.values())[:4]
    tests, matches = {}, {}
    for f, launch, hold, name, ram in chosen:
        for takeoff, length in product((f+1, f+2), (1, 2, 3, 4, 6, 8, 12)):
            label = f"{name}-rehop-{takeoff}-a{length}"
            tests[label] = carry.route(BRANCH, END, ((launch, hold), (takeoff, length)))
            matches[label] = f, ram
    return tests, matches, dict(feet=len(found), distinct=len(unique), selected=[
        carry.pose(f, ram) | {"trial": name} for f, _, _, name, ram in chosen])


def summary(data, receipt):
    contacts, first_west, blocks, shallow, capped, qualified = [], [], [], [], [], []
    corridor, plant_clear = set(), set()
    for name, trace in data.items():
        for f in range(7139, LAST+1):
            ram = trace[f]
            x = carry.x16(ram)
            if carry.live(ram) and x >= 1339*PIXEL:
                corridor.add(name)
            if carry.live(ram) and x >= 1364*PIXEL:
                plant_clear.add(name)
            if not source.safe(ram) or x < 1320*PIXEL:
                continue
            if ram[0x785] == 16 and ram[0x57] == 0:
                contacts.append((x, f, name, trace, receipt))
                if ram[0x490] == 254:
                    if not trace[f-1][0x785] and carry.signed(trace[f-1][0x57]) > 0:
                        first_west.append((x, f, name, trace, receipt))
                    if carry.signed(trace[f+1][0x57]) <= 0:
                        blocks.append((x, f, name, trace, receipt))
            if (ram[0xCE], ram[0x1D]) == (128, 0):
                shallow.append((x, f, name, trace, receipt))
                if ram[0x57] == CAP:
                    capped.append((x, f, name, trace, receipt))
                if x >= MOUTH:
                    qualified.append((x, f, name, trace, receipt))

    def best(rows):
        record = max(rows, key=lambda item: (item[0], -item[1], item[2]), default=None)
        if record:
            _, f, name, trace, _ = record
            return carry.pose(f, trace[f]) | {"trial": name}
        return None

    counts = Counter(f for _, f, _, _, _ in contacts)
    west_eligible = [r for r in blocks if r[1] in (7146, 7147)]
    proof = {k: v for k, v in receipt.items() if k != "candidates"}
    return dict(receipt=proof, reaches_1339=len(corridor), passes_plant=len(plant_clear),
                safe_contacts=dict(sorted(counts.items())), blocked_next=len(blocks),
                west_7146_or_7147=len(west_eligible), first_west_dates=dict(sorted(Counter(r[1] for r in first_west).items())),
                first_west_7146_or_7147=sum(r[1] in (7146, 7147) for r in first_west), best_stop=best(contacts),
                pace_window_stop=best(west_eligible), best_safe_shallow=best(shallow),
                best_safe_cap=best(capped), safe_mouth_frames=len(qualified)), blocks, qualified


def pin_lead(entries):
    useful = [r for r in entries if r[1] in (7146, 7147)]
    if not useful:
        return None
    _, f, name, trace, receipt = max(useful, key=lambda r: (r[0], -r[1], r[2]))
    tape = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
    assert carry.digest(tape) == receipt["candidates"][tape.name]
    source.window.OUT, source.window.FIRST, source.window.LAST = OUT, BRANCH, END
    observed, sha = source.window.pin(tape, "pace-window-contact")
    assert all(observed[frame] == ram for frame, ram in trace.items())
    saved = HERE / "candidates/source-window-contact.fm2"
    saved.parent.mkdir(exist_ok=True)
    shutil.copyfile(tape, saved)
    return dict(trial=name, tape=saved.relative_to(HERE).as_posix(), sha256=carry.digest(tape),
                trace_sha256=sha, matched_samples=len(trace),
                contact=[carry.pose(t, observed[t]) for t in range(f-1, f+4)])


def run():
    carry.OUT = OUT
    rows, authenticated = controls()
    pace = bound(rows)
    missing = missing_holds()
    assert len(missing) == 204
    tests = ((n, carry.route(BRANCH, END, [jump])) for n, jump in missing.items())
    traces, receipt = native("duration", tests, rows, 22_000, 204)
    long, all_blocks, all_mouths = summary(traces, receipt)
    # The E493 six durations were measured through the same branch prefix.
    # Their saved rows also provide physical short-hop footing.
    old = source.OUT / "retimed"
    source_proof = carry.load(E493 / "evidence.json")["retimed"]["batches"][0]
    assert carry.digest(old / "trace.csv") == source_proof["trace_sha256"]
    old_traces, old_jumps = {}, {}
    for label, f, ram in carry.observed(old):
        if label.startswith("near-7054-a31-tall-"):
            _, _, _, _, launch, hold = label.split("-")
            old_jumps[label] = int(launch), int(hold[1:])
            old_traces.setdefault(label, {})[f] = ram
    assert len(old_jumps) == 36
    tests, expected, contacts = rehop_cases(traces | old_traces, carry.x16(rows[BRANCH]), missing | old_jumps)
    rehops = None
    if tests:
        replayed, proof = native("rehop", tests.items(), rows, 12_000, 56)
        for label, trace in replayed.items():
            f, reference = expected[label]
            assert trace[f] == reference
        rehops, blocks, mouths = summary(replayed, proof)
        all_blocks.extend(blocks)
        all_mouths.extend(mouths)
    if all_mouths:
        mouths = [(x, f, name, receipt["batch"]) for x, f, name, _, receipt in all_mouths]
        (OUT / "mouths.json").write_text(json.dumps(mouths, indent=2) + "\n")
        raise RuntimeError("A safe mouth requires a Down and descent comparison")
    return dict(control=authenticated, ordinary_restart=pace, duration=long, prior_descent_trace=source_proof["trace_sha256"],
                tall_footing=contacts, rehop=rehops, pinned=pin_lead(all_blocks))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
