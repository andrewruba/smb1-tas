#!/usr/bin/env python3
"""Compare earlier grounded NES jumps on the verified gap-133 source line."""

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
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E596"
E559 = EXP / "E559-four-two-tall-rehop-source-phase"
E286 = EXP / "E286-four-two-airborne-clip-recovery"
E557 = EXP / "E557-four-two-wide-preentry-maturity"
E435 = EXP / "E435-four-two-wider-source-latch"
MOVIE = OUT.parent / "E559/wide-native-start.fm2"
START, SHORE_LIMIT, NEAR_END, TALL_END, SOURCE_END, ROOM = 7004, 7056, 7088, 7116, 7156, 7240
CAP, GAP, PIXEL = 40, 133, 16

sys.path.insert(0, str(EXP / "E576-four-two-early-shore-tall-pipe"))
from shore_roll import brake, carry, footing, gap, inventories, point, room, source, tile


def descent_audit(rows):
    date = 7161
    frames = list(range(date, date+5))
    assert [(carry.camera(rows[f]), rows[f][0x6ff], rows[f][0x6de]) for f in frames] == [
        (1215+i, 1, 48-i) for i in range(5)]
    assert all(rows[f][0x747] == rows[f][0x723] == rows[f][0x785] == rows[f][0x3a1] == 0 for f in frames)
    assert all(rows[f][0x750:0x752] == bytes((47, 0)) for f in frames[:3])
    assert all(rows[f][0x750:0x752] == bytes((66, 8)) for f in frames[3:])
    first_wrong = next(f for f in frames if rows[f][0x750:0x752] != bytes((47, 0)))
    maximum_hold = 15  # The stock 16-update side timer decrements before the next pipe update.
    allowance = rows[date][0x6de] - (1216-carry.camera(rows[date]))
    return dict(latch=point(date, rows[date]), first_wrong=point(first_wrong, rows[first_wrong]),
                camera_ceiling_hold=allowance, maximum_ordinary_hold=maximum_hold)


def controls(play):
    quoted = carry.load(E559 / "evidence.json")["controls"]["wide_transfer"]
    check, check_sha = carry.pin_samples(MOVIE, OUT.parent / "E559/fceux-wide-native-start")
    assert (carry.digest(MOVIE), check_sha) == (quoted["movie_sha256"], quoted["trace_sha256"])
    donor = E286 / "candidates/wider-shelf-force.fm2"
    bad, earlier_sha = carry.pin_samples(donor, OUT.parent / "E288/wide")
    assert earlier_sha == carry.load(E559 / "evidence.json")["controls"]["original_wide_trace_sha256"]
    assert all(carry.digest(source.GAME_DIR / p) == h for p, h in source.GAME_SOURCE.items())
    OUT.mkdir(parents=True, exist_ok=True)
    source.OUT = OUT
    old, proof = source.pin(MOVIE, "wide-control", START, ROOM, play)
    assert all(old[f] == value for f, value in check.items())
    assert all(room.motion(old[f]) == room.motion(bad[f]) for f in range(START, 7152))
    assert all(gap(old[f]) == GAP and old[f][0x57] == CAP for f in range(START, 7152))
    lift = next(y for _, tag, x, y in inventories(old[START]) if tag == 0x27 and x == 940)
    assert old[START][0x1d] == 0 and old[START][0xce] == lift-32
    assert not footing(old[7053], 176, 1072, 1152) and footing(old[7054], 176, 1072, 1152)
    assert not footing(old[7113], 64, 1248, 1280) and footing(old[7114], 64, 1248, 1280)
    assert (old[7161][0x0e], old[7161][0x6ff], carry.camera(old[7161])) == (3, 0, 1215)
    assert all(old[f][0x750:0x752] == bytes((47, 0)) for f in range(7161, ROOM+1))
    assert carry.live(old[7236]) and carry.camera(old[7236]) == 0
    return old, dict(transfer=quoted, control=proof, earlier_wide_trace=earlier_sha,
                     lift=point(START,old[START]), original_shore=point(7054,old[7054]),
                     original_tall=point(7114,old[7114]), original_source=point(7151,old[7151]),
                     positive_scroll=descent_audit(bad))


def paced(tape, old, end):
    return all(carry.live(tape[f]) and carry.x16(tape[f]) == carry.x16(old[f])
               and tape[f][0x57] == CAP and gap(tape[f]) == GAP
               for f in range(START, end+1))


def startable(ram, y, left, right):
    return footing(ram, y, left, right) and not ram[0x0d] & 128


def run_batch(label, old, recipes, end, budget, play):
    room.OUT = OUT
    return room.batch(label, MOVIE, START, end, recipes, old, budget, play)


def schedule(pads, end, plan, edits=()):
    lift, *jumps = plan
    if lift:
        return carry.route(START, end, [lift, *jumps], edits)
    return tuple(pads[f] for f in range(START+1, 7055))+carry.route(7054, end, jumps, edits)


def lift_variant(old, pads, play):
    plans = {f"lift{f}-a{held}": ((f, held),) for f, held in product(range(7007, 7012), range(8, 14))}
    rows, receipt = run_batch("earlier-lift", old, {n: schedule(pads, SHORE_LIMIT, p) for n, p in plans.items()},
                              SHORE_LIMIT, 9000, play)
    results = {}
    for case, tape in rows.items():
        f, _ = plans[case][0]
        assert tape[f-1] == old[f-1] and tape[f-1][0x1d] == 0 and tape[f][0x0d] & 128
        shore = next((d for d in range(7024, SHORE_LIMIT+1) if source.ground(tape[d], 176)), None)
        vine = next((d for d, ram in tape.items() if source.vine(ram)), None)
        cap = paced(tape, old, SHORE_LIMIT)
        results[case] = dict(shore=shore, vine=vine, capped=cap)
    early = [n for n, row in results.items() if row["shore"] and row["shore"] < 7054 and row["vine"] and row["capped"]]
    if not early:
        chosen = None
    else:
        chosen = min(early, key=lambda n: (results[n]["shore"], results[n]["vine"], n))
    return (plans[chosen] if chosen else (None,), rows[chosen] if chosen else old,
            results[chosen]["shore"] if chosen else 7054,
            dict(receipt=source.trimmed(receipt), chosen=chosen,
                 cap_shores=sorted(Counter(r["shore"] for r in results.values() if r["shore"] and r["capped"] and r["vine"]).items())),
            results)


def near_pipes(old, pads, source_plan, beginning, shore, count, label, play):
    dates = tuple(f for f in range(shore+1, shore+count+1) if startable(beginning[f-1], 176, 1072, 1152))
    plans = {f"{label}{f}-a{held}": (*source_plan, (f, held))
             for f, held in product(dates, (8, 9, 10, 11, 12, 14))}
    rows, receipt = run_batch(label, old, {n: schedule(pads, NEAR_END, p) for n, p in plans.items()}, NEAR_END,11000,play)
    results, options = {}, {}
    for case, tape in rows.items():
        f, _ = plans[case][-1]
        assert all(tape[k] == beginning[k] for k in range(START, f))
        assert tape[f][0x0d] & 128 and tape[f][0x1d] == 1
        moment = next((d for d in range(7074, NEAR_END+1) if footing(tape[d], 128, 1152, 1184)), None)
        keeps_cap = moment and paced(tape, old, moment)
        next_dates = tuple(d for d in range(moment+1, NEAR_END+1)
                           if startable(tape[d-1], 128, 1152, 1184) and paced(tape, old, d-1))[:2] if keeps_cap else ()
        results[case] = dict(near=moment, cap=bool(keeps_cap), next_dates=next_dates)
        if next_dates:
            options.setdefault((moment,next_dates), case)
    retained = [(options[key], key[1]) for key in sorted(options)]
    return rows, receipt, plans, results, retained


def tall_pipes(old, pads, near_plans, before, roots, play):
    plans, origins = {}, {}
    for origin, dates in roots:
        for f, held in product(dates, range(25, 32)):
            label = f"{origin}-t{f}-a{held}"
            plans[label] = (*near_plans[origin], (f, held))
            origins[label] = origin
    rows, receipt = run_batch("direct-tall", old, {n: schedule(pads,TALL_END,p) for n,p in plans.items()}, TALL_END, 12000, play)
    results, earliest = {}, {}
    for label, tape in rows.items():
        f, _ = plans[label][-1]
        assert all(tape[d] == before[origins[label]][d] for d in range(START, f))
        assert startable(tape[f-1], 128, 1152, 1184) and tape[f][0x0d] & 128
        first = next((d for d in range(7112, TALL_END+1) if footing(tape[d], 64, 1248, 1280)), None)
        cap = bool(first and paced(tape, old, first))
        intermediate = any(footing(tape[d],112,1216,1248) for d in range(f, first or TALL_END))
        results[label] = dict(tall=first, cap=cap, intermediate=intermediate)
        if not cap or first > 7114 or intermediate:
            continue
        dates = tuple(d for d in range(first+1,TALL_END+1) if startable(tape[d-1],64,1248,1280)
                      and paced(tape, old, d-1))[:2]
        if dates:
            key = first, dates, brake.movement(tape[dates[0]-1]), tape[dates[0]-1][0x416]
            earliest.setdefault(key, label)
    leaders = [(earliest[key],key[0],key[1]) for key in sorted(earliest)[:2]]
    return rows, receipt, plans, results, leaders


def plant_free(ram):
    return all(actor != 13 or x != 1352 for _, actor, x, _ in inventories(ram))


def source_floor(ram):
    return (footing(ram, 128, 1344, 1376) and gap(ram) == GAP and not ram[0x785]
            and ram[0x490] == 255 and ram[0x750:0x752] == bytes((47,0)) and plant_free(ram))


def source_jumps(old, pads, before, tall_plans, roots, play):
    plans, origin = {}, {}
    for tall, _, dates in roots:
        for f, held, change in product(dates, (5,6,7,8,9,14),(False,True)):
            label = f"{tall}-h{f}-a{held}-p{int(change)}"
            edits = ((7150,7150,".L......"),(7151,7151,"R.......")) if change else ()
            plans[label] = ((*tall_plans[tall], (f,held)), edits)
            origin[label] = tall
    rows, receipt = run_batch("source-jumps", old, {n:schedule(pads,SOURCE_END,*p) for n,p in plans.items()},
                              SOURCE_END,15000,play)
    results = {}
    for label, tape in rows.items():
        f, _ = plans[label][0][-1]
        assert all(tape[d] == before[origin[label]][d] for d in range(START,f))
        assert startable(tape[f-1],64,1248,1280) and tape[f][0x0d] & 128
        first = next((d for d in range(7150,7155) if source_floor(tape[d])),None)
        results[label] = dict(source=first, x_ticks=carry.x16(tape[first]) if first else None,
                              source_plant=not all(plant_free(r) for r in tape.values()),
                              tall=next(d for name,d,_ in roots if name==origin[label]))
    return rows, receipt, plans, results


def phase_match(old, pads, rows, plans, scores, play):
    primary = next((n for n, r in scores.items() if r["tall"] == 7113 and r["source"] == 7151
                    and n.endswith("-h7115-a8-p0")), None)
    if primary is None:
        return {}, None, {}, {}
    variant = primary[:-1]+"1"
    assert scores[variant]["source"] == 7151
    assert (rows[primary][7151][0x705], rows[variant][7151][0x705]) == (192, 248)
    recipes, info, cases = {}, {}, {}
    for original, count in ((primary, 3), (variant, 2)):
        for f in range(7141-count, 7141):
            previous, current = rows[original][f-1], rows[original][f]
            assert (previous[0x1d], previous[0x57], current[0x57], current[0x705]) == (
                1, CAP, CAP, (previous[0x705]+228)%256)
        jumps, edits = plans[original]
        label = f"{original}-coast{count}"
        cases[label] = jumps, ((7141-count, 7140, "......B."), *edits)
        recipes[label] = schedule(pads, SOURCE_END, *cases[label])
        info[label] = original, count
    measured, receipt = run_batch("phase-match", old, recipes, SOURCE_END, 7700, play)
    outcome = {}
    for label, tape in measured.items():
        original, count = info[label]
        for f in range(START, 7150):
            got, expected = room.motion(tape[f]), room.motion(rows[original][f])
            assert got[:6] == expected[:6] and got[7:] == expected[7:]
            assert inventories(tape[f]) == inventories(rows[original][f])
        expected_x, expected_force = (1333*16, 20) if count == 3 else (1333*16-1, 48)
        assert source_floor(tape[7151]) and (carry.x16(tape[7151]), tape[7151][0x705]) == (expected_x, expected_force)
        outcome[label] = dict(source=7151, x_ticks=expected_x, source_plant=False, tall=7113)
    return measured, receipt, cases, outcome


def match_brakes(old, pads, rows, plans, scores, play):
    e435 = E435 / "candidates/wider-latch.fm2"
    e557 = E557 / "candidates/earlier-source-prep.fm2"
    quote435 = carry.load(E435 / "evidence.json")["observations"]["wider"]
    quote557 = carry.load(E557 / "evidence.json")["pinned"]
    b435, sha435 = carry.pin_samples(e435, OUT.parent / "E435/fceux-wider")
    b557, sha557 = carry.pin_samples(e557, OUT.parent / "E557/fceux-E289-reserve-maturity")
    assert (carry.digest(e435),sha435) == (quote435["movie_sha256"],quote435["trace_sha256"])
    assert (carry.digest(e557),sha557) == (quote557["movie_sha256"],quote557["trace_sha256"])
    donors = (("E289",MOVIE,old),("E435",e435,b435),("E557",e557,b557))
    eligible = [n for n, r in scores.items() if r["source"]==7151 and not r["source_plant"]]
    schedules, selected = {}, {}
    for name, movie, observed in donors:
        target = observed[7151]
        matching = [n for n in eligible if carry.x16(rows[n][7151])==carry.x16(target)
                    and brake.movement(rows[n][7151])==brake.movement(target) and gap(rows[n][7151])==gap(target)]
        if not matching:
            continue
        label = min(matching, key=lambda n:(scores[n]["tall"],n))
        recipe = schedule(pads,7151,*plans[label])
        controls = room.pads(movie)
        changed = recipe + tuple(controls[f] for f in range(7152,7162)) + tuple(pads[f] for f in range(7162,ROOM+1))
        if changed in schedules.values():
            continue
        schedules[name] = changed
        selected[name] = label, observed
    if not schedules:
        return {}, None, {}
    actual, receipt = run_batch("matched-brakes",old,schedules,ROOM,8500,play)
    summary = {}
    for name, tape in actual.items():
        label, observed = selected[name]
        assert all(tape[f]==rows[label][f] for f in range(START,7152))
        assert all(room.motion(tape[f])[:9]==room.motion(observed[f])[:9] for f in range(7152,7162))
        assert (tape[7161][0x0e],tape[7161][0x6ff])==(3,0)
        assert all(tape[f][0x750:0x752]==bytes((47,0)) for f in range(7161,ROOM+1))
        correct_room = next(f for f in range(7162,ROOM+1) if carry.live(tape[f]) and carry.camera(tape[f])==0)
        summary[name] = dict(prefix=label, foot=point(7151,tape[7151]), preparation=point(7159,tape[7159]),
                             latch=point(7161,tape[7161]), room=correct_room)
    return actual, receipt, summary


def retain(label, name, tape, receipt, play):
    room.OUT = OUT
    movie = room.candidate(label,receipt)
    saved = HERE / "candidates" / f"{name}.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,saved)
    assert carry.digest(saved)==carry.digest(movie)
    before, after = carry.fm2.read_movie(MOVIE)[3], carry.fm2.read_movie(saved)[3]
    assert before[:START]==after[:START] and before[max(tape):]==after[max(tape):]
    assert all(a[0::2]==b[0::2] for a,b in zip(before,after))
    source.OUT=OUT
    pinned, proof = source.pin(saved,name,START,max(tape),play)
    assert pinned==tape
    f = next(d for d in range(7112,7116) if footing(pinned[d],64,1248,1280))
    shore = next(d for d in range(7024,7057) if source.ground(pinned[d],176))
    result = dict(case=label,movie=saved.relative_to(HERE).as_posix(),matched=len(pinned),
                  shore=point(shore,pinned[shore]),tall=point(f,pinned[f]),**proof)
    if max(tape) == ROOM:
        result.update(source=point(7161,pinned[7161]), room=point(7236,pinned[7236]))
    return result


def run(play):
    old, auth=controls(play)
    pads=room.pads(MOVIE)
    plan,base,shore,lift_result,lift_rows=lift_variant(old,pads,play)
    near, near_receipt, near_plans, near_scores, near_roots=near_pipes(old,pads,plan,base,shore,3,"near",play)
    near_written=[source.trimmed(near_receipt)]
    if not near_roots and plan[0]:
        near, newer, near_plans, fallback, near_roots=near_pipes(old,pads,(None,),old,7054,2,"near-fallback",play)
        near_scores.update(fallback)
        near_roots=near_roots[:1]
        near_written.append(source.trimmed(newer))
    if not near_roots:
        return dict(control=auth, lift=lift_result, near=near_written), dict(lift=lift_rows, near=near_scores)
    tall, tall_receipt, plans, tall_scores, tall_roots=tall_pipes(old,pads,near_plans,near,near_roots[:2],play)
    assert sum(n["trials"] for n in near_written)+tall_receipt["trials"]<=46
    assert sum(n["advances"] for n in near_written)+tall_receipt["advances"]<=21000
    summary=dict(control=auth,lift=lift_result,near=near_written,
                 tall=dict(receipt=source.trimmed(tall_receipt),
                           contacts=sorted(Counter(r["tall"] for r in tall_scores.values() if r["cap"]).items()),
                           roots=[dict(case=name,date=f,starts=dates) for name,f,dates in tall_roots]))
    scores=dict(lift=lift_rows,near=near_scores,tall=tall_scores)
    if tall_roots:
        approach, approach_receipt, limits, source_scores=source_jumps(old,pads,tall,plans,tall_roots,play)
        scores["source"]=source_scores
        summary["source"]=dict(receipt=source.trimmed(approach_receipt),
                               contacts=sorted(Counter(r["source"] for r in source_scores.values() if r["source"]).items()))
        matched, phase_receipt, recipes, phases=phase_match(old,pads,approach,limits,source_scores,play)
        if phase_receipt:
            summary["phase_match"]=dict(receipt=source.trimmed(phase_receipt),
                                        feet={n:point(7151,t[7151]) for n,t in matched.items()})
            scores["phase_match"]=phases
            approach.update(matched)
            limits.update(recipes)
            source_scores=source_scores | phases
        completed, brake_receipt, proof=match_brakes(old,pads,approach,limits,source_scores,play)
        if proof:
            best=min(proof,key=lambda n:(source_scores[proof[n]["prefix"]]["tall"],-proof[n]["preparation"]["x"],n))
            summary["matched_brakes"]=dict(receipt=source.trimmed(brake_receipt),outcomes=proof)
            summary["pinned"]=retain(best,"wide-direct-source",completed[best],brake_receipt,play)
            scores["matched_brakes"]={n:dict(source=7151, x_ticks=r["foot"]["x16"],
                                                  latch=r["latch"]["frame"], room=r["room"]) for n,r in proof.items()}
        elif tall_roots[0][1]<7114:
            best=tall_roots[0][0]
            summary["pinned"]=retain(best,"wide-earlier-tall",tall[best],tall_receipt,play)
    return summary,scores


def csv_rows(scores):
    fields = ("stage", "case", "vine", "shore", "near", "tall", "source", "latch", "room", "cap",
              "capped", "intermediate", "source_plant", "next_dates", "x_ticks")
    writer = csv.DictWriter(sys.stdout, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for stage, cases in scores.items():
        writer.writerows(dict(stage=stage, case=name, **row) for name,row in cases.items())


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play",action="store_true")
    parser.add_argument("--csv",action="store_true")
    options=parser.parse_args()
    evidence,rows=run(options.play)
    if options.csv:
        csv_rows(rows)
    else:
        print(json.dumps(evidence,indent=2))
