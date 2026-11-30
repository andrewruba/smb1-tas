#!/usr/bin/env python3
"""Compare real short and delayed jumps from the earliest NES tall footing."""

import argparse
from collections import Counter
import csv
from itertools import product
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
E576 = HERE.parent / "E576-four-two-early-shore-tall-pipe"
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E581"
START, END, ROOM = 7112, 7156, 7240
MOVIE = E576 / "candidates/direct-tall-source.fm2"
RIGHT, LEFT, COAST = "R.....B.", ".L....B.", "......B."

sys.path.insert(0, str(E576))
from shore_roll import A, CAP, brake, carry, ceiling, exact, footing, gap, inventories, maturity, point, room, source, tile


def control():
    ref = carry.load(E576 / "evidence.json")["pinned"]
    rows, digest = carry.pin_samples(MOVIE, OUT.parent / "E576" / ref["archive"])
    assert (carry.digest(MOVIE), digest) == (ref["movie_sha256"], ref["trace_sha256"])
    assert all(carry.digest(source.GAME_DIR / p) == h for p, h in source.GAME_SOURCE.items())
    assert json.loads(json.dumps(point(START, rows[START]))) == ref["tall"]
    assert footing(rows[START], 64, 1248, 1280) and not rows[START][0x0d] & A
    assert (carry.x16(rows[START]), rows[START][0x57], gap(rows[START])) == (1236*16, 40, 132)
    assert tile(rows[7134], 1296, 144) and not tile(rows[7134], 1312, 144)
    assert json.loads(json.dumps(point(7161, rows[7161]))) == ref["latch"] and ref["intended_room"] == 7236
    assert (rows[7161][0x0e], rows[7161][0x6ff]) == (3, 0)
    return rows, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=digest,
                      tall=point(START, rows[START]), prior_brake=point(7159, rows[7159]))


def batch(label, plans, original, budget, play):
    room.OUT = OUT
    return room.batch(label, MOVIE, START, END, plans, original, budget, play)


def pipe_floor(ram):
    return (footing(ram, 128, 1344, 1376) and gap(ram) >= 132 and ram[0x490] == 255
            and not ram[0x785] and ram[0x750:0x752] == bytes((47, 0))
            and all(not 1312 <= x <= 1376 for _, _, x, _ in inventories(ram)))


def first_contact(rows, launch=None):
    renewed = None if not launch else next((f for f in range(launch+1, END+1)
                                           if footing(rows[f], 64, 1248, 1280)), None)
    brick = next((f for f in range(7128, 7146) if footing(rows[f], 112, 1296, 1312)), None)
    pipe = next((f for f in range(7150, 7155) if pipe_floor(rows[f])), None)
    stop = next((f for f in range(START+1, END+1) if rows[f][0x785]), None)
    exit_routine = next((f for f in range(START+1, END+1) if rows[f][0x0e] != 8), None)
    return dict(renewed=renewed, brick=brick, pipe=pipe, stop=stop, exit_routine=exit_routine,
                exit_engine=rows[exit_routine][0x0e] if exit_routine else None,
                x7150_ticks=carry.x16(rows[7150]), y7150=rows[7150][0xce], raw7150=rows[7150][0x57],
                clean_7150=carry.live(rows[7150]) and not rows[7150][0x785])


def first_jumps(old, play):
    dates = [(f, held) for f, held in product(range(7113, 7116), (*range(1, 5), *range(11, 14), *range(15, 19)))]
    dates += list(product(range(7116, 7121), (*range(1, 11), 12, 14, 18)))
    original_plans = {f"tall{f}-a{held}": ((f, held),) for f, held in dates}
    original_plans["run-off"] = ()
    plans = {case: carry.route(START, END, jumps) for case, jumps in original_plans.items()}
    rows, receipt = batch("tall-launch", plans, old, 14500, play)
    comparison, roots = {}, {}
    for name, tape in rows.items():
        jumps = original_plans[name]
        launch = jumps[0][0] if jumps else None
        if launch:
            assert tape[launch-1] == rows["run-off"][launch-1]
            if carry.live(tape[launch-1]):
                assert tape[launch][0x0d] & A
            accepted = footing(tape[launch-1], 64, 1248, 1280) and tape[launch][0x1d] == 1
        else:
            accepted = False
        info = first_contact(tape, launch if accepted else None)
        comparison[name] = dict(info, jump=accepted)
        for key, geometry in (("renewed", (64, 1248, 1280)), ("brick", (112, 1296, 1312))):
            first = info[key]
            if not first:
                continue
            ram = tape[first]
            if ram[0x785] or gap(ram) < 132 or ram[0x57] not in (39, 40):
                continue
            if carry.x16(ram)+CAP*(7160-first) < 1348*16:
                continue
            candidate_dates = tuple(f for f in range(first+1, first+4)
                                    if footing(tape[f-1], *geometry) and not tape[f-1][0x0d] & A)[:2]
            if candidate_dates:
                phase = key, first, carry.x16(ram), brake.movement(ram), candidate_dates
                roots.setdefault(phase, name)
    ordered = sorted(roots, key=lambda x: (x[1], -x[2], x[0], roots[x]))
    leaders = []
    for kind in ("renewed", "brick"):
        first = next((key for key in ordered if key[0] == kind), None)
        if first:
            leaders.append(first)
    leaders = (leaders+[key for key in ordered if key not in leaders])[:3]
    return rows, receipt, original_plans, comparison, [(key, roots[key]) for key in leaders]


def second_jumps(old, original_plans, parents, leaders, play):
    jumps, home = {}, {}
    for (kind, first, _, _, dates), parent in leaders:
        for f, held in product(dates, (1, 2, 3, 4, 6)):
            case = f"{parent}-{kind}{f}-a{held}"
            jumps[case] = original_plans[parent]+((f, held),)
            home[case] = parent
    if not jumps:
        return {}, None, {}, {}
    plans = {case: carry.route(START, END, hold) for case, hold in jumps.items()}
    rows, receipt = batch("second-support", plans, old, 9000, play)
    scores = {}
    for case, tape in rows.items():
        f, _ = jumps[case][-1]
        assert all(tape[k] == parents[home[case]][k] for k in range(START, f))
        assert tape[f-1][0x1d] == 0 and tape[f][0x0d] & A and tape[f][0x1d] == 1
        scores[case] = dict(first_contact(tape, f), jump=True)
    return rows, receipt, jumps, scores


def landing_variants(old, tapes, jumps, info, play):
    ordered = sorted((case for case, score in info.items() if score["pipe"] and score["pipe"] <= 7152),
                     key=lambda case: (info[case]["pipe"], -carry.x16(tapes[case][info[case]["pipe"]]), case))
    shapes = {}
    for case in ordered:
        tape, foot = tapes[case], info[case]["pipe"]
        if tape[foot][0x57] < 39 or carry.x16(tape[foot]) < ceiling(foot)-4:
            continue
        phase = foot, tuple((tape[f][0xce], tape[f][0x9f], tape[f][0x433]) for f in range(7147, foot))
        shapes.setdefault(phase, case)
    keepers = list(shapes.values())[:4]
    plans, origins = {}, {}
    for parent in keepers:
        for f, button in product(range(7147, 7152), (COAST, LEFT)):
            case = f"{parent}-f{f}-{'coast' if button == COAST else 'left'}"
            plans[case] = carry.route(START, END, jumps[parent], ((f, f, button),))
            origins[case] = parent, f
        for label, (left, right) in (("lr", (".L......", "R.......")), ("lr-b", (LEFT, RIGHT))):
            case = f"{parent}-{label}"
            plans[case] = carry.route(START, END, jumps[parent], ((7150, 7150, left), (7151, 7151, right)))
            origins[case] = parent, 7150
    if not plans:
        return {}, None, {}, keepers
    rows, receipt = batch("landing-input", plans, old, 10000, play)
    scores = {}
    for case, tape in rows.items():
        parent, first = origins[case]
        assert all(tape[k] == tapes[parent][k] for k in range(START, first))
        scores[case] = dict(first_contact(tape), jump=True)
    return rows, receipt, scores, keepers


def capped_phases(old, first, play):
    seed = first["tall7113-a2"]
    assert (carry.x16(seed[7151]), seed[7151][0x57], seed[7151][0x416]) == (21336, 40, 248)
    assert pipe_floor(seed[7151])
    candidates = tuple(range(7114, 7147))
    for f in candidates:
        before, ram = seed[f-1], seed[f]
        assert (before[0x1d], before[0x57], ram[0x57], ram[0x705]) == (1, CAP, CAP, (before[0x705]+228)%256)
        assert carry.x16(ram) - carry.x16(before) == CAP and gap(ram) == 132
    plans = {}
    for count, left in product(range(1, len(candidates)+1), (False, True)):
        release = ((candidates[-count], candidates[-1], COAST),)
        edits = release+((7147, 7147, LEFT),) if left else release
        plans[f"short-arc-coast{count}-left{int(left)}"] = carry.route(START, END, ((7113, 2),), edits)
    rows, receipt = batch("short-arc-force", plans, old, 10600, play)
    scores, phases = {}, set()
    for case, tape in rows.items():
        for f in range(7114, 7147):
            got, wanted = room.motion(tape[f]), room.motion(seed[f])
            assert got[:6] == wanted[:6] and got[7:] == wanted[7:]
            assert inventories(tape[f]) == inventories(seed[f])
        scores[case] = dict(first_contact(tape, 7113), jump=True)
        at = tape[7151]
        phases.add((carry.x16(at), at[0x57], at[0x705], scores[case]["pipe"]))
    return rows, receipt, scores, sorted(phases)


def summary(rows):
    return dict(source_feet=sorted(Counter(r["pipe"] for r in rows.values() if r["pipe"]).items()),
                return_feet=sorted(Counter(r["renewed"] for r in rows.values() if r["renewed"]).items()),
                brick_feet=sorted(Counter(r["brick"] for r in rows.values() if r["brick"]).items()),
                first_stops=sorted(Counter(r["stop"] for r in rows.values() if r["stop"]).items()),
                first_engine_changes=sorted((f, e, n) for (f, e), n in Counter(
                    (r["exit_routine"], r["exit_engine"]) for r in rows.values() if r["exit_routine"]).items()),
                accepted=sum(r["jump"] for r in rows.values()),
                max_live_x7150_ticks=max((r["x7150_ticks"] for r in rows.values() if r["clean_7150"]), default=None))


def model(old, info, rows):
    roots = {}
    for case, details in info.items():
        f = details["pipe"]
        if not f or f > 7152:
            continue
        tape = rows[case]
        if not all(pipe_floor(tape[d]) and gap(tape[d]) == 132 for d in range(f, f+3)):
            continue
        ram = tape[f]
        key = f, carry.x16(ram), brake.movement(ram)
        roots.setdefault(key, case)
    wins, proof = exact(old, roots, rows)
    best = max(wins) if wins else None
    return best, dict(proof, best=best and dict(case=best[1], **maturity.projection(best[3])))


def pin(best, tape, receipt, play):
    rank, name, f, recipe = best
    date = -rank[0]
    edits = [(d, brake.fm2(pad)) for d, pad in enumerate(recipe[1], f+1)]
    if date == 7160:
        edits.append((7161, "........"))
    movie = source.write_movie(room.candidate(name, receipt), edits, OUT / "short-arc-source.fm2")
    before, after = carry.fm2.read_movie(MOVIE)[3], carry.fm2.read_movie(movie)[3]
    assert before[:START] == after[:START] and before[7161:] == after[7161:]
    assert all(a[0::2] == b[0::2] for a, b in zip(before, after))
    source.OUT = OUT
    pinned, proof = source.pin(movie, "short-arc-source", START, ROOM, play)
    assert all(pinned[d] == tape[d] for d in range(START, f+1))
    assert (pinned[date][0x0e], pinned[date][0x6ff], carry.x16(pinned[date])) == (3, 0, rank[6])
    assert all(pinned[d][0x750:0x752] == bytes((47, 0)) for d in range(date, ROOM+1))
    intended = next(d for d in range(date+1, ROOM+1) if carry.live(pinned[d]) and carry.camera(pinned[d]) == 0)
    saved = HERE / "candidates" / "short-arc-source.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, saved)
    assert carry.digest(saved) == proof["movie_sha256"]
    return dict(case=name, movie=saved.relative_to(HERE).as_posix(), matched=f-START+1,
                feet=point(f, pinned[f]), before_down=point(7159, pinned[7159]),
                latch=point(date, pinned[date]), intended_room=intended, **proof)


def run(play):
    old, auth = control()
    first, receipt, jumps, initial, leaders = first_jumps(old, play)
    second, next_receipt, new_jumps, later = second_jumps(old, jumps, first, leaders, play)
    land, land_receipt, landing, shapes = landing_variants(old, first | second, jumps | new_jumps, initial | later, play)
    info, rows = initial | later | landing, first | second | land
    best, comparison = model(old, info, rows)
    report = dict(control=auth, first=dict(receipt=source.trimmed(receipt), outcomes=summary(initial)),
                  qualifying_returns=[dict(case=n, kind=k, foot=point(f, first[n][f]), launches=dates)
                                      for (k, f, _, _, dates), n in leaders], comparison=comparison)
    receipts = {n: receipt for n in first}
    if next_receipt:
        report["second"] = dict(receipt=source.trimmed(next_receipt), outcomes=summary(later))
        receipts.update({n: next_receipt for n in second})
    if land_receipt:
        report["landing"] = dict(receipt=source.trimmed(land_receipt), parents=shapes, outcomes=summary(landing))
        receipts.update({n: land_receipt for n in land})
    forces, force_receipt, force_scores, phases = capped_phases(old, first, play)
    force_best, force_model = model(old, force_scores, forces)
    report["short_arc_force"] = dict(receipt=source.trimmed(force_receipt), outcomes=summary(force_scores),
                                     phases=phases, comparison=force_model)
    best = max(leader for leader in (best, force_best) if leader is not None)
    rows.update(forces)
    info.update(force_scores)
    receipts.update({n: force_receipt for n in forces})
    case, f = best[1:3]
    if best[0] > comparison["reference"] or (best[0] == comparison["reference"]
                                             and rows[case][f][0x416] != old[f][0x416]):
        report["pinned"] = pin(best, rows[case], receipts[case], play)
    return report, info


def result_csv(rows):
    fields = ("case", "jump", "renewed", "brick", "pipe", "stop", "exit_routine", "exit_engine",
              "x7150_ticks", "y7150", "raw7150", "clean_7150")
    writer = csv.DictWriter(sys.stdout, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(dict(case=case, **row) for case, row in rows.items())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--csv", action="store_true")
    args = parser.parse_args()
    summary_data, result_rows = run(args.play)
    if args.csv:
        result_csv(result_rows)
    else:
        print(json.dumps(summary_data, indent=2))
