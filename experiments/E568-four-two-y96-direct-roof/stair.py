#!/usr/bin/env python3
"""Check stock NES direct staircase jumps and a distinct pre-lock rehop window."""

import argparse
from collections import Counter
import csv
from itertools import product
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent
OUT = ROOT / "local/experiments/E568"
E564 = EXP / "E564-four-two-early-low-pipe-launch"
MOVIE = E564 / "candidates/early-low-pipe.fm2"
FIRST, LOCK, END = 7523, 7596, 7940
A, CAP = 128, 40

sys.path.insert(0, str(EXP / "E560-four-two-earlier-room-continuation"))
import room
from room import carry, source
from audit import tile


def controls():
    e564 = carry.load(E564 / "evidence.json")["pinned"]
    assert e564["movie"] == MOVIE.relative_to(E564).as_posix()
    original, trace = carry.pin_samples(MOVIE, OUT.parent / "E564" / e564["archive"])
    assert (carry.digest(MOVIE), trace) == (e564["movie_sha256"], e564["trace_sha256"])
    _, donor_info = room.donors()
    leader = room.E122 / "candidates/world-eight-7711.fm2"
    e122, leading_trace = carry.pin_samples(leader, OUT.parent / "E122/fceux-retimed-roof-001")
    assert leading_trace == donor_info["E122"]["trace_sha256"]
    assert all(carry.digest(source.GAME_DIR / p) == d for p, d in source.GAME_SOURCE.items())
    for movie in (original, e122):
        assert movie[7161][0x0e] == 3 and movie[7161][0x6ff] == 0
        assert all(movie[f][0x750:0x752] == bytes((47, 0)) for f in range(7161, 7237))
        assert room.grounded(movie[7236], 176) and carry.x16(movie[7236]) == 384
        assert room.grounded(movie[FIRST], 96) and (carry.x16(movie[FIRST]), movie[FIRST][0x57]) == (11193, CAP)
        assert tile(movie[7546], 768, 64)
        assert room.grounded(movie[7560], 32)
        assert room.world_eight(movie[7711]) and room.eight_one(movie[7933])
    return original, dict(e564_trace=trace, e122_trace=leading_trace, e564_movie=carry.digest(MOVIE),
                          e564_foot=room.position(FIRST, original[FIRST]), e122_foot=room.position(FIRST, e122[FIRST]),
                          baseline_lock=room.position(LOCK, original[LOCK]))


def raw_foot(f, ram, y):
    x = carry.x16(ram)//16
    if y == 32 and x < 756:
        return False
    if not room.grounded(ram, y):
        return False
    assert any(tile(ram, ((x+dx)//16)*16, y+32) for dx in (3, 12)), (f, x, y)
    assert not ram[0x433]
    return True


def first_roof(tape, begin=7545):
    return next((f for f in range(begin, LOCK+1) if raw_foot(f, tape[f], 32)), None)


def pace(old, tape, end=LOCK):
    return all(carry.x16(old[f]) == carry.x16(tape[f]) and tape[f][0x57] == CAP and room.ready(tape[f])
               for f in range(FIRST, end+1))


def point(f, ram):
    return dict(room.position(f, ram), y_fraction=ram[0x433], y_carry=ram[0x416], y_force=ram[0x709],
                down_force=ram[0x70a])


def batch(name, end, schedules, original, budget, play):
    room.OUT = OUT
    return room.batch(name, MOVIE, FIRST, end, schedules, original, budget, play)


def direct(old, play):
    recipes = {}
    for label, date, prep in (("early", 7524, ()), ("late", 7525, ()), ("prepared", 7525, ((7524, 7524, ".L......"),))):
        for held in range(4, 33):
            recipes[f"{label}-a{held}"] = ((date, held), prep)
    schedules = {name: carry.route(FIRST, LOCK, (jump,), prep) for name, (jump, prep) in recipes.items()}
    tapes, receipt = batch("stair", LOCK, schedules, old, 15000, play)
    qualified, sampled, feet = {}, {}, {}
    for name, branch in tapes.items():
        (date, _), _ = recipes[name]
        assert raw_foot(date-1, branch[date-1], 96) and not branch[date-1][0x0d] & A
        assert branch[date][0x1d] == 1 and branch[date][0x0d] & A
        f = first_roof(branch)
        full = pace(old, branch)
        intermediate = tuple((k, branch[k][0xce]) for k in range(date+1, f or LOCK)
                             if room.ready(branch[k]) and branch[k][0x1d] == 0 and branch[k][0xce] in (48, 64))
        sampled[name] = dict(roof=f, full_cap=full, intermediate=intermediate,
                             lock=branch[LOCK][0x6d6], x16=carry.x16(branch[LOCK]))
        if f and full and branch[LOCK][0x6d6] == 6:
            feet[name] = f
            if f < 7567:
                r = branch[f]
                qualified.setdefault((f, r[0x416], source.brake.movement(r)), name)
    ordered = [name for _, name in sorted(qualified.items(), key=lambda entry: (entry[0][0], entry[1]))]
    leading = []
    for i in (0, len(ordered)-1, len(ordered)//2):
        if ordered and ordered[i] not in leading:
            leading.append(ordered[i])
    report = dict(receipt=source.trimmed(receipt), full_cap_roofs=len(feet),
                  roof_dates=dict(sorted(Counter(feet.values()).items())),
                  eligible_rehop_origins=len(qualified),
                  firsts=[dict(case=name, foot=point(feet[name], tapes[name][feet[name]])) for name in leading])
    return schedules, recipes, tapes, sampled, leading, report


def rehop(old, recipes, old_rows, roots, play):
    plans, from_case = {}, {}
    for name in roots:
        basis = old_rows[name]
        direct_jump, prep = recipes[name]
        for date, held in product(range(7560, 7568), (2, 3, 4, 6, 8, 10, 12, 16)):
            prior = basis[date-1]
            if not raw_foot(date-1, prior, 32) or prior[0x0d] & A:
                continue
            tag = f"{name}-roof{date}-a{held}"
            plans[tag] = carry.route(FIRST, LOCK, (direct_jump, (date, held)), prep)
            from_case[tag] = (name, date)
    if not plans:
        return {}, {}, {}, dict(trials=0)
    rows, receipt = batch("rehop", LOCK, plans, old, 24000, play)
    observations, counts = {}, Counter()
    for name, tape in rows.items():
        source_case, date = from_case[name]
        assert all(tape[f] == old_rows[source_case][f] for f in range(FIRST, date))
        assert tape[date][0x1d] == 1 and tape[date][0x0d] & A
        reland = first_roof(tape, date+1)
        cap_lock = pace(old, tape) and tape[LOCK][0x6d6] == 6 and carry.camera(tape[LOCK]) == 770
        if cap_lock:
            counts["airborne" if reland is None else "grounded"] += 1
        observations[name] = dict(reland=reland, cap_lock=cap_lock, launch=date, air=tape[LOCK][0x1d] != 0,
                                  y=tape[LOCK][0xce], x16=carry.x16(tape[LOCK]))
    return plans, rows, observations, dict(receipt=source.trimmed(receipt), cap_lock=dict(counts))


def lock_key(ram):
    return (*room.motion(ram), ram[0xb5], ram[0x700], ram[0x703], ram[0x783],
            ram[0x709], ram[0x70a], ram[0x0d], ram[0x490], ram[0x785])


def release_score(rows):
    departure = next((f for f in range(7616, 7650)
                      if room.grounded(rows[f-1], 32) and rows[f][0x1d] == 2 and rows[f][0xce] == 32), None)
    right = next((f for f in range(7640, 7680)
                  if room.grounded(rows[f], 128) and carry.x16(rows[f]) >= 916*16), None)
    return dict(room.score(rows),
                departure=point(departure, rows[departure]) if departure else None,
                right_pipe=point(right, rows[right]) if right else None)


def finish(old, plans, rows, direct_outcomes, play):
    groups = {"direct": {}, "rehop-ground": {}, "rehop-air": {}}
    for name, tape in rows.items():
        r = tape[LOCK]
        if not (pace(old, tape) and r[0x6d6] == 6 and carry.camera(r) == 770
                and lock_key(r) != lock_key(old[LOCK])):
            continue
        stage = "direct" if name in direct_outcomes else ("rehop-air" if r[0x1d] else "rehop-ground")
        groups[stage].setdefault(lock_key(r), name)
    # Prefer distinct measured vertical preparations before adding more of one phase.
    selected, seen = [], set()
    ready = []
    for phases in groups.values():
        items = sorted(phases.items(), key=lambda e: (e[0][2], e[0][3], e[0][9], e[1]))
        if items:
            methods = [items[0], items[-1], *items[1:-1]] if len(items) > 1 else items
            ready.append(methods)
    for i in range(max(map(len, ready), default=0)):
        for cohort in ready:
            if i < len(cohort):
                state, candidate = cohort[i]
                if state not in seen:
                    selected.append(candidate)
                    seen.add(state)
        if len(selected) >= 8:
            break
    selected = selected[:8]
    if not selected:
        return {}, None, dict(locks={k: len(v) for k, v in groups.items()}, outcomes={})
    runs, receipt = batch("return", END, {name: plans[name] for name in selected}, old, 13000, play)
    for name, tape in runs.items():
        assert all(tape[f] == rows[name][f] for f in range(FIRST, LOCK+1))
    total = {name: dict(release_score(tape), lock=point(LOCK, tape[LOCK])) for name, tape in runs.items()}
    return runs, receipt, dict(receipt=source.trimmed(receipt), locks={k: len(v) for k, v in groups.items()}, outcomes=total)


def phase_match(old, plans, main, play):
    parent = "prepared-a32"
    original = main[parent]
    assert first_roof(original) == 7565 and original[LOCK][0x705] == 176
    assert (original[LOCK][0x416], old[LOCK][0x705]) == (64, 88)
    for f in range(7526, 7530):
        prior, now = original[f-1], original[f]
        assert prior[0x1d] == 1 and now[0x1d] == 1 and prior[0x33] == 2 and prior[0x45] == 1
        assert now[0x57] == CAP and (now[0x705]-prior[0x705]) % 256 == 456 % 256
    schedules = {}
    for held in (2, 3, 4):
        target = list(plans[parent])
        for f in range(7526, 7526+held):
            i = f-FIRST-1
            target[i] = "." + target[i][1:]
        schedules[f"a32-left-coast{held}"] = tuple(target)
    rows, receipt = batch("phase-match", END, schedules, old, 9700, play)
    outcomes = {}
    for name, tape in rows.items():
        assert all(tape[f] == original[f] for f in range(FIRST, 7526))
        assert pace(old, tape) and first_roof(tape) == 7565 and tape[LOCK][0x416] == 64
        count = int(name[-1])
        ram = tape[LOCK]
        assert (ram[0x705]-original[LOCK][0x705]) % 256 == count*56
        if count == 3:
            assert source.brake.movement(ram) == source.brake.movement(old[LOCK])
        outcomes[name] = dict(release_score(tape), lock=point(LOCK, ram))
    return rows, receipt, dict(receipt=source.trimmed(receipt), outcomes=outcomes)


def pin(rows, receipts, outcomes, play):
    if not rows:
        return None
    def order(name):
        r = outcomes[name]
        return (r["world_eight"] or 9999, r["playable_8_1"] or 9999,
                r["at_7710"]["x16"] if r["world_eight"] else 99999, name)
    chosen = min(rows, key=order)
    horizon = END if outcomes[chosen]["world_eight"] else LOCK
    room.OUT = OUT
    source.OUT = OUT
    chosen_movie = room.candidate(chosen, receipts[chosen])
    pinned, proof = source.pin(chosen_movie, "y96-roof", 7161, horizon, play)
    before, after = carry.fm2.read_movie(MOVIE)[3], carry.fm2.read_movie(chosen_movie)[3]
    assert before[:FIRST] == after[:FIRST] and before[LOCK:] == after[LOCK:]
    assert all(a[0::2] == b[0::2] for a, b in zip(before, after))
    assert all(pinned[f] == rows[chosen][f] for f in range(FIRST, horizon+1))
    assert pinned[7161][0x0e] == 3 and pinned[7161][0x6ff] == 0 and room.grounded(pinned[7236], 176)
    assert all(pinned[f][0x750:0x752] == bytes((47, 0)) for f in range(7161, 7237))
    saved = HERE / "candidates/y96-roof.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(chosen_movie, saved)
    assert carry.digest(saved) == proof["movie_sha256"]
    contact = first_roof(rows[chosen])
    return dict(case=chosen, movie=saved.relative_to(HERE).as_posix(), matches=horizon+1-FIRST,
                first_roof=point(contact, pinned[contact]) if contact else None,
                lock=point(LOCK, pinned[LOCK]), continuation=outcomes[chosen] if horizon == END else None, **proof)


def run(play, play_original):
    old, proof = controls()
    plans, recipes, main, direct_outcomes, early, direct_report = direct(old, play)
    hops, new, rehop_outcomes, rehop_report = rehop(old, recipes, main, early, play)
    rows, receipt, later = finish(old, plans | hops, main | new, direct_outcomes, play)
    matched_rows, match_receipt, matched = {}, None, None
    if rows and all(not q["world_eight"] for q in later["outcomes"].values()):
        matched_rows, match_receipt, matched = phase_match(old, plans, main, play)
    receipts = {name: receipt for name in rows} | {name: match_receipt for name in matched_rows}
    outcomes = later["outcomes"] | (matched["outcomes"] if matched else {})
    selected = pin(rows | matched_rows, receipts, outcomes, play) if play_original else None
    return dict(controls=proof, direct=direct_report, rehop=rehop_report, follow=later, pinned=selected,
                match=matched, outcomes=dict(direct=direct_outcomes, rehop=rehop_outcomes))


def write_rows(groups):
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(("stage", "case", "roof_date", "cap_at_lock", "x16_at_lock", "warp", "intermediate", "airborne", "y"))
    for name, a in groups["direct"].items():
        heights = " ".join(f"{f}/{y}" for f, y in a["intermediate"])
        w.writerow(("direct", name, a["roof"], a["full_cap"], a["x16"], a["lock"], heights, "", ""))
    for name, a in groups["rehop"].items():
        w.writerow(("rehop", name, a["reland"], a["cap_lock"], a["x16"], "", "", a["air"], a["y"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--pin", action="store_true")
    parser.add_argument("--csv", action="store_true")
    args = parser.parse_args()
    report = run(args.play, args.pin)
    trials = report.pop("outcomes")
    if args.csv:
        write_rows(trials)
    else:
        print(json.dumps(report, indent=2))
