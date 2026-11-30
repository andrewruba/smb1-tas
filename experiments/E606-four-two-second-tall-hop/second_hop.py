#!/usr/bin/env python3
"""Replay a fresh jump from four measured early NES tall-pipe returns."""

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
OUT = EXP.parent / "local/experiments/E606"
E601 = EXP / "E601-four-two-fast-tall-first-hold"
ARCHIVE = OUT.parent / "E601/earliest-body-rehop"
sys.path.insert(0, str(E601))
from first_hold import (
    LEFT, LR, COAST, MOVIE, START, DUE, CAP, carry, footing, gap, held,
    room, safe, source,
)

RIGHT = carry.RIGHT
PLANT_X = 1256
RETURNS = {
    "early": ("body7093-p_L_-a1", 7109, 19917, 21, 117),
    "west": ("body7094-p_L_-a1", 7110, 19893, 19, 115),
    "east": ("body7094-p___-a1", 7110, 19917, 21, 116),
    "late": ("body7094-p_L_-a2", 7111, 19914, 21, 115),
}
MASKS = {"right": RIGHT, "left": LEFT, "both": LR, "coast": COAST}


def tall_foot(ram):
    return safe(ram) and not ram[0x0D] & 128 and footing(ram, 64, 1248, 1280)


def on_dry(ram):
    return safe(ram) and footing(ram, ram[0xCE], 1248, 1312)


def source_foot(ram):
    return safe(ram) and footing(ram, 128, 1344, 1376)


def mouth(ram):
    return source_foot(ram) and 1348*16 <= carry.x16(ram) < 1357*16


def point(f, ram):
    return {key: value for key, value in carry.pose(f, ram).items() if key not in ("slots", "ids")}


def plant_sample(f, ram):
    slot = next((i for i in range(6) if ram[0x0f+i] and ram[0x16+i] == 13
                 and ram[0x6e+i]*256 + ram[0x87+i] == PLANT_X), None)
    plant = None
    if slot is not None:
        start = 0x4B0+4*slot
        plant = dict(slot=slot, y=ram[0xCF+slot], stored_box=list(ram[start:start+4]),
                     motion=carry.signed(ram[0x58+slot]), active=ram[0xA0+slot],
                     timer=ram[0x78A+slot])
    return dict(point(f, ram), counter=ram[0x09], player_box=list(ram[0x4AC:0x4B0]),
                plant=plant, pad=ram[0x6FC], cache=ram[0x700])


def authenticate():
    old, control = carry.pin_samples(MOVIE, OUT.parent / "E514/fceux-early-tall")
    prior = carry.load(E601 / "evidence.json")
    pin = prior["pinned"]
    selected = E601 / pin["movie"]
    pins, trace = carry.pin_samples(selected, OUT.parent / "E601" / pin["archive"])
    assert (carry.digest(selected), trace) == (pin["movie_sha256"], pin["trace_sha256"])
    assert held(pins[7092]) and footing(pins[7092], 80, 1248, 1280)
    assert all(carry.digest(source.GAME_DIR / p) == digest for p, digest in source.GAME_SOURCE.items())
    receipt = carry.load(ARCHIVE / "run.json")
    native_hash = carry.digest(ARCHIVE / "trace.csv")
    assert native_hash == receipt["outputs_sha256"]["trace.csv"]
    assert native_hash == prior["earliest_rehop"]["receipt"]["trace_sha256"]
    selected_names = {data[0] for data in RETURNS.values()}
    rows = {name: {} for name in selected_names}
    for name, frame, ram in carry.observed(ARCHIVE):
        if name in selected_names:
            rows[name][frame] = ram
    roots = {}
    for label, (name, f, x, speed, separation) in RETURNS.items():
        native = rows[name]
        movie = ARCHIVE / "candidates" / f"{name}.fm2"
        assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
        ram = native[f]
        assert native[7092] == pins[7092] and tall_foot(ram) and not tall_foot(native[f-1])
        assert (carry.x16(ram), ram[0x57], gap(ram)) == (x, speed, separation), (label, point(f, ram))
        roots[label] = f, native, room.pads(movie)
    return roots, old, dict(E514_trace=control, E601_trace=trace, E601_native=native_hash,
                            E601_body=plant_sample(7092, pins[7092]))


def trim(roots, old, play):
    f, previous, pads = roots["early"]
    plans, edits = {}, {}
    for end, length, (kind, pad) in product((f-1, f), (1, 2, 3), (("left", LEFT), ("coast", COAST))):
        name = f"{kind}-{end}-{length}"
        dates = range(end-length+1,end+1)
        plans[name] = tuple(pad if d in dates else pads[d] for d in range(START+1,7112))
        edits[name] = min(dates)
    measured, receipt = room.batch("prelanding-trim", MOVIE, START, 7111, plans, old, 8000, play)
    outcomes, useful, supports = {}, [], {}
    for name, tape in measured.items():
        assert all(tape[d] == previous[d] for d in range(START,edits[name]))
        first = next((d for d in range(7107,7112) if tall_foot(tape[d])), None)
        outcomes[name] = dict(foot=plant_sample(first, tape[first]) if first else None,
                              f7111=point(7111, tape[7111]))
        if first and tape[first][0x45] == 1 and carry.x16(tape[first]) < 1245*16:
            useful.append((first, -gap(tape[first]), -tape[first][0x57], -carry.x16(tape[first]), name))
            prefix = dict(zip(range(START+1, first+1),plans[name]))
            supports[name] = first, tape, prefix
    selected = min(useful)[-1] if useful else None
    if selected is not None:
        roots["trim"] = supports[selected]
    return supports, dict(receipt=source.trimmed(receipt), results=outcomes, chosen=selected)


def continuation(roots, old, play):
    schedules, starts = {}, {}
    for name, (f, _, pads) in roots.items():
        prefix = tuple(pads[d] for d in range(START+1, f+1))
        idle = f"{name}-inherit"
        schedules[idle] = prefix+carry.route(f, DUE)
        starts[idle] = name, None
        for length, (kind, launch) in product((4,8,12), MASKS.items()):
            key = f"{name}-{kind}-a{length}"
            schedules[key] = prefix+carry.route(f, DUE, ((f+1,length),), ((f+1,f+1,launch),))
            starts[key] = name, f+1
    measured, receipt = room.batch("second-tall-hop", MOVIE, START, DUE, schedules, old, 14500, play)
    for name, tape in measured.items():
        origin, launch = starts[name]
        f, previous, _ = roots[origin]
        assert all(tape[d] == previous[d] for d in range(START,f+1))
        if launch:
            assert tape[launch][0x6FC] & 128 and tape[launch][0x1D] == 1
    return measured, receipt, starts


def early_overlap(supports, old, play):
    plans, origins = {}, {}
    for name, (f, _, pads) in supports.items():
        assert f == 7109
        for count in (0,1,2):
            key = f"{name}-launch-left{count}"
            prefix = tuple(pads[d] for d in range(START+1,f+1))
            edit = ((f+1,f+count,LEFT),) if count else ()
            plans[key] = prefix+carry.route(f,DUE,((f+1,8),),edit)
            origins[key] = name
    measured, receipt = room.batch("f7111-overlap",MOVIE,START,DUE,plans,old,11200,play)
    results = {}
    for name,tape in measured.items():
        f, prefix, _ = supports[origins[name]]
        assert all(tape[d] == prefix[d] for d in range(START,f+1))
        assert tape[f+1][0x6FC]&128 and tape[f+1][0x1D] == 1
        results[name] = dict(score(tape,f+1), collision_sample=plant_sample(7111,tape[7111]))
    return measured, receipt, results


def first(tape, begin, test):
    return next((f for f in range(begin, DUE+1) if test(tape[f])), None)


def score(tape, after):
    passed = first(tape, after, lambda r: carry.live(r) and carry.x16(r) >= 1267*16)
    capped = first(tape, after, lambda r: carry.live(r) and r[0x57] == CAP)
    safe_cap = first(tape, after, lambda r: safe(r) and r[0x57] == CAP)
    stopped = first(tape, after, lambda r: held(r))
    dry = first(tape, passed, on_dry) if passed is not None else None
    far = first(tape, after, lambda r: safe(r) and footing(r,112,1280,1312))
    source_floor = first(tape, after, source_foot)
    dead = first(tape, after, lambda r: r[0x0E] == 11)
    over = first(tape, after, lambda r: carry.camera(r) > 1216)
    found = first(tape, after, mouth)
    live = [r for f,r in tape.items() if f >= after and carry.live(r)]
    return dict(plant_pass=passed, cap=capped, cap_at=point(capped,tape[capped]) if capped else None,
                safe_cap=safe_cap, first_dry_after_pass=dry, last_brick=far, source_foot=source_floor,
                new_hold=stopped, death=dead, over_camera=over, mouth=found,
                maximum_gap=max((gap(r) for r in live),default=None),
                cap_gap=max((gap(r) for r in live if r[0x57]==CAP),default=None),
                deadline=point(DUE,tape[DUE]),
                early_body_ceiling_x=(carry.x16(tape[after-1])+CAP*(7143-after+1))/16,
                due_ceiling_x=(carry.x16(tape[after-1])+CAP*(DUE-after+1))/16)


def rank(name, result, measured):
    passed = result["plant_pass"]
    cap = result["cap"] or DUE+1
    return (result["mouth"] or DUE+1, -(result["cap_gap"] or 0), cap,
            passed or DUE+1, -carry.x16(measured[name][7143]), name)


def followup(measured, summary, receipt, play):
    eligible = [name for name, item in summary.items() if item["plant_pass"] and item["safe_cap"]
                and (item["cap_gap"] or 0) > 112 and item["first_dry_after_pass"]]
    if not eligible:
        return {}, None, {}, None
    lead = min(eligible, key=lambda name:(summary[name]["first_dry_after_pass"],
                                           -carry.x16(measured[name][summary[name]["first_dry_after_pass"]]),
                                           rank(name,summary[name],measured)))
    tape = measured[lead]
    f = summary[lead]["first_dry_after_pass"]
    fresh = next((d for d in (f+1,f+2,f+3) if d <= DUE and d-1 in tape and
                  on_dry(tape[d-1]) and not tape[d-1][0x0D]&128), None)
    if fresh is None or fresh+1+8 > DUE:
        return {}, None, {}, None
    old = room.candidate(lead, receipt)
    schedules, starts = {}, {}
    for start, length, (kind, launch) in product((fresh, fresh+1), (1,3,8), (("right",RIGHT),("coast",COAST))):
        if not on_dry(tape[start-1]) or tape[start-1][0x0D]&128:
            continue
        name = f"jump{start}-{kind}-a{length}"
        schedules[name] = carry.route(f, DUE, ((start,length),), ((start,start,launch),))
        starts[name] = start
    if not schedules:
        return {}, None, {}, None
    rows, proof = room.batch("pass-to-source",old,f,DUE,schedules,tape,9000,play)
    results = {}
    for name, observed in rows.items():
        assert observed[f] == tape[f] and observed[starts[name]][0x1D] == 1
        results[name] = score(observed,f+1)
    return rows, proof, results, dict(origin=lead, foot=point(f,tape[f]), starts=starts)


def preserve(name, tape, receipt, play, basename):
    movie = room.candidate(name, receipt)
    output = HERE / "candidates" / f"{basename}.fm2"
    if play and not output.exists():
        output.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,output)
    assert carry.digest(output) == carry.digest(movie)
    old = carry.fm2.read_movie(MOVIE)[3]
    new = carry.fm2.read_movie(output)[3]
    assert old[:START] == new[:START] and old[DUE:] == new[DUE:]
    assert all(a[0::2] == b[0::2] for a,b in zip(old,new))
    pinned, proof = source.pin(output, basename, START,DUE,play)
    assert all(pinned[d] == r for d,r in tape.items())
    return dict(case=name, matched=len(tape), movie=output.relative_to(HERE).as_posix(), **proof)


def verify_overlap(tape):
    initial = plant_sample(7111,tape[7111])
    next_check = plant_sample(7113,tape[7113])
    assert initial["counter"] % 2 == next_check["counter"] % 2 == 0
    assert initial["player_box"][2] < initial["plant"]["stored_box"][0]
    assert next_check["player_box"][3] < next_check["plant"]["stored_box"][1]


def down_check(name, tape, receipt, play):
    f = DUE
    if not mouth(tape[f]) or tape[f][0x6FF]:
        return None
    old = room.candidate(name, receipt)
    movie = source.write_movie(old, ((f,carry.DOWN),), OUT / "due-down.fm2")
    replay, proof = source.pin(movie, "due-down",f-1,7240,play)
    assert tape[f-1] == replay[f-1]
    correct = replay[f][0x0E] == 3 and replay[f][0x6FF] == 0 and all(
        replay[d][0x750:0x752] == bytes((47,0)) for d in range(f,f+49))
    return dict(correct=correct, samples=[point(d,replay[d]) for d in (7160,7161,7162,7208)], **proof)


def run(play, native_only):
    roots, old, control = authenticate()
    room.OUT = source.OUT = OUT
    report = dict(control=control)
    supports, report["trim"] = trim(roots,old,play)
    report["roots"] = {name: plant_sample(f, tape[f]) for name,(f,tape,_) in roots.items()}
    measured, receipt, starts = continuation(roots,old,play)
    summary = {name: score(tape,roots[starts[name][0]][0]+1) for name,tape in measured.items()}
    report["second_jump"] = dict(receipt=source.trimmed(receipt), results=summary)
    for name in (name for name in measured if name.endswith("-inherit")):
        f = roots[starts[name][0]][0]
        death = summary[name]["death"]
        assert all(measured[name][d] == roots[starts[name][0]][1][d] for d in range(f+1,(death or f)+1))
    cleared = [name for name,result in summary.items() if result["plant_pass"]]
    if not cleared:
        return report
    best = min(cleared, key=lambda name: rank(name,summary[name],measured))
    tape = measured[best]
    verify_overlap(tape)
    last_crossing = summary[best]["plant_pass"]
    f = roots[starts[best][0]][0]
    report["crossing"] = dict(case=best, samples=[plant_sample(d,tape[d]) for d in
                             (f,f+1,f+2,f+3,last_crossing)],
                             checkpoints=[point(d,tape[d]) for d in (7133,7143,7150,7158,7160)])
    late, late_receipt, scores, follow = followup(measured,summary,receipt,play)
    if late_receipt:
        report["followup"] = dict(follow,receipt=source.trimmed(late_receipt),results=scores)
    early, early_receipt, overlap = early_overlap(supports,old,play)
    report["overlap"] = dict(receipt=source.trimmed(early_receipt),results=overlap)
    faster = [name for name,item in overlap.items() if item["plant_pass"] and item["safe_cap"]
              and rank(name,item,early)[:-1] < rank(best,summary[best],measured)[:-1]]
    due = [(name,tape,receipt) for name,tape in measured.items() if mouth(tape[DUE]) and not tape[DUE][0x6FF]]
    due.extend((name,tape,late_receipt) for name,tape in late.items() if mouth(tape[DUE]) and not tape[DUE][0x6FF])
    due.extend((name,tape,early_receipt) for name,tape in early.items() if mouth(tape[DUE]) and not tape[DUE][0x6FF])
    if not native_only:
        report["pinned"] = preserve(best,measured[best],receipt,play,"second-tall-plant-clearance")
        if faster:
            earliest = min(faster,key=lambda name: rank(name,overlap[name],early))
            report["earliest_pinned"] = preserve(earliest,early[earliest],early_receipt,play,"earlier-tall-plant-clearance")
            verify_overlap(early[earliest])
            checkpoints = (7109,7111,7113,7126,7131,7143,7148,7157,7160)
            report["earliest_pinned"]["samples"] = [plant_sample(d,early[earliest][d]) for d in checkpoints]
        if due:
            report["due_down"] = down_check(*due[0],play)
    return report


STAGES = ("trim", "second_jump", "followup", "overlap")
EVENTS = ("plant_pass", "safe_cap", "first_dry_after_pass", "last_brick", "source_foot",
          "new_hold", "death", "over_camera", "mouth", "cap_gap")


def compact(report):
    details = {}
    for stage in STAGES:
        if stage not in report:
            continue
        data = report[stage]
        details[stage] = {k:v for k,v in data.items() if k != "results"}
        if stage == "trim":
            details[stage]["foot_count"] = sum(r["foot"] is not None for r in data["results"].values())
        else:
            details[stage]["observed"] = {
                event: sorted(Counter(row[event] for row in data["results"].values()
                                      if row[event] is not None).items()) for event in EVENTS
            }
    return {k:v for k,v in report.items() if k not in STAGES} | details


def write_rows(report):
    columns = ("stage", "case", *EVENTS, "f7111_x", "f7111_y", "f7160_x", "f7160_y", "f7160_camera")
    writer = csv.DictWriter(sys.stdout, columns, lineterminator="\n")
    writer.writeheader()
    for stage in STAGES[1:]:
        for name, row in report.get(stage,{}).get("results",{}).items():
            sample = row.get("collision_sample",{})
            writer.writerow(dict(stage=stage,case=name,**{k:row[k] for k in EVENTS},
                                 f7111_x=sample.get("x"),f7111_y=sample.get("y"),
                                 **{f"f7160_{k}":row["deadline"][k] for k in ("x","y","camera")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true", help="Run missing original-stock NES playback")
    parser.add_argument("--native-only", action="store_true", help="Stop after measured native results")
    parser.add_argument("--csv", action="store_true", help="Print one row per tested continuation")
    args = parser.parse_args()
    result = run(args.play,args.native_only)
    if args.csv:
        write_rows(result)
    else:
        print(json.dumps(compact(result),indent=2))
