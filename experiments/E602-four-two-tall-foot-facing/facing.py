#!/usr/bin/env python3
"""Carry the stock tall-pipe facing into the actual wide source approach."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPS = HERE.parent
OUT = ROOT/"local/experiments/E602"
E596 = EXPS/"E596-four-two-wide-direct-tall-graft"
spec = spec_from_file_location("later_tall",E596/"wide_tall.py")
wide = module_from_spec(spec)
spec.loader.exec_module(wide)
carry, source, room, brake = wide.carry, wide.source,wide.room,wide.brake
from shore_roll import maturity

TALL, FLOOR, EARLY, ENTRY, END = 7113,7151,7160,7161,7240
GATE_X, GAP = 1348*16,133


def read_parent():
    early = carry.load(E596/"evidence.json")["pinned"]
    movie = E596/early["movie"]
    rows,sha = carry.pin_samples(movie,wide.OUT/"fceux-wide-direct-source-offscreen")
    assert (carry.digest(movie),sha)==(early["movie_sha256"],early["trace_sha256"])
    assert all(carry.digest(source.GAME_DIR/p)==h for p,h in source.GAME_SOURCE.items())
    assert (carry.x16(rows[TALL]),carry.x16(rows[TALL+1]),carry.x16(rows[FLOOR]))==(19808,19848,21328)
    assert wide.footing(rows[TALL],64,1248,1280) and wide.footing(rows[TALL+1],64,1248,1280)
    assert wide.footing(rows[FLOOR],128,1344,1376) and wide.gap(rows[FLOOR])==GAP
    assert (rows[7159][0x57],rows[EARLY][0x57],rows[EARLY][0x6ff],rows[ENTRY][0x6ff])==(18,16,1,0)
    points = {f:carry.pose(f,rows[f]) for f in (7053,TALL,TALL+1,FLOOR,7159,EARLY,ENTRY,7236)}
    return movie,rows,dict(movie_sha256=carry.digest(movie),trace_sha256=sha,points=points)


def validate_floor(rows, end):
    terrain = maturity.recovery.terrain(rows[FLOOR])
    assert all(maturity.recovery.terrain(rows[f])==terrain for f in range(FLOOR,end+1))
    probe = maturity.recovery.collision_model(terrain)
    root = rows[FLOOR]
    for x in range(1332,1357):
        shove,vertical,pipe,mask = probe(x*16,40,1,maturity.recovery.vstate(root))
        assert (shove,vertical[0],vertical[-1],pipe,mask)==(0,128,0,x>=1348,255)
    for f in range(FLOOR,end+1):
        r = rows[f]
        assert tuple(r[a] for a in (0xce,0x1d,0x9f,0x490,0x785,0x3a1,0x723))==(128,0,0,255,0,0,0)
        assert r[0x750:0x752]==bytes((47,0)) and not source.source_plant(r)
        if f<=FLOOR:
            continue
        old = rows[f-1]
        after = brake.step(brake.movement(old),*brake.input_class(r[0x6fc],True,True))
        assert after==brake.movement(r) and carry.x16(old)+after[0]==carry.x16(r)
        whole = carry.x16(r)//16-carry.x16(old)//16
        assert (r[0x6ff],carry.camera(r))==(whole,carry.camera(old)+whole)
    return end-FLOOR


def minimum_extra(rows):
    brake.BRANCH,brake.DEADLINE,brake.CAMERA_LIMIT,brake.MAX_EXTRA = FLOOR,EARLY,1216,32
    brake.pace_possible.cache_clear()
    q = brake.scan(rows)
    return dict(evaluations=q["evaluations"],gate=q["deadlines"][-1],leaders=q["leaders"])


def native(movie, rows):
    pads = room.pads(movie)
    schedules = {}
    for prep,(name,takeoff),coast in product((".L......",".L....B."),
                                            (("east","R.....BA"),("coast","......BA"),("left",".L....BA")),
                                            (False,True)):
        seq = [pads[f] for f in range(TALL+1,7154)]
        seq[0] = prep
        seq[1] = takeoff
        if coast:
            seq[2] = "......BA"
        schedules[f"prepare-{int('B' in prep)}-{name}-coast{int(coast)}"] = tuple(seq)
    room.OUT = OUT
    notes,receipt = room.batch("handoff",movie,TALL,7153,schedules,rows,8_000,True)
    proof = {}
    ledgers = {}
    for label,tape in notes.items():
        candidate = OUT/"handoff/candidates"/f"{label}.fm2"
        assert carry.digest(candidate)==receipt["candidates"][candidate.name]
        ledgers[label] = candidate,tape
        assert tape[TALL]==rows[TALL]
        assert (carry.x16(tape[TALL+1]),tape[TALL+1][0x57],tape[TALL+1][0x33]) == (19848,40,2)
        assert (tape[TALL+2][0x1d],tape[TALL+2][0x33])==(1,2)
        proof[label] = dict(points={f:carry.pose(f,tape[f]) for f in (TALL+1,TALL+2,7150,FLOOR,7153)})
    receipt.pop("candidates")
    return ledgers,dict(receipt=receipt,observed=proof)


def compare(rows, ledgers):
    observed,checks = {},0
    grouped = {}
    good = {}
    notes = {"incumbent":rows}
    for label,(_,samples) in ledgers.items():
        if not (wide.footing(samples[FLOOR],128,1344,1376) and wide.gap(samples[FLOOR])==GAP
                and not source.source_plant(samples[FLOOR]) and samples[FLOOR][0x33]==2):
            continue
        key = carry.x16(samples[FLOOR]),brake.movement(samples[FLOOR]),wide.gap(samples[FLOOR])
        grouped.setdefault(key,label)
    for label in grouped.values():
        notes[label] = ledgers[label][1]
    for label,tape in notes.items():
        checked = validate_floor(tape,ENTRY if label=="incumbent" else 7153)
        missing = minimum_extra(tape)
        checks += missing["evaluations"]
        reports = {}
        for camera in (1215,1216):
            leads,proof = maturity.scan(tape,camera)
            checks += proof["moves"]
            reports[camera] = dict(layers=proof["layers"],moves=proof["moves"],
                                   leaders={f:maturity.projection(result) for f,result in leads.items()})
            if label!="incumbent":
                for f,result in leads.items():
                    good[label,camera,f] = result
        observed[label] = dict(floor=carry.pose(FLOOR,tape[FLOOR]),matched=checked,minimum=missing,brakes=reports)
    assert checks<=1_000_000
    return observed,checks,good


def choose(observed, results):
    nominees = []
    for (name,limit,date), result in results.items():
        p = maturity.projection(result)
        base = observed["incumbent"]["brakes"][limit]["leaders"].get(ENTRY)
        if date==EARLY or (base and (p["x7159"],-p["raw7159"])>(base["x7159"],-base["raw7159"])):
            nominees.append((date,limit,-p["x7159"],p["raw7159"],name,result))
    return min(nominees) if nominees else None


def pin(choice, ledgers):
    if not choice:
        return None
    date, limit, _, _, name, result = choice
    original,tape = ledgers[name]
    projection = maturity.projection(result)
    assignments = dict(enumerate(projection["inputs"],FLOOR+1))
    if date==EARLY:
        assignments[ENTRY] = "........"
    target = OUT/"early-tall-facing.fm2"
    source.write_movie(original,sorted(assignments.items()),target)
    source.OUT = OUT
    rows,proof = source.pin(target,"earlier-tall-facing",TALL,END,True)
    assert all(rows[f]==tape[f] for f in range(TALL,FLOOR+1))
    r = rows[date]
    assert (r[0x0e],r[0x6ff],carry.x16(r)/16,r[0x57]) == (3,0,projection["latch_x"],projection["latch_raw"])
    assert (carry.x16(rows[7159])/16,rows[7159][0x57])==(projection["x7159"],projection["raw7159"])
    if date==ENTRY:
        assert (carry.x16(rows[EARLY])/16,rows[EARLY][0x57])==(projection["x7160"],projection["raw7160"])
    assert carry.camera(r)<=limit
    assert all(rows[f][0x750:0x752]==bytes((47,0)) and carry.camera(rows[f])==carry.camera(r)
               for f in range(date,date+49))
    entry = next(f for f in range(date+1,END+1) if carry.live(rows[f]) and carry.camera(rows[f])==0)
    selected = HERE/"candidates/earlier-tall-facing.fm2"
    selected.parent.mkdir(exist_ok=True)
    shutil.copyfile(target,selected)
    points = {f:carry.pose(f,rows[f]) for f in (TALL,TALL+1,TALL+2,FLOOR,7159,EARLY,ENTRY,entry)}
    return dict(name=name,camera_limit=limit,movie=selected.relative_to(HERE).as_posix(),
                latch=carry.pose(date,r),room=entry,projection=projection,points=points,
                matching_native=FLOOR-TALL+1,original_start_samples=len(rows),**proof)


def run():
    movie,rows,auth = read_parent()
    ledgers,takes = native(movie,rows)
    comparison,total,leaders = compare(rows,ledgers)
    return dict(authenticated=auth,handoff=takes,dry_brakes=comparison,model_checks=total,
                pinned=pin(choose(comparison,leaders),ledgers))


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
