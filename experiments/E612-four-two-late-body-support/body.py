#!/usr/bin/env python3
"""Test a signed second side response and real delayed dry foot in World 4-2."""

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
OUT = EXP.parent / "local/experiments/E612"
E609 = EXP / "E609-four-two-tall-runoff-facing"
sys.path.insert(0, str(E609))
import runoff
from first_hold import tile


prior, carry, room, source = runoff.prior, runoff.carry, runoff.room, runoff.source
DUE, CAP = prior.DUE, prior.CAP
MOVIE = E609 / "candidates/tall-lip-facing.fm2"
FALL, SIDE, FLOOR = 7147, 7156, 7158
R, L, LR, B = carry.RIGHT, prior.LEFT, prior.LR, prior.COAST
MASKS = ("........", "R.......", ".L......", "RL......", B, R, L, LR)


def authenticate():
    evidence = carry.load(E609 / "evidence.json")
    expected = evidence["lead"]["pinned"]
    old, sha = carry.pin_samples(MOVIE, OUT.parent / "E609" / expected["archive"])
    assert (carry.digest(MOVIE),sha) == (expected["movie_sha256"],expected["trace_sha256"])
    previous = carry.load(prior.HERE / "evidence.json")["earliest_pinned"]
    ref_movie = prior.HERE / previous["movie"]
    _, ref_sha = carry.pin_samples(ref_movie,OUT.parent / "E606" / previous["archive"])
    assert (carry.digest(ref_movie),ref_sha) == (previous["movie_sha256"],previous["trace_sha256"])
    assert all(carry.digest(source.GAME_DIR / p) == digest for p, digest in source.GAME_SOURCE.items())
    assert carry.x16(old[SIDE]) == 21302 and old[SIDE][0xCE] == 138 and prior.held(old[SIDE])
    assert old[SIDE][0x700] == CAP and old[SIDE][0x1d] == 2
    assert old[SIDE+1][0x785] == 16 and carry.x16(old[SIDE+1]) == carry.x16(old[SIDE])-16
    assert old[FLOOR][0xCE] == 147 and old[FLOOR][0x1d] == 2
    tiles = [[tile(old[FALL],x,y) for x in (1328,1344,1360)] for y in (160,176)]
    assert tiles == [[0,16,17],[0,20,21]]
    return old, dict(E609_trace=sha, E606_trace=ref_sha, tiles=tiles,
                     points=[point(f,old[f]) for f in (FALL,SIDE-1,SIDE,SIDE+1,FLOOR,DUE)])


def point(f, ram):
    return dict(prior.point(f,ram), cache=ram[0x700], flags=ram[0x6FC],
                y_fraction=ram[0x433])


def body_support(ram):
    if not prior.safe(ram) or not source.ground(ram,144):
        return False
    x = carry.x16(ram)//16
    incoming = x+int(prior.held(ram) and ram[0x490]==254)
    if not 1332 <= incoming <= 1356:
        return False
    assert any(tile(ram,(incoming+offset)//16*16,176) in (20,21) for offset in (3,12))
    return True


def first(tape, start, test):
    return next((f for f in range(start,DUE+1) if test(tape[f])),None)


def score(tape, after, ref):
    body = first(tape,after,body_support)
    mouth = first(tape,after,prior.mouth)
    first_side = first(tape,after,prior.held)
    safe_7158 = prior.safe(tape[FLOOR])
    safe_end = prior.safe(tape[DUE])
    return dict(body=body, body_at=point(body,tape[body]) if body else None, mouth=mouth,
                side=first_side, deadline=point(DUE,tape[DUE]), safe_end=safe_end, safe_7158=safe_7158,
                after_first=point(SIDE+1,tape[SIDE+1]), candidate_foot=point(FLOOR,tape[FLOOR]),
                safe_gain=carry.x16(tape[DUE])-carry.x16(ref[DUE]) if safe_end else None,
                crude_ceiling_from_7158=(carry.x16(tape[FLOOR])+(CAP+16)*(DUE-FLOOR))/16)


def pad_name(pad):
    return "".join(c if c != "." else "_" for c in (pad[0],pad[1],pad[-2]))


def after_stop(old, play):
    plans = {f"p{pad_name(a)}-{pad_name(b)}":(a,b,R,R) for a,b in product(MASKS,repeat=2)}
    rows, receipt = room.batch("signed-side-response",MOVIE,SIDE,DUE,plans,old,7750,play)
    assert all(t[SIDE] == old[SIDE] for t in rows.values())
    assert rows[f"p{pad_name(R)}-{pad_name(R)}"] == {f:old[f] for f in range(SIDE,DUE+1)}
    scores = {name:score(tape,SIDE+1,old) for name,tape in rows.items()}
    return rows, receipt, scores


def approach_brake(old, play):
    plans, starts = {}, {}
    for begin,end,coast in product(range(7148,7154),range(7153,7157),(False,True)):
        case = f"left-{begin}-{end}" + ("-coast" if coast else "")
        edits = [(begin,end,L)]
        if coast:
            edits.append((SIDE+1,SIDE+1,B))
        plans[case] = carry.route(FALL,DUE,changes=edits)
        starts[case] = begin
    rows, receipt = room.batch("delay-to-lower-row",MOVIE,FALL,DUE,plans,old,8450,play)
    for name,tape in rows.items():
        assert all(tape[f] == old[f] for f in range(FALL,starts[name]))
    results = {name:score(tape,FALL+1,old) for name,tape in rows.items()}
    return rows, receipt, results, plans


def cap_rank(ram):
    return carry.x16(ram), ram[0x700], -carry.camera(ram)


def after_support(rows, results, plans, old, play):
    candidates = {}
    for name,r in results.items():
        f = r["body"]
        if f is not None and f < DUE and not rows[name][f][0x0D]&128:
            ram = rows[name][f]
            key = (f,carry.x16(ram),carry.camera(ram),ram[0x700],ram[0x705])
            candidates.setdefault(key,name)
    names = sorted(candidates.values(),key=lambda name:(results[name]["body"],
                   tuple(-v for v in cap_rank(rows[name][results[name]["body"]]))))[:2]
    continuations, origins = {}, {}
    for name in names:
        f = results[name]["body"]
        prefix = plans[name][:f-FALL]
        for pad in (R,L,LR,"........"):
            case = name+"-a-"+pad_name(pad)
            continuations[case] = prefix+(pad[:-1]+"A",)+(R,)*(DUE-f-1)
            origins[case] = name,f
    if not continuations:
        return {},None,{},{}
    tapes, receipt = room.batch("fresh-body-jump",MOVIE,FALL,DUE,continuations,old,7350,play)
    scores = {}
    for name,tape in tapes.items():
        seed,f = origins[name]
        assert all(tape[d] == rows[seed][d] for d in range(FALL,f+1))
        assert body_support(tape[f])
        assert tape[f+1][0x1d] == 1 and tape[f+1][0x6FC]&128
        scores[name] = dict(score(tape,FALL+1,old), launch=point(f+1,tape[f+1]))
    return tapes,receipt,scores,origins


def pin(name, tape, receipt, play, down=False):
    original = room.candidate(name,receipt)
    basename = "late-body-7160-down" if down else "late-body-preparation"
    destination = HERE / "candidates" / f"{basename}.fm2"
    if down:
        temporary = OUT / f"{basename}.fm2"
        if play and not temporary.exists():
            source.write_movie(original,((DUE,carry.DOWN),),temporary)
        original = temporary
    if play and not destination.exists():
        destination.parent.mkdir(exist_ok=True)
        shutil.copyfile(original,destination)
    assert carry.digest(destination) == carry.digest(original)
    old = carry.fm2.read_movie(MOVIE)[3]
    new = carry.fm2.read_movie(destination)[3]
    assert len(old) == len(new) and all(a[0::2] == b[0::2] for a,b in zip(old,new))
    assert old[:min(tape)] == new[:min(tape)] and old[DUE:] == new[DUE:]
    after, proof = source.pin(destination,basename,FALL,7240 if down else DUE,play)
    agreed = range(min(tape),DUE if down else DUE+1)
    assert all(after[f] == tape[f] for f in agreed)
    result = dict(case=name, movie=destination.relative_to(HERE).as_posix(), matched=len(agreed),
                  points=[point(f,after[f]) for f in range(7153,DUE+1)], **proof)
    if down:
        result["correct"] = after[DUE][0x0E] == 3 and after[DUE][0x6FF] == 0 and all(
            after[f][0x750:0x752] == bytes((47,0)) for f in range(DUE,DUE+49))
    return result


def count_stage(results):
    events = ("body","side","mouth")
    return {k:sorted(Counter(r[k] for r in results.values() if r[k] is not None).items()) for k in events} | {
        "best_7160_gain_ticks":max((r["safe_gain"] for r in results.values() if r["safe_end"]),default=None),
        "max_7158_cap_plus_ejection_ceiling":max((r["crude_ceiling_from_7158"] for r in results.values()
                                                 if r["safe_7158"]),default=None),
        "safe_7160":sum(r["safe_end"] for r in results.values()),
    }


def run(play,native_only):
    room.OUT = source.OUT = OUT
    old, control = authenticate()
    response, response_receipt, response_results = after_stop(old,play)
    delayed, delayed_receipt, delayed_results, plans = approach_brake(old,play)
    jump, jump_receipt, jump_results, origins = after_support(delayed,delayed_results,plans,old,play)
    trials = [("response",response,response_receipt,response_results),
              ("delay",delayed,delayed_receipt,delayed_results)]
    if jump_receipt:
        trials.append(("jump",jump,jump_receipt,jump_results))
    report = {"control":control, "trials":{}}
    for stage,tapes,receipt,results in trials:
        report["trials"][stage] = dict(results=results, receipt=source.trimmed(receipt),
                                      counts=count_stage(results))
    leading_response = max((k for k,row in response_results.items() if row["safe_end"]),
                           key=lambda k:(response_results[k]["safe_gain"],k))
    report["leading_response"] = dict(case=leading_response, **response_results[leading_response])
    meaningful = []
    for stage,tapes,receipt,results in trials:
        for name,item in results.items():
            if not item["safe_end"]:
                continue
            tape = tapes[name]
            if prior.mouth(tape[DUE]) and not tape[DUE][0x6FF] and not native_only:
                report["down"] = pin(name,tape,receipt,play,down=True)
                break
            if item["body"] or item["safe_gain"] > 0:
                rank = (item["body"] is not None, item.get("launch") is not None,
                        carry.x16(tape[DUE]),-carry.camera(tape[DUE]),name)
                meaningful.append((rank,name,tape,receipt))
    if meaningful:
        _,name,tape,receipt = max(meaningful,key=lambda row:row[0])
        if not native_only:
            report["pinned"] = pin(name,tape,receipt,play)
        if name in origins:
            seed,f = origins[name]
            report["best_body"] = dict(case=name, origin=seed, foot=point(f,tape[f]),
                                       launch=point(f+1,tape[f+1]))
    return report


def compact(report):
    report["trials"] = {stage:{k:v for k,v in data.items() if k != "results"}
                        for stage,data in report["trials"].items()}
    return report


def write_rows(report):
    columns = ("stage","case","side","body","mouth","f7157_speed","f7157_timer",
               "f7158_x","f7158_y","f7158_camera","f7160_x","f7160_y","f7160_camera","safe_gain")
    writer = csv.DictWriter(sys.stdout,columns,lineterminator="\n")
    writer.writeheader()
    for stage,data in report["trials"].items():
        for name,row in data["results"].items():
            writer.writerow(dict(stage=stage,case=name,side=row["side"],body=row["body"],
                                 mouth=row["mouth"],safe_gain=row["safe_gain"],
                                 **{f"f7157_{k}":row["after_first"][k] for k in ("speed","timer")},
                                 **{f"f7158_{k}":row["candidate_foot"][k] for k in ("x","y","camera")},
                                 **{f"f7160_{k}":row["deadline"][k] for k in ("x","y","camera")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play",action="store_true",help="Run missing local stock gameplay observations")
    parser.add_argument("--native-only",action="store_true",help="Skip original-start verification")
    parser.add_argument("--csv",action="store_true",help="Print per-movie comparison rows")
    args = parser.parse_args()
    result = run(args.play,args.native_only)
    if args.csv:
        write_rows(result)
    else:
        print(json.dumps(compact(result),indent=2))
