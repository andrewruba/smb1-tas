#!/usr/bin/env python3
"""Test early tall-pipe camera holds with ordinary stock NES pad inputs."""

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
OUT = ROOT / "local/experiments/E601"
E514 = EXP / "E514-four-two-early-tall-pipe-rehop"
E327 = EXP / "E327-four-two-earlier-tall-pipe-body"
E599 = EXP / "E599-four-two-left-facing-source-rehop"
MOVIE = E514 / "candidates/early-tall-from-shallow.fm2"
START, CONTACT_END, RELEASE_END, DUE = 7053, 7108, 7138, 7160
CAP, PIXEL = 40, 16
LR, LEFT, COAST = "RL....B.", ".L....B.", "......B."

sys.path.insert(0, str(EXP / "E576-four-two-early-shore-tall-pipe"))
from shore_roll import carry, footing, gap, inventories, point, room, source, tile


def authenticate():
    known = carry.load(E514 / "evidence.json")["pinned"]
    old, sha = carry.pin_samples(MOVIE, OUT.parent / "E514/fceux-early-tall")
    assert (carry.digest(MOVIE), sha) == (known["movie_sha256"], known["trace_sha256"])
    assert all(carry.digest(source.GAME_DIR / p) == h for p, h in source.GAME_SOURCE.items())
    assert footing(old[START], 128, 1152, 1184) and not old[START][0x0d] & 128
    assert footing(old[7092], 64, 1248, 1280) and not footing(old[7091], 64, 1248, 1280)
    assert (carry.x16(old[7121]), old[7121][0x57], gap(old[7121])) == (20969, CAP, 112)
    assert carry.camera(old[7130]) == 1221 and old[7130][0x750:0x752] == bytes((66, 8))
    assert all(not tile(old[7091], 1232, y) for y in (96,112,128))
    assert [tile(old[7091], x, y) for y,x in product((96,112,128), (1248,1264))] == [18,19,20,21,20,21]
    e327 = carry.load(E327 / "evidence.json")["pinned"]["body"]
    body_movie = E327 / "candidates" / e327["movie"]
    body, body_sha = carry.pin_samples(body_movie, OUT.parent / "E327/fceux-early-body-001")
    assert (carry.digest(body_movie), body_sha) == (e327["sha256"], e327["trace_sha256"])
    assert footing(body[7100], 80, 1248, 1280) and carry.camera(body[7100]) == 1130
    e599 = carry.load(E599 / "force-evidence.json")["pinned"]
    selected = E599 / e599["movie"]
    later, later_sha = carry.pin_samples(selected, OUT.parent / "E599" / e599["archive"])
    assert (carry.digest(selected), later_sha) == (e599["movie_sha256"], e599["trace_sha256"])
    assert (later[DUE][0x33], later[DUE][0x57], carry.x16(later[DUE])) == (2, 19, 21439)
    return old, dict(E514_movie=known["movie_sha256"], E514_trace=sha,
                     E327_trace=body_sha, E599_trace=later_sha, origin=point(START, old[START]),
                     original_tall=point(7092, old[7092]), original_source=point(7130, old[7130]),
                     prior_body=point(7100, body[7100]), later_deadline=point(DUE, later[DUE]))


def batch(name, plans, old, end, budget, play):
    room.OUT = OUT
    schedules = {case: carry.route(START, end, jumps, edits) for case, (jumps, edits) in plans.items()}
    return room.batch(name, MOVIE, START, end, schedules, old, budget, play)


def safe(ram):
    return carry.live(ram) and carry.camera(ram) <= 1216 and ram[0x750:0x752] == bytes((47, 0))


def held(ram):
    return safe(ram) and ram[0x785] == 16 and ram[0x490] in (253,254) and ram[0x57] == 0


def tall_body(ram, y):
    return safe(ram) and footing(ram, y, 1248, 1280)


def status(rows):
    def first(test):
        return next((f for f in range(7087, max(rows)+1) if test(rows[f])), None)
    stop = first(lambda r: held(r) and 1230*PIXEL <= carry.x16(r) < 1248*PIXEL)
    upper = first(lambda r: tall_body(r, 80))
    lower = first(lambda r: tall_body(r, 96))
    live = [(f,r) for f,r in rows.items() if f>=7087 and safe(r)]
    fastest = max((carry.x16(r) for f,r in live if r[0x57]==CAP), default=None)
    max_gap = max((gap(r) for f,r in live), default=None)
    cap_gap = max((gap(r) for f,r in live if r[0x57]==CAP), default=None)
    east = sum(held(r) and r[0x490] == 253 for f,r in live)
    plant_pass = first(lambda r: safe(r) and carry.x16(r)>=1267*PIXEL)
    regained=next((f for f,r in live if stop and f>stop and r[0x57]==CAP),None)
    post_gap=max((gap(r) for f,r in live if stop and f>stop),default=None)
    roof=next((f for f,r in live if stop and f>stop and footing(r,64,1248,1280)),None)
    far_brick=next((f for f,r in live if stop and f>stop and footing(r,112,1280,1312)),None)
    lost=first(lambda r: r[0x0e] == 11)
    result = dict(first_stop=stop, stop_y=rows[stop][0xce] if stop else None,
                  stop_x_ticks=carry.x16(rows[stop]) if stop else None, camera_stop=carry.camera(rows[stop]) if stop else None,
                  body80=upper, body96=lower, east=east, gap=max_gap, cap_gap=cap_gap, cap_x_ticks=fastest,
                  plant_pass=plant_pass, regained_cap=regained, later_gap=post_gap,
                  renewed_tall=roof, far_brick=far_brick, death=lost)
    return result


def approach(old, play):
    trims = {"none": (), "left1": ((7088,7088,LEFT),), "left2": ((7088,7089,LEFT),),
             "left3": ((7089,7091,LEFT),), "coast3": ((7088,7090,COAST),)}
    plans = {}
    for facing, held_a, trim in product((1,2),(14,16,18,20,22,24,25,26,27),trims):
        start = ((7054,7054,LEFT),) if facing==2 else ()
        plans[f"face{facing}-a{held_a}-{trim}"] = ((7055,held_a),), start+trims[trim]
    rows, receipt = batch("earlier-first-hold",plans,old,CONTACT_END,13000,play)
    checks = {}
    for case, tape in rows.items():
        assert tape[START]==old[START] and footing(tape[7054],128,1152,1184)
        assert tape[7055][0x0d]&128 and tape[7055][0x1d]==1
        assert tape[7054][0x33]==int(case[4])
        checks[case]=status(tape)
    return rows, receipt, plans, checks


def select_stops(rows,scores):
    states = {}
    for name,result in scores.items():
        f=result["first_stop"]
        if f is None:
            continue
        r=rows[name][f]
        key=(f,carry.x16(r),carry.camera(r),r[0xce],r[0x9f],r[0x416],r[0x433],r[0x700],r[0x705],r[0x33])
        states.setdefault(key,name)
    distinct=list(states.values())
    pref=lambda n:(scores[n]["body80"] or scores[n]["body96"] or CONTACT_END+1,
                   scores[n]["first_stop"],-scores[n]["stop_x_ticks"],n)
    by_face = [min([n for n in distinct if rows[n][scores[n]["first_stop"]][0x33] == face],
                   key=pref, default=None) for face in (1, 2)]
    by_face = [n for n in by_face if n is not None]
    keep=(by_face+[n for n in sorted(distinct,key=pref) if n not in by_face])[:3]
    return keep,len(distinct)


def release(old, previous, seeds, scores, names, play):
    bases, parents = {}, {}
    for origin in names:
        f=scores[origin]["first_stop"]
        for key, initial in (("b",COAST),("left",LEFT),("both",LR)):
            for duration in (2,5,8,11):
                label=f"{origin}-{key}{duration}"
                jumps, edits=seeds[origin]
                # Restrict the preceding early brake to the measured prefix.
                prefix=tuple((a,min(b,f),pad) for a,b,pad in edits if a<=f)
                bases[label]=jumps, (*prefix,(f+1,f+1,initial),(f+2,f+1+duration,COAST))
                parents[label]=origin,f
    if not bases:
        return {},None,{},{}
    rows, receipt=batch("held-release",bases,old,RELEASE_END,10500,play)
    checked={}
    for name,tape in rows.items():
        origin,f=parents[name]
        assert all(tape[d]==previous[origin][d] for d in range(START,f+1)) and held(tape[f])
        checked[name]=status(tape)
    return rows, receipt, bases, checked


def source_candidates(rows):
    candidates={}
    for name,tape in rows.items():
        for f in range(7108, min(max(tape),7138)+1):
            r=tape[f]
            if not safe(r) or r[0x1d] or r[0x0d]&128:
                continue
            gap_ok=gap(r)>=116 and carry.x16(r)+CAP*(7143-f)>=1332*PIXEL
            capped_gap=gap(r)>=132 and r[0x57]==CAP and carry.x16(r)+CAP*(DUE-f)>=1348*PIXEL
            if gap_ok or capped_gap:
                candidates.setdefault(name,f)
                break
    return sorted(candidates.items(), key=lambda item:(item[1],-gap(rows[item[0]][item[1]]),item[0]))[:3]


def source_attempts(old, before, seeds, chosen, play):
    if not chosen:
        return {},None,{},{}
    cases, homes={},{}
    for origin,f in chosen:
        jumps, edits=seeds[origin]
        for held_a in (1,3,6,12):
            label=f"{origin}-h{f+1}-a{held_a}"
            cases[label]=(*jumps,(f+1,held_a)),tuple((a,min(b,f),pad) for a,b,pad in edits if a<=f)
            homes[label]=origin,f
    rows, receipt=batch("joint-source",cases,old,DUE,10000,play)
    checked={}
    for name,tape in rows.items():
        origin,f=homes[name]
        assert all(tape[d]==before[origin][d] for d in range(START,f+1))
        r=tape[DUE]
        mouth=safe(r) and footing(r,128,1344,1376) and 1348*PIXEL<=carry.x16(r)<1357*PIXEL
        checked[name]=status(tape)|dict(mouth_7160=mouth)
    return rows,receipt,cases,checked


def earlier_body_rehop(old, before, release_rows, plans, play, extended=False):
    lead = "face2-a24-left3"
    if lead not in before or not tall_body(before[lead][7092],80):
        return {},None,{}
    root=before[lead]
    delayed=release_rows[f"{lead}-left2"]
    assert (carry.x16(root[7092]),root[7092][0x700],root[7092][0x705])==(19780,37,8)
    assert tall_body(delayed[7093],80) and delayed[7093][0x700]==2 and carry.x16(delayed[7093])==19778
    cases, checks={},{}
    if extended:
        variants = product((7093,), ("........",), (*range(13,25),28,32))
        batch_name, budget = "longer-body-rehop", 9000
    else:
        variants = product((7093,7094),("........",".L......",LEFT,LR),(1,2,4,8,12))
        batch_name, budget = "earliest-body-rehop", 12000
    for f, pad, hold in variants:
        mask=(pad[:2]+pad[6]).replace(".","_")
        name=f"body{f}-p{mask}-a{hold}"
        jumps, edits=plans[lead]
        prepare=((7093,7093,LEFT),) if f==7094 else ()
        cases[name]=(*jumps,(f,hold)),(*edits,*prepare,(f,f,pad))
        checks[name]=f,root if f==7093 else delayed
    rows, receipt=batch(batch_name,cases,old,DUE,budget,play)
    summary={}
    for name,tape in rows.items():
        f, parent=checks[name]
        assert all(tape[d]==parent[d] for d in range(START,f))
        assert tall_body(tape[f-1],80) and tape[f][0x6fc]&128
        summary[name]=status(tape)
        summary[name]["mouth_7160"]=safe(tape[DUE]) and footing(tape[DUE],128,1344,1376) and (
            1348*PIXEL<=carry.x16(tape[DUE])<1357*PIXEL)
    return rows,receipt,summary


def overview(scores):
    fields=("first_stop","body80","body96","gap","cap_gap","plant_pass","regained_cap","later_gap",
            "renewed_tall","far_brick","death")
    return {field:sorted(Counter(r[field] for r in scores.values() if r[field] is not None).items()) for field in fields}


def retain(name, row, expected, receipt, play, basename):
    room.OUT=OUT
    movie=room.candidate(name,receipt)
    output=HERE/"candidates"/f"{basename}.fm2"
    if play and not output.exists():
        output.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,output)
    assert carry.digest(output)==carry.digest(movie)
    old,new=carry.fm2.read_movie(MOVIE)[3],carry.fm2.read_movie(output)[3]
    assert old[:START]==new[:START] and old[max(expected):]==new[max(expected):]
    assert all(a[0::2]==b[0::2] for a,b in zip(old,new))
    source.OUT=OUT
    pinned, proof=source.pin(output,basename,START,max(expected),play)
    assert pinned==expected
    body_date=row["body80"] or row["body96"]
    last_hold=max((f for f,r in pinned.items() if held(r)),default=None)
    last_held_update=max((f for f,r in pinned.items() if safe(r) and r[0x785]),default=None)
    death_date=row["death"]
    return dict(case=name,movie=output.relative_to(HERE).as_posix(),matched=len(pinned),
                stop=point(row["first_stop"],pinned[row["first_stop"]]) if row["first_stop"] else None,
                body=point(body_date,pinned[body_date]) | {"cache":pinned[body_date][0x700]} if body_date else None,
                last_hold=point(last_hold,pinned[last_hold]) if last_hold else None,
                last_held_update=point(last_held_update,pinned[last_held_update]) if last_held_update else None,
                death=point(death_date,pinned[death_date]) if death_date else None,
                checkpoints={f:point(f,pinned[f]) for f in (7093,7094,7107,7110,7138,7143) if f in pinned},
                final=point(max(pinned),pinned[max(pinned)]),**proof)


def run(play):
    old, control=authenticate()
    first, receipt, plans, scores=approach(old,play)
    chosen,distinct=select_stops(first,scores)
    second,next_receipt,seeds,release_scores=release(old,first,plans,scores,chosen,play)
    summary=dict(control=control, approach=dict(receipt=source.trimmed(receipt), counts=overview(scores),
                                                distinct_first_contacts=distinct, release_roots=chosen))
    output=dict(approach=scores)
    if next_receipt:
        summary["release"]=dict(receipt=source.trimmed(next_receipt), counts=overview(release_scores))
        output["release"]=release_scores
    source_roots=source_candidates(second)
    summary["joint_roots"]=source_roots
    later,source_receipt,_,later_scores=source_attempts(old,second,seeds,source_roots,play)
    if source_receipt:
        summary["source"]=dict(receipt=source.trimmed(source_receipt), roots=source_roots, counts=overview(later_scores))
        output["source"]=later_scores
    rechosen, rehop_receipt, rehop_scores=earlier_body_rehop(old,first,second,plans,play)
    if rehop_receipt:
        output["earliest_rehop"]=rehop_scores
        summary["earliest_rehop"]=dict(receipt=source.trimmed(rehop_receipt), counts=overview(rehop_scores))
        long, long_receipt, long_scores=earlier_body_rehop(old,first,second,plans,play,extended=True)
        summary["longer_rehop"]=dict(receipt=source.trimmed(long_receipt),counts=overview(long_scores),
                                      max_7110_x_ticks=max(carry.x16(t[7110]) for t in long.values()),
                                      optimistic_7143_x_ticks=max(carry.x16(t[7110]) for t in long.values())+CAP*33)
        output["longer_rehop"]=long_scores
        chooser=rehop_scores|long_scores
        candidates=rechosen|long
        best=max(chooser,key=lambda n:(bool(chooser[n]["plant_pass"]),
                                      bool(safe(candidates[n][7143])),
                                      chooser[n]["later_gap"] or 0,
                                      chooser[n]["cap_x_ticks"] or 0,
                                      carry.x16(candidates[n][7107]),n))
        receipt = long_receipt if best in long else rehop_receipt
        basename = "early-tall-long-rehop" if best in long else "early-tall-body-rehop"
        summary["pinned"]=retain(best,chooser[best],candidates[best],receipt,play,basename)
        return summary,output
    all_rows=first|second|later
    all_scores=scores|release_scores|later_scores
    archive={n: receipt for n in first}|{n:next_receipt for n in second}|{n:source_receipt for n in later}
    useful=[n for n,r in all_scores.items() if r["body80"] and r["body80"]<7100 or r["body96"] and r["body96"]<7096]
    if not useful:
        useful=[n for n,r in release_scores.items() if r["first_stop"] and r["east"]]
    if useful:
        best=min(useful,key=lambda n:(-(all_scores[n]["gap"] or 0),-(all_scores[n]["cap_gap"] or 0),
                                       all_scores[n]["body80"] or all_scores[n]["body96"] or RELEASE_END+1,n))
        summary["pinned"]=retain(best,all_scores[best],all_rows[best],archive[best],play,"early-tall-camera-hold")
    return summary,output


def csv_rows(output):
    fields=("stage","case","first_stop","stop_y","stop_x_ticks","camera_stop","body80","body96","east",
            "gap","cap_gap","cap_x_ticks","plant_pass","regained_cap","later_gap","renewed_tall",
            "far_brick","death","mouth_7160")
    writer=csv.DictWriter(sys.stdout,fieldnames=fields,lineterminator="\n")
    writer.writeheader()
    for stage,scores in output.items():
        writer.writerows(dict(stage=stage,case=n,**result) for n,result in scores.items())


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play",action="store_true")
    parser.add_argument("--csv",action="store_true")
    args=parser.parse_args()
    report,rows=run(args.play)
    if args.csv:
        csv_rows(rows)
    else:
        print(json.dumps(report,indent=2))
