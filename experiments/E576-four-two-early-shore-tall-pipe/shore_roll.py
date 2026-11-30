#!/usr/bin/env python3
"""Compare actual early shore, pipe roll, and tall lift-free NES jump roots."""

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
OUT = ROOT / "local/experiments/E576"
E572 = EXP / "E572-four-two-remake-early-lift-vine"
MOVIE = E572 / "candidates/earlier-lift-source.fm2"
FIRST, NEAR_END, TALL_END, END, ROOM = 7052, 7090, 7116, 7156, 7240
A, CAP, GAP = 128, 40, 132

sys.path.insert(0, str(E572))
from lift_vine import brake, carry, gap, inventories, maturity, room, source, tile


def control():
    ref = carry.load(E572 / "evidence.json")["pinned"]
    old, sha = carry.pin_samples(MOVIE, OUT.parent / "E572" / ref["archive"])
    assert (carry.digest(MOVIE), sha) == (ref["movie_sha256"], ref["trace_sha256"])
    early = OUT.parent / "E572" / "earlier-lift-7160-down.fm2"
    compare, earlier_sha = carry.pin_samples(early, OUT.parent / "E572" / ref["early_down"]["archive"])
    assert earlier_sha == ref["early_down"]["trace_sha256"]
    assert compare[7160][0x6ff] == 1 and compare[7162][0x750:0x752] == bytes((66, 8))
    assert old[7161][0x6ff] == 0 and old[7161][0x0e] == 3 and ref["matched_room"] == 7236
    assert all(carry.digest(source.GAME_DIR / p) == h for p, h in source.GAME_SOURCE.items())
    assert source.ground(old[FIRST], 176) and not source.ground(old[FIRST-1], 176)
    assert carry.x16(old[FIRST]) == 1086*16
    for f, x, y, early_date in ((7073, 1152, 160, 7074), (7111, 1248, 96, 7112), (7149, 1344, 160, 7151)):
        assert tile(old[f], x, y) != 0 and tile(old[f], x-16, y) == 0
        assert ceiling(early_date-1)//16 + 12 < x <= ceiling(early_date)//16 + 12
    return old, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=sha, early_down_trace=earlier_sha,
                     shore=point(FIRST, old[FIRST]), baseline_tall=point(7114, old[7114]),
                     baseline_source=point(7151, old[7151]))


def ceiling(f):
    return 1086*16 + CAP*(f-FIRST)


def pace(tape, start=FIRST, end=None):
    return all(carry.live(ram) and ram[0x57] == CAP and carry.x16(ram) == ceiling(f) and gap(ram) == GAP
               for f, ram in tape.items() if start <= f <= (end if end else max(tape)))


def point(f, ram):
    return dict(source.observe(f, ram), y_carry=ram[0x416], y_fraction=ram[0x433],
                y_force=ram[0x709], down_force=ram[0x70a])


def footing(ram, y, left, right):
    x = carry.x16(ram)//16
    if not (source.ground(ram, y) and any(left <= x+dx < right for dx in (3, 12))):
        return False
    assert not ram[0x9f] and not ram[0x433]
    assert any(left <= x+dx < right and tile(ram, (x+dx)//16*16, y+32) for dx in (3, 12))
    return True


def patchable(ram):
    return not ram[0x0d] & A and carry.live(ram)


def batch(name, end, schedules, old, budget, play):
    room.OUT = OUT
    return room.batch(name, MOVIE, FIRST, end, schedules, old, budget, play)


def routes(plans, end):
    return {name: carry.route(FIRST, end, jumps) for name, jumps in plans.items()}


def near(old, play):
    plans = {f"near{f}-a{held}": ((f, held),)
             for f, held in product(range(7053, 7063), (5, 6, 7, 8, 9, 10, 12, 14, 16, 18, 20))}
    branches, receipt = batch("near", NEAR_END, routes(plans, NEAR_END), old, 12000, play)
    roots, table = {}, {}
    for name, tape in branches.items():
        ((f, held),) = plans[name]
        assert all(tape[d] == old[d] for d in range(FIRST, f))
        assert source.ground(tape[f-1], 176) and patchable(tape[f-1]) and tape[f][0x0d] & A
        dates = tuple(f for f in range(7074, 7089) if footing(tape[f], 128, 1152, 1184))
        capped = bool(dates and pace(tape, end=dates[0]))
        launches = tuple(f for f in range(7075, 7089)
                         if footing(tape[f-1], 128, 1152, 1184) and patchable(tape[f-1]) and pace(tape, end=f-1))
        table[name] = dict(first_near=dates[0] if dates else None, cap_near=capped, launch_dates=launches)
        if capped and launches:
            roots.setdefault((dates[0], launches), name)
    selected = []
    for first, launches in sorted(roots)[:2]:
        dates = list(dict.fromkeys(launches[:5]+launches[-2:]))
        selected.append((roots[first, launches], dates))
    proof = dict(receipt=source.trimmed(receipt), distinct=len(roots),
                 first_feet=dict(sorted(Counter(a["first_near"] for a in table.values() if a["cap_near"]).items())),
                 selected=selected)
    return plans, branches, selected, proof, table


def tall(old, near_plans, near_rows, founders, play):
    plans, source_case = {}, {}
    for family, dates in founders:
        for f, held in product(dates, range(17, 31)):
            name = f"{family}-tall{f}-a{held}"
            plans[name] = near_plans[family] + ((f, held),)
            source_case[name] = family
    rows, receipt = batch("tall", TALL_END, routes(plans, TALL_END), old, 21000, play)
    phases, table = {}, {}
    for name, tape in rows.items():
        f, _ = plans[name][-1]
        inherited = near_rows[source_case[name]]
        assert all(tape[k] == inherited[k] for k in range(FIRST, f))
        assert footing(tape[f-1], 128, 1152, 1184) and patchable(tape[f-1]) and tape[f][0x0d] & A
        first = next((k for k in range(7112, TALL_END+1) if footing(tape[k], 64, 1248, 1280)), None)
        raw_cap = bool(first and pace(tape, end=first))
        middle = sum(source.ground(tape[k], 112) for k in range(f+1, min(first or TALL_END, TALL_END)+1))
        # The inherited fast route's source Piranha is suppressed, while the tall plant is retained.
        table[name] = dict(tall=first, capped=raw_cap, intermediate_rows=middle)
        if raw_cap and first <= 7114:
            dates = tuple(k for k in range(first+1, TALL_END+1) if footing(tape[k-1], 64, 1248, 1280)
                          and patchable(tape[k-1]) and pace(tape, end=k-1))
            if dates:
                key = (first, dates, brake.movement(tape[dates[0]-1]))
                phases.setdefault(key, name)
    leaders = sorted(phases.items(), key=lambda q: (q[0][0], q[1]))[:3]
    selected = [(name, first, dates[:2]) for (first, dates, _), name in leaders]
    return plans, rows, receipt, selected, dict(receipt=source.trimmed(receipt), distinct_roof_roots=len(phases),
        cap_feet=dict(sorted(Counter(a["tall"] for a in table.values() if a["capped"]).items())),
        keepers=[dict(case=name, foot=point(first, rows[name][first]), launches=dates) for name, first, dates in selected]), table


def source_foot(tape):
    return next((k for k in range(7150, 7155) if footing(tape[k], 128, 1344, 1376)
                 and gap(tape[k]) == GAP and tape[k][0x490] == 255 and not tape[k][0x785]
                 and tape[k][0x750:0x752] == bytes((47, 0))
                 and all(not 1312 <= x <= 1376 for _, _, x, _ in inventories(tape[k]))
                 and carry.x16(tape[k]) >= ceiling(k)-2 and tape[k][0x57] >= 39), None)


def source_attempts(old, plans, bases, roof_roots, play):
    solutions, origins = {}, {}
    for stem, first, launches in roof_roots:
        for f, held, prepared in product(launches, (*range(5, 11), 14), (False, True)):
            name = f"{stem}-hop{f}-a{held}-p{int(prepared)}"
            edits = ((7150, 7150, ".L......"), (7151, 7151, "R.......")) if prepared else ()
            solutions[name] = carry.route(FIRST, END, plans[stem]+((f, held),), edits)
            origins[name] = (stem, first, f)
    rows, receipt = batch("source", END, solutions, old, 17000, play)
    table, floors = {}, {}
    max_7150 = max(carry.x16(tape[7150]) for tape in rows.values() if carry.live(tape[7150]))
    for name, tape in rows.items():
        parent, first, f = origins[name]
        assert all(tape[k] == bases[parent][k] for k in range(FIRST, f))
        assert footing(tape[f-1], 64, 1248, 1280) and tape[f][0x0d] & A
        landing = source_foot(tape)
        table[name] = dict(source=landing, x16=carry.x16(tape[landing]) if landing else None, tall=first,
                           live_7150=carry.live(tape[7150]))
        if landing:
            key = landing, carry.x16(tape[landing]), brake.movement(tape[landing])
            prior = floors.get(key)
            if prior is None or first < table[prior]["tall"]:
                floors[key] = name
    proof = dict(receipt=source.trimmed(receipt), source_feet=dict(sorted(Counter(a["source"] for a in table.values()
                                                   if a["source"]).items())),
                 max_7150_x16=max_7150)
    return rows, receipt, floors, proof, table


def exact(old, faces, source_rows):
    maturity.START, maturity.EARLY, maturity.LAST = 7151, 7160, 7161
    baseline = maturity.reference_score(old)
    choices, report, count = [], {}, 0
    for (f, _, _), name in faces.items():
        tape = source_rows[name]
        maturity.START = f
        for k in (f+1, f+2):
            before, ram = tape[k-1], tape[k]
            m = brake.step(brake.movement(before), *brake.input_class(ram[0x6fc], True, True))
            assert m == brake.movement(ram) and carry.x16(ram) == carry.x16(before)+m[0]
            assert gap(ram) == GAP and source.ground(ram, 128)
        winners, proof = maturity.scan(tape)
        count += proof["moves"]
        assert count <= 1_000_000
        choices.extend((winner[0], name, f, winner) for winner in winners.values())
        report[name] = {f: maturity.projection(w) for f, w in winners.items()}
    return choices, dict(checks=count, reference=baseline, phases=len(faces), completed=report)


def matched_delay(old, roof, base, plans, prototype, prior, play):
    rank, label, _, _ = prototype
    earlier, first, _ = roof
    assert first == 7112
    root, tail = label.split("-hop")
    date, held, pads = tail.split("-")
    date, held = int(date), int(held[1:])
    assert date == 7115 and pads == "p1"
    expected = base[earlier][date-1]
    reference = base[root][date-1]
    assert footing(expected, 64, 1248, 1280) and patchable(expected)
    assert carry.x16(expected) == carry.x16(reference) and brake.movement(expected) == brake.movement(reference)
    changes = ((7150, 7150, ".L......"), (7151, 7151, "R......."))
    name = "combined-7112-foot-7115-hop"
    schedule = carry.route(FIRST, END, plans[earlier]+((date, held),), changes)
    rows, receipt = batch("matched-delay", END, {name: schedule}, old, 7400, play)
    tape = rows[name]
    assert all(tape[f] == base[earlier][f] for f in range(FIRST, date))
    foot = source_foot(tape)
    assert foot == source_foot(prior[label])
    assert all(room.motion(tape[f]) == room.motion(prior[label][f]) and
               inventories(tape[f]) == inventories(prior[label][f]) for f in range(date, END+1))
    root_key = foot, carry.x16(tape[foot]), brake.movement(tape[foot])
    recipes, report = exact(old, {root_key: name}, rows)
    assert max(p[0] for p in recipes) == rank
    return recipes, rows, receipt, dict(section=source.trimmed(receipt), model=report,
                                        earliest=point(first, tape[first]), next_hop=date,
                                        match=label, source=point(foot, tape[foot]))


def retain(movie, name, matches, play):
    source.OUT = OUT
    pinned, proof = source.pin(movie, name, FIRST, max(matches), play)
    assert all(pinned[f] == ram for f, ram in matches.items())
    before, after = carry.fm2.read_movie(MOVIE)[3], carry.fm2.read_movie(movie)[3]
    assert before[:FIRST] == after[:FIRST]
    assert all(a[0::2] == b[0::2] for a, b in zip(before, after))
    saved = HERE / "candidates" / f"{name}.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, saved)
    assert carry.digest(saved) == proof["movie_sha256"]
    return pinned, dict(movie=saved.relative_to(HERE).as_posix(), matched=len(matches), **proof)


def pin(best, rows, receipt, play):
    rank, label, start, recipe = best
    room.OUT = OUT
    native = room.candidate(label, receipt)
    edits = [(f, brake.fm2(pad)) for f, pad in enumerate(recipe[1], start+1)]
    date = -rank[0]
    if date == 7160:
        edits.append((7161, "........"))
    movie = source.write_movie(native, edits, OUT / "direct-tall-source.fm2")
    before, after = carry.fm2.read_movie(MOVIE)[3], carry.fm2.read_movie(movie)[3]
    assert before[:FIRST] == after[:FIRST] and before[7161:] == after[7161:]
    assert all(a[0::2] == b[0::2] for a, b in zip(before, after))
    known = {f: ram for f, ram in rows[label].items() if f <= start}
    source.OUT = OUT
    pinned, proof = source.pin(movie, "direct-tall-source", FIRST, ROOM, play)
    assert all(pinned[f] == ram for f, ram in known.items())
    r = pinned[date]
    assert (r[0x0e], r[0x6ff], carry.x16(r), r[0x57]) == (3, 0, rank[6], -rank[7])
    assert all(pinned[f][0x750:0x752] == bytes((47, 0)) for f in range(date, ROOM+1))
    settled = next(f for f in range(date+1, ROOM+1) if carry.live(pinned[f]) and carry.camera(pinned[f]) == 0)
    target = HERE / "candidates/direct-tall-source.fm2"
    if play and not target.exists():
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, target)
    assert carry.digest(target) == proof["movie_sha256"]
    first = next(f for f in range(7112, TALL_END+1) if footing(pinned[f], 64, 1248, 1280))
    return dict(case=label, movie=target.relative_to(HERE).as_posix(), matched=len(known),
                tall=point(first, pinned[first]), latch=point(date, pinned[date]), intended_room=settled, **proof)


def run(play, replay):
    old, auth = control()
    near_plans, near_rows, founders, near_proof, near_table = near(old, play)
    plans, tall_rows, tall_receipt, roof_roots, tall_proof, tall_table = tall(old, near_plans, near_rows, founders, play)
    summary = dict(control=auth, near=near_proof, tall=tall_proof)
    table = dict(near=near_table, tall=tall_table)
    if roof_roots:
        reached, source_receipt, floors, follow, source_table = source_attempts(old, plans, tall_rows, roof_roots, play)
        winners, model = exact(old, floors, reached)
        summary.update(source=follow, exact=model)
        table["source"] = source_table
        eligible = [r for r in winners if r[0] > model["reference"] or source_table[r[1]]["tall"] < 7114]
        chosen = None
        if eligible and roof_roots[0][1] == 7112 and not any(source_table[r[1]]["tall"] == 7112 for r in eligible):
            best = max(eligible, key=lambda r: (r[0], -source_table[r[1]]["tall"], r[1]))
            if "-hop7115-" in best[1] and best[1].endswith("-p1"):
                picks, rows, receipt, matched = matched_delay(old, roof_roots[0], tall_rows, plans, best, reached, play)
                summary["matched"] = matched
                assert model["checks"] + matched["model"]["checks"] <= 1_000_000
                chosen = (max(picks, key=lambda v: v[0]), rows, receipt)
        if chosen is None and eligible:
            best = max(eligible, key=lambda r: (r[0], -source_table[r[1]]["tall"], r[1]))
            chosen = best, reached, source_receipt
        if replay and chosen:
            summary["pinned"] = pin(*chosen, play)
        elif replay and roof_roots[0][1] < 7114:
            room.OUT = OUT
            label, first, _ = roof_roots[0]
            movie = room.candidate(label, tall_receipt)
            pinned, proof = retain(movie, "early-tall-support", tall_rows[label], play)
            summary["pinned"] = dict(tall=point(first, pinned[first]), **proof)
    return summary, table


def write_rows(table):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("stage", "case", "first_support", "cap", "intermediate_rows", "source_x16", "tall_date"))
    for name, row in table["near"].items():
        writer.writerow(("near", name, row["first_near"], row["cap_near"], "", "", ""))
    for name, row in table["tall"].items():
        writer.writerow(("tall", name, row["tall"], row["capped"], row["intermediate_rows"], "", ""))
    for name, row in table.get("source", {}).items():
        writer.writerow(("source", name, row["source"], "", "", row["x16"], row["tall"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--pin", action="store_true")
    parser.add_argument("--csv", action="store_true")
    args = parser.parse_args()
    summary, table = run(args.play, args.pin)
    if args.csv:
        write_rows(table)
    else:
        print(json.dumps(summary, indent=2))
