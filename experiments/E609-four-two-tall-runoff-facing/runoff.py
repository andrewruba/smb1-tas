#!/usr/bin/env python3
"""Compare a short facing change on the actual tall-pipe run-off."""

import argparse
import csv
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
OUT = EXP.parent / "local/experiments/E609"
E606 = EXP / "E606-four-two-second-tall-hop"
ARCHIVE = OUT.parent / "E606"
sys.path.insert(0,str(E606))
import second_hop as prior


carry, room, source = prior.carry, prior.room, prior.source
START, DUE, CAP = prior.START, prior.DUE, prior.CAP
PIXEL = 16
APPROACH = 7154


def read_archive(label, proof):
    folder = ARCHIVE / label
    receipt = carry.load(folder / "run.json")
    digest = carry.digest(folder / "trace.csv")
    assert receipt["status"] == "complete"
    assert digest == receipt["outputs_sha256"]["trace.csv"] == proof["trace_sha256"]
    rows = {}
    for name, f, ram in carry.observed(folder):
        if name != "baseline":
            rows.setdefault(name, {})[f] = ram
    return rows, receipt


def authenticate():
    control, ref = carry.pin_samples(prior.MOVIE, OUT.parent / "E514/fceux-early-tall")
    evidence = carry.load(E606 / "evidence.json")
    lead = evidence["earliest_pinned"]
    witness = E606 / lead["movie"]
    pinned, trace = carry.pin_samples(witness, ARCHIVE / lead["archive"])
    assert (carry.digest(witness), trace) == (lead["movie_sha256"], lead["trace_sha256"])
    assert all(carry.digest(source.GAME_DIR / p) == digest for p, digest in source.GAME_SOURCE.items())
    overlap, receipt = read_archive("f7111-overlap", evidence["overlap"]["receipt"])
    wide, _ = read_archive("second-tall-hop", evidence["second_jump"]["receipt"])
    assert overlap[lead["case"]] == pinned
    assert (carry.x16(pinned[7132]), pinned[7132][0x57], pinned[7132][0x705]) == (20429,26,8)
    assert prior.tall_foot(pinned[7132]) and not prior.tall_foot(pinned[7133])
    assert pinned[7133][0x33] == 1 and pinned[7133][0x1d] == 2
    roots = {}
    for name, tape in overlap.items():
        start = next((f for f in range(7125,7132) if prior.safe(tape[f]) and
                      carry.x16(tape[f]) >= 1267*PIXEL), None)
        if not start:
            continue
        support = [f for f in range(start,7140) if prior.tall_foot(tape[f])]
        assert support and support == list(range(min(support),max(support)+1))
        movie = ARCHIVE / "f7111-overlap/candidates" / f"{name}.fm2"
        assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
        roots[name] = dict(tape=tape, pads=room.pads(movie), support=support, movie=movie)
    assert len(roots) == 14
    brick = []
    for name, tape in wide.items():
        f = next((f for f in range(7132,DUE+1) if prior.safe(tape[f]) and
                  prior.footing(tape[f],112,1280,1312)), None)
        if f:
            ram = tape[f]
            ceiling = carry.x16(ram) + CAP*(DUE-1-f)
            brick.append(dict(case=name, foot=prior.point(f,ram), cap_ceiling_7159=ceiling/PIXEL,
                              shortfall_ticks=1348*PIXEL-ceiling))
    assert len(brick) == 11 and all(row["shortfall_ticks"] > 0 for row in brick)
    report = dict(E514_trace=ref, E606_trace=trace, reference_case=lead["case"],
                  first_tall=prior.point(7131,pinned[7131]), final_tall=prior.point(7132,pinned[7132]),
                  runway=prior.point(7133,pinned[7133]), last_brick=brick)
    return control, roots, report


def plans_for(roots):
    plans, origins = {}, {}
    for name, data in roots.items():
        support, pads = data["support"], data["pads"]
        f = max(support)+1
        edits = {
            "left": {f: prior.LEFT},
            "both": {f: prior.LR},
            "left-coast": {f: prior.LEFT, f+1: prior.COAST},
        }
        if f-2 in support:
            edits["left-early"] = {f-1: prior.LEFT}
        for key, changes in edits.items():
            case = f"{name}-{key}"
            plans[case] = tuple(changes.get(d,pads[d]) for d in range(START+1,DUE+1))
            origins[case] = name, min(changes), f
    return plans, origins


def first(tape, after, test):
    return next((f for f in range(after,DUE+1) if test(tape[f])), None)


def score(tape, control, f, runoff):
    cap = first(tape,f,lambda r: prior.safe(r) and r[0x57] == CAP)
    contact = first(tape,f,prior.held)
    unsafe = first(tape,f,lambda r: not prior.safe(r))
    brick = first(tape,f,lambda r: prior.safe(r) and prior.footing(r,112,1280,1312))
    eligible = [d for d in range(f,DUE+1) if prior.safe(tape[d]) and prior.safe(control[d])
                and not (tape[d][0x785] or control[d][0x785])]
    lead = max(eligible,key=lambda d: (carry.x16(tape[d])-carry.x16(control[d]),d),default=None)
    gains = dict(approach_delta_ticks=carry.x16(tape[APPROACH])-carry.x16(control[APPROACH]),
                 terminal_delta_ticks=carry.x16(tape[DUE])-carry.x16(control[DUE]),
                 max_clean_gain_ticks=carry.x16(tape[lead])-carry.x16(control[lead]) if lead else None,
                 max_clean_gain_frame=lead)
    return dict(gains, changed=f, runoff=prior.point(runoff,tape[runoff]), cap=cap,
                contact=contact, unsafe=unsafe, mouth=first(tape,f,prior.mouth),
                source_foot=first(tape,f,prior.source_foot),
                last_brick=brick,
                brick_cap_ceiling_7159=(carry.x16(tape[brick])+CAP*max(0,DUE-1-brick))/PIXEL if brick else None,
                approach=prior.point(APPROACH,tape[APPROACH]), deadline=prior.point(DUE,tape[DUE]),
                approach_safe=prior.safe(tape[APPROACH]))


def replay(name, tape, receipt, play, root, edits, down=False):
    movie = room.candidate(name, receipt)
    stem = "tall-lip-facing"
    saved = HERE / "candidates" / f"{stem}.fm2"
    if down:
        stem = "tall-lip-source-7160"
        saved = HERE / "candidates" / f"{stem}.fm2"
        movie = OUT / f"{stem}.fm2"
        if play and not movie.exists():
            source.write_movie(room.candidate(name, receipt), ((DUE,carry.DOWN),), movie)
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,saved)
    assert carry.digest(saved) == carry.digest(movie)
    old = carry.fm2.read_movie(root)[3]
    new = carry.fm2.read_movie(saved)[3]
    assert all(a[0::2] == b[0::2] for a,b in zip(old,new))
    assert set(edits) == {d for d,(a,b) in enumerate(zip(old,new),1) if a != b}
    pinned, proof = source.pin(saved, stem, START, 7240 if down else DUE, play)
    compared = [f for f in tape if not down or f < DUE]
    assert all(pinned[f] == tape[f] for f in compared)
    result = dict(case=name, movie=saved.relative_to(HERE).as_posix(), matched=len(compared), **proof)
    if down:
        result["correct"] = pinned[DUE][0x0E] == 3 and pinned[DUE][0x6ff] == 0 and all(
            pinned[f][0x750:0x752] == bytes((47,0)) for f in range(DUE,DUE+49))
    return result


def run(play, native_only):
    room.OUT = source.OUT = OUT
    reference, roots, control = authenticate()
    plans, origins = plans_for(roots)
    measured, receipt = room.batch("last-tall-steering",prior.MOVIE,START,DUE,plans,reference,13500,play)
    results = {}
    for name,tape in measured.items():
        origin, f, runoff = origins[name]
        old = roots[origin]["tape"]
        assert all(tape[d] == old[d] for d in range(START,f))
        assert prior.tall_foot(tape[f-1])
        results[name] = dict(score(tape,old,f,runoff), origin=origin)
    live = [name for name,r in results.items() if r["approach_safe"] and r["approach_delta_ticks"] > 0
            and r["approach"]["separation"] >= 117 and r["approach"]["speed"] == CAP]
    lead = max(live,key=lambda name: (carry.x16(measured[name][APPROACH]),
               results[name]["approach_delta_ticks"], name),default=None)
    report = dict(control=control, receipt=source.trimmed(receipt), results=results)
    if lead:
        tape = measured[lead]
        root = roots[origins[lead][0]]
        old = root["tape"]
        f = results[lead]["changed"]
        edits = {d: mask for d,mask in enumerate(plans[lead],START+1) if mask != root["pads"][d]}
        report["lead"] = dict(case=lead, edits=edits, cap=results[lead]["cap"],
                              first_stop=results[lead]["contact"],
                              rows=[dict(old=prior.point(d,old[d]),new=prior.point(d,tape[d]),
                            old_cache=old[d][0x700],new_cache=tape[d][0x700])
                            for d in (f-1,f,f+1,7143,7148,APPROACH,7156,7159,DUE)])
        if not native_only:
            report["lead"]["pinned"] = replay(lead,tape,receipt,play,root["movie"],edits)
    due = next((n for n,t in measured.items() if prior.mouth(t[DUE]) and not t[DUE][0x6ff]),None)
    if due and not native_only:
        root = roots[origins[due][0]]
        edits = {d for d,mask in enumerate(plans[due],START+1) if mask != root["pads"][d]}
        if root["pads"][DUE] != carry.DOWN:
            edits.add(DUE)
        report["down"] = replay(due,measured[due],receipt,play,root["movie"],edits,down=True)
    return report


def output_rows(report):
    columns = ("case","origin","changed","runoff","cap","contact","unsafe","last_brick","source_foot","mouth",
               "approach_delta_ticks","terminal_delta_ticks","max_clean_gain_ticks","max_clean_gain_frame")
    writer = csv.DictWriter(sys.stdout, columns, lineterminator="\n")
    writer.writeheader()
    for name,result in report["results"].items():
        row = {k:result[k] for k in columns if k != "case"}
        row["runoff"] = f'{row["runoff"]["x"]}/{row["runoff"]["speed"]}/{row["runoff"]["facing"]}'
        writer.writerow(dict(case=name,**row))


def compact(report):
    rows = report["results"]
    summary = dict(histories=len(rows), faster_approach=sum(r["approach_delta_ticks"] > 0 for r in rows.values()),
                   last_brick=sum(r["last_brick"] is not None for r in rows.values()),
                   best_brick_cap_ceiling_7159=max((r["brick_cap_ceiling_7159"] for r in rows.values()
                                                   if r["last_brick"]),default=None),
                   source_foot=sum(r["source_foot"] is not None for r in rows.values()),
                   mouth=sum(r["mouth"] is not None for r in rows.values()))
    return {k:v for k,v in report.items() if k != "results"} | {"summary":summary}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play",action="store_true",help="Run missing emulator batches and original-start replays")
    parser.add_argument("--native-only",action="store_true",help="Collect the bounded native comparison only")
    parser.add_argument("--csv",action="store_true",help="Output each changed controller history")
    args = parser.parse_args()
    result = run(args.play,args.native_only)
    if args.csv:
        output_rows(result)
    else:
        print(json.dumps(compact(result),indent=2))
