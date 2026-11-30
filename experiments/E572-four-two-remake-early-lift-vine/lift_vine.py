#!/usr/bin/env python3
"""Compare early stock NES lift takeoffs on the measured E311 source line."""

import argparse
from collections import Counter
import csv
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent
OUT = ROOT / "local/experiments/E572"
E311 = EXP / "E311-four-two-native-remake-start"
E559 = EXP / "E559-four-two-tall-rehop-source-phase"
E557 = EXP / "E557-four-two-wide-preentry-maturity"
MOVIE = E559 / "candidates/tall-rehop-source.fm2"
FIRST, RETURN, VINE_END, SOURCE_END, ROOM = 7003, 7038, 7085, 7155, 7240
A, CAP = 128, 40

sys.path.insert(0, str(EXP / "E560-four-two-earlier-room-continuation"))
import room
from room import carry, source
from audit import tile

spec = spec_from_file_location("e572_maturity", E557 / "maturity.py")
maturity = module_from_spec(spec)
spec.loader.exec_module(maturity)
brake = source.brake


def control():
    previous = carry.load(E311 / "evidence.json")
    base, trace = carry.pin_samples(E311 / "candidates/remake-from-r000.fm2", OUT.parent / "E311/fceux-transfer-001")
    assert trace == previous["transferred_trace_sha256"]
    e559 = carry.load(E559 / "evidence.json")["pinned"]
    known, known_sha = carry.pin_samples(MOVIE, OUT.parent / "E559/fceux-tall-rehop-source")
    assert (carry.digest(MOVIE), known_sha) == (e559["movie_sha256"], e559["trace_sha256"])
    earlier_file = OUT.parent / "E559/matched-7160-down.fm2"
    early, early_sha = carry.pin_samples(earlier_file, OUT.parent / "E559/fceux-matched-7160-down")
    assert early[7160][0x0e] == 3 and early[7160][0x6ff] == 1 and early[7162][0x750:0x752] == bytes((66, 8))
    assert known[7161][0x0e] == 3 and known[7161][0x6ff] == 0 and e559["room"] == 7236
    assert all(carry.digest(source.GAME_DIR / p) == h for p, h in source.GAME_SOURCE.items())
    a = carry.fm2.read_movie(E311 / "candidates/remake-from-r000.fm2")[3]
    b = carry.fm2.read_movie(MOVIE)[3]
    assert a[:7114] == b[:7114]
    assert (carry.x16(base[6992]), base[6992][0xce], base[6992][0x1d]) == (14976, 114, 0)
    assert (39, 940, 146) in source.actors(base[6992]) and base[6991][0x1d] != 0
    assert next(f for f in range(FIRST, RETURN) if source.vine(base[f])) == 7025
    assert carry.x16(base[7023])//16 + 8 < 1024 <= carry.x16(base[7024])//16 + 8
    assert tile(base[7024], 1024, 80) == 91
    old = {f: base[f] for f in range(FIRST, 7115)} | known
    proof = dict(e311_trace=trace, e559_trace=known_sha, early_e559_trace=early_sha, first_lift=source.observe(6992, base[6992]),
                 first_vine=source.observe(7025, base[7025]), shore=source.observe(7054, base[7054]))
    return old, known, proof


def gap(ram):
    return carry.x16(ram)//16 - carry.camera(ram)


def dry_shore(tape):
    return next((f for f, ram in tape.items() if f >= 7024 and source.ground(ram, 176)), None)


def at_pace(tape, parent, end):
    return all(carry.live(tape[f]) and tape[f][0x57] == CAP
               and carry.x16(tape[f]) == carry.x16(parent[f]) and gap(tape[f]) == 132
               for f in range(FIRST, end+1))


def inventories(ram):
    return tuple((i, ram[0x16+i], ram[0x6e+i]*256+ram[0x87+i], ram[0xcf+i])
                 for i in range(6) if ram[0x0f+i])


def batch(name, end, schedules, reference, ceiling, play):
    room.OUT = OUT
    return room.batch(name, MOVIE, FIRST, end, schedules, reference, ceiling, play)


def scan_lift(old, play):
    retained = room.pads(MOVIE)
    recipes = {f"j{f}-a{n}": (f, n) for f, n in product(range(7004, 7011), range(8, 19))}
    schedules = {}
    for name, (launch, held) in recipes.items():
        left = carry.route(FIRST, RETURN, ((launch, held),))
        schedules[name] = left + tuple(retained[f] for f in range(RETURN+1, VINE_END+1))
    tapes, receipt = batch("lift-jumps", VINE_END, schedules, old, 14000, play)
    outcomes, profiles = {}, {}
    for name, tape in tapes.items():
        launch, _ = recipes[name]
        assert tape[launch-1] == old[launch-1] and tape[launch-1][0x1d] == 0 and not tape[launch-1][0x0d] & A
        assert tape[launch][0x1d] == 1 and tape[launch][0x0d] & A
        vine = next((f for f, r in tape.items() if source.vine(r)), None)
        shore = dry_shore(tape)
        plant = next((f for f, r in tape.items() if source.source_plant(r)), None)
        cap_shore = bool(shore and at_pace(tape, old, shore))
        result = dict(vine=vine, shore=shore, plant=plant, cap_shore=cap_shore)
        outcomes[name] = result
        if vine and cap_shore and plant is None and at_pace(tape, old, 7072):
            profiles.setdefault((vine, shore, inventories(tape[7072])), name)
    choices = [name for _, name in sorted(profiles.items(), key=lambda x: (x[0][:2], x[1]))[:4]]
    result = dict(receipt=source.trimmed(receipt), vine_contacts=sum(bool(a["vine"]) for a in outcomes.values()),
                  paced_plant_free_candidates=len(profiles),
                  earliest_cap_vine=min((a["vine"] for a in outcomes.values() if a["vine"] and a["cap_shore"]), default=None),
                  by_contact=dict(sorted(Counter(a["vine"] for a in outcomes.values() if a["vine"]).items())),
                  leading={name: outcomes[name] for name in choices})
    return tapes, schedules, choices, result, outcomes


def continue_lift(old, tapes, plans, leaders, play):
    take = {name: plans[name] for name in leaders}
    best = leaders[0]
    sample = tapes[best]
    valid = next((f for f in range(int(best[1:5])+1, RETURN-2)
                  if all(sample[k][0x1d] == 1 and sample[k][0x57] == CAP and sample[k][0x33] == 1
                         for k in range(f-1, f+3))), None)
    if valid is not None:
        for n in (1, 2, 3):
            route = list(plans[best])
            for f in range(valid, valid+n):
                i = f-FIRST-1
                route[i] = "."+route[i][1:]
            take[f"{best}-coast{n}"] = tuple(route)
    rows, receipt = batch("source", SOURCE_END, take, old, 9000, play)
    terminal, proof = {}, {}
    for name, tape in rows.items():
        if name in leaders:
            assert all(tape[f] == tapes[name][f] for f in range(FIRST, VINE_END+1))
        else:
            assert all(tape[f] == sample[f] for f in range(FIRST, valid))
            assert all(carry.x16(tape[f]) == carry.x16(sample[f]) and tape[f][0xce] == sample[f][0xce]
                       and inventories(tape[f]) == inventories(sample[f]) for f in range(FIRST, VINE_END+1))
        foot = next((f for f in range(7150, 7154) if source.ground(tape[f], 128)
                     and tape[f][0x490] == 255 and not tape[f][0x785] and gap(tape[f]) == 132
                     and tape[f][0x750:0x752] == bytes((47, 0))
                     and all(not 1312 <= x <= 1370 for _, _, x, _ in inventories(tape[f]))), None)
        proof[name] = dict(first_vine=next(f for f, r in tape.items() if source.vine(r)),
                           shore=dry_shore(tape), source=source.observe(foot, tape[foot]) if foot else None,
                           matching_actors_on_7155=inventories(tape[7155]) == inventories(old[7155]))
        if foot:
            terminal[name] = foot
    return rows, receipt, terminal, dict(receipt=source.trimmed(receipt), coast_first=valid, cases=proof)


def model(terminal, rows, known):
    maturity.START, maturity.EARLY, maturity.LAST = 7151, 7160, 7161
    reference = maturity.reference_score(known)
    recorded, choices, seen, moves = {}, [], set(), 0
    for name, f in terminal.items():
        tape = rows[name]
        key = f, carry.x16(tape[f]), brake.movement(tape[f])
        if key in seen:
            continue
        seen.add(key)
        for k in (f+1, f+2):
            prior, after = tape[k-1], tape[k]
            m = brake.step(brake.movement(prior), *brake.input_class(after[0x6fc], True, True))
            assert m == brake.movement(after) and carry.x16(after) == carry.x16(prior)+m[0]
            assert gap(after) == 132 and source.ground(after, 128)
        maturity.START = f
        result, detail = maturity.scan(tape, 1216)
        moves += detail["moves"]
        assert moves <= 1_000_000
        if result:
            choices.extend((recipe[0], name, f, recipe) for recipe in result.values())
        recorded[name] = {date: maturity.projection(recipe) for date, recipe in result.items()}
    return choices, dict(reference=reference, checks=moves, distinct_floors=len(seen), outcomes=recorded)


def pin(rows, receipt, selected, play):
    rank, name, start, recipe = selected
    room.OUT = OUT
    source.OUT = OUT
    f = -rank[0]
    assert f <= 7161
    candidate = room.candidate(name, receipt)
    edits = [(g, brake.fm2(pad)) for g, pad in enumerate(recipe[1], start+1)]
    if f == 7160:
        edits.append((7161, "........"))
    movie = source.write_movie(candidate, edits, OUT / "earlier-lift-source.fm2")
    verified, proof = source.pin(movie, "earlier-lift-source", FIRST, ROOM, play)
    assert all(verified[g] == rows[name][g] for g in range(FIRST, start+1))
    actual = verified[f]
    assert (actual[0x0e], actual[0x6ff], carry.x16(actual), actual[0x57]) == (3, 0, rank[6], -rank[7])
    assert all(verified[g][0x750:0x752] == bytes((47, 0)) for g in range(f, ROOM+1))
    assert all(carry.camera(verified[g]) == carry.camera(actual) for g in range(f, f+49))
    enters = next(g for g in range(f+1, ROOM+1) if carry.live(verified[g]) and carry.camera(verified[g]) == 0)
    saved = HERE / "candidates/earlier-lift-source.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, saved)
    assert carry.digest(saved) == proof["movie_sha256"]
    bump = next(g for g, r in verified.items() if source.vine(r))
    shore = dry_shore(verified)
    result = dict(case=name, movie=saved.relative_to(HERE).as_posix(), trace_match=start-FIRST+1,
                  vine=source.observe(bump, verified[bump]), first_shore=source.observe(shore, verified[shore]),
                  matched_room=enters, source=source.observe(f, actual), **proof)
    if f == 7161 and carry.x16(verified[7160]) >= 1348*16:
        early_movie = source.write_movie(movie, ((7160, carry.DOWN), (7161, "........")),
                                         OUT / "earlier-lift-7160-down.fm2")
        early, early_proof = source.pin(early_movie, "earlier-lift-7160-down", 7158, ROOM, play)
        assert early[7158] == verified[7158] and early[7159] == verified[7159]
        bad = next((g for g in range(7160, ROOM+1) if early[g][0x750:0x752] != bytes((47, 0))), None)
        result["early_down"] = dict(latch=source.observe(7160, early[7160]), first_wrong_destination=bad,
                                    wrong=source.observe(bad, early[bad]) if bad else None, **early_proof)
    return result


def run(play, pin_checked):
    old, known, controls = control()
    tapes, plans, leaders, lift, outcomes = scan_lift(old, play)
    report = dict(control=controls, lift=lift, outcomes=outcomes)
    if leaders:
        reached, receipt, terminal, follow = continue_lift(old, tapes, plans, leaders, play)
        report["follow"] = follow
        winners, exact = model(terminal, reached, known)
        report["exact"] = exact
        if pin_checked and winners:
            best = max(winners, key=lambda w: (w[0], -follow["cases"][w[1]]["first_vine"], w[1]))
            facts = follow["cases"][best[1]]
            if best[0] > tuple(exact["reference"]) or facts["first_vine"] < 7025 or facts["shore"] < 7054 or not facts["matching_actors_on_7155"]:
                report["pinned"] = pin(reached, receipt, best, play)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--pin", action="store_true")
    parser.add_argument("--csv", action="store_true")
    args = parser.parse_args()
    report = run(args.play, args.pin)
    outcomes = report.pop("outcomes")
    if args.csv:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(("case", "vine", "shore", "source_plant", "cap_shore"))
        for name, outcome in outcomes.items():
            writer.writerow((name, outcome["vine"], outcome["shore"], outcome["plant"], outcome["cap_shore"]))
    else:
        print(json.dumps(report, indent=2))
