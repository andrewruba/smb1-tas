#!/usr/bin/env python3
"""Carry the earlier wide 4-2 release through the running head check."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E536"
E449 = HERE.parent / "E449-four-two-complete-later-strip-phases"
E525 = HERE.parent / "E525-four-two-joint-low-brick-prep"
E535 = HERE.parent / "E535-four-two-wide-lift-preparation"
LAUNCH, BRIDGE, SHORE, END = 6972, 6982, 7044, 7056
RB, A, GAP, CAP = 65, 128, 131, 40
DATES = {"control-6925":(6941,6964),"control-6926":(6942,6965)}

spec = spec_from_file_location("e535", E535/"lift.py")
older = module_from_spec(spec)
spec.loader.exec_module(older)
carry, floor, window, prior = older.carry, older.floor, older.window, older.prior


def origins():
    proof = carry.load(E449/"evidence-after-hold.json")
    batch = OUT.parent/"E449/after-hold"
    receipt = carry.load(batch/"run.json")
    trace_sha = carry.digest(batch/"trace.csv")
    assert receipt["status"] == "complete" and receipt["counters"] == proof["counters"]
    assert trace_sha == proof["trace_sha256"] == receipt["outputs_sha256"]["trace.csv"]
    tapes = {label:{} for label in DATES}
    for label, f, row in carry.observed(batch):
        if label in tapes:
            tapes[label][f] = row
    heads, control_notes = {}, {}
    for label, (contact, held) in DATES.items():
        tape = tapes[label]
        movie = batch/"candidates"/f"{label}.fm2"
        digest = carry.digest(movie)
        assert digest == receipt["candidate_sha256"][movie.name]
        row = tape[held]
        assert (carry.x16(row),row[0x57],row[0xce],row[0x1d],row[0x785],row[0x490],carry.camera(row)) == (
            14028,24,176,0,1,255,745)
        assert tape[contact][0x57] == 0 and tape[contact][0x785] == 16
        grid = {x:floor.tile(row,x,144) for x in (848,864,880,896,912)}
        assert list(grid.values()) == [0,0xc0,0xc1,0xc0,0]
        assert all(floor.tile(row,x,208) == 0x54 for x in (864,880,896))
        matched = 0
        for f in range(held+1,LAUNCH):
            x,motion = window.motion(tape[f-1])
            after = prior.trajectory(True,False,motion,tape[f][0x6fc])
            assert (x+after[0],after) == window.motion(tape[f])
            assert tape[f][0xce] == 176 and tape[f][0x1d] == 0
            assert carry.camera(tape[f])-carry.camera(tape[f-1]) == (x+after[0])//16-x//16
            matched += 1
        pin = None
        if label == proof["pinned"]["control"]:
            archive = OUT.parent/"E449"/f"pin-{label}"
            rows,pin = carry.pin_samples(movie,archive)
            assert pin == proof["pinned"]["recordings"][label]["trace_sha256"]
            assert all(rows[f] == tape[f] for f in rows.keys() & tape.keys())
        heads[label] = movie,tape,grid
        control_notes[label] = dict(movie_sha256=digest,fceux_sha256=pin,first_contact=carry.pose(contact,tape[contact]),
                                    last_hold=carry.pose(held,row),matched_ground_updates=matched)
    assert heads["control-6925"][2] == heads["control-6926"][2]
    return heads,dict(archive_sha256=trace_sha,origins=control_notes)


def model(heads, launch=LAUNCH, budget=4_000_000):
    e535 = carry.load(E535/"evidence.json")
    e525 = carry.load(E525/"evidence.json")
    earlier = e535["edge_bound"]
    assert earlier["max_incoming_x16"] == 14457
    work, results = 0, {}
    for label,(_,tape,grid) in heads.items():
        _,held = DATES[label]
        x,motion = window.motion(tape[held])
        grounded = {(GAP,motion):(x,label,())}
        for f in range(held+1,launch):
            grounded,work = older.step(grounded,None,grid,True,False,work)
        local = {}
        for duration in (5,6,7):
            arc = older.jump_arc(launch,duration)
            air = grounded
            incoming = None
            for f in range(launch,BRIDGE+1):
                air,work = older.step(air,arc[f],grid,f==launch,f==launch,work)
                if f == launch+7:
                    incoming = max((item[0] for item in air.values()),default=None)
            chosen = max(air.items(),key=lambda item:(item[1][0],item[0][1][0]),default=None)
            if chosen is not None:
                (gap,after),(last,_,inputs) = chosen
                local[duration] = dict(x16=last,gap=gap,raw=after[0],pads=inputs,head_max_x16=incoming)
        results[label] = local
    assert work <= budget
    return results,dict(checks=work,earlier_e535=earlier,excluded_e525_bridge=e525["short_lead"]["samples"]["6982"])


def qualify(heads,model_results,launch=LAUNCH,budget=15_000,stage=""):
    guide = carry.load(E535/"evidence.json")["e472_controls"]["x746"]["shore"]
    receipt_count = 0
    batches, contenders = {}, []
    for label, (movie,expected,_) in heads.items():
        duration_cases = model_results[label]
        _,held = DATES[label]
        names, predicted = {}, {}
        for duration,recipe in duration_cases.items():
            if recipe["raw"] != CAP or recipe["head_max_x16"] < 904*16:
                continue
            pads = [*recipe["pads"],*([RB]*(END-BRIDGE))]
            for f in range(launch,launch+duration):
                pads[f-held-1] |= A
            name = f"a{duration}"
            names[name] = tuple(map(window.controller_text,pads))
            predicted[name] = recipe
        if not names:
            continue
        carry.OUT = OUT
        job = carry.job_for(movie,held,END,names.items(),((held,END),))
        receipt_count += job["limits"]["max_emulated_frames"]
        assert receipt_count <= budget
        rows,proof = carry.batch(stage+label,movie,job,True)
        unchanged = rows.pop("baseline")
        assert all(unchanged[f] == expected[f] for f in unchanged.keys() & expected.keys())
        observed = {}
        for name,tape in rows.items():
            recipe = predicted[name]
            assert carry.x16(tape[BRIDGE]) == recipe["x16"]
            assert tape[BRIDGE][0x57] == recipe["raw"] and carry.camera(tape[BRIDGE]) == recipe["x16"]//16-GAP
            d = next((f for f in range(BRIDGE+1,7030) if older.lift_top(tape[f])),None)
            landing = next((f for f in range(7000,END+1) if carry.live(tape[f]) and tape[f][0x1d] == 0 and tape[f][0xce] == 176
                            and carry.x16(tape[f]) >= 996*16),None)
            row = tape[SHORE]
            x,y,speed,gap,state,_ = prior.mark(row)
            real = carry.live(row) and (y,speed,state) == (176,CAP,0) and gap == GAP
            observed[name] = dict(head=carry.pose(launch+7,tape[launch+7]),bridge=carry.pose(BRIDGE,tape[BRIDGE]),
                                  lift=carry.pose(d,tape[d]) if d else None,first_shore=landing,
                                  shore=carry.pose(SHORE,row),dry=real)
            if real and x > int(guide["x"]*16):
                contenders.append((x,-(landing or END),-(d or END),launch,label,name,proof,tape,observed[name]))
        batches[label] = dict(receipt={k:v for k,v in proof.items() if k!="candidates"},cases=observed)
    return batches,contenders


def retain(contenders):
    if contenders:
        _,_,_,launch,label,name,proof,tape,points = max(contenders,key=lambda row:row[:6])
        movie = OUT/proof["batch"]/"candidates"/f"{name}.fm2"
        digest = carry.digest(movie)
        assert digest == proof["candidates"][movie.name]
        window.OUT,window.FIRST,window.LAST = OUT,DATES[label][1],END
        rows,sha = window.pin(movie,f"earlier-wide-lift-{launch}-{name}")
        assert rows == tape
        candidate = HERE/"candidates/earlier-wide-lift.fm2"
        candidate.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,candidate)
        return dict(movie=candidate.relative_to(HERE).as_posix(),movie_sha256=digest,trace_sha256=sha,
                    matches=len(rows),origin=label,launch=launch,case=name,points=points,
                    cap_projection_7152=carry.x16(rows[SHORE])/16+108*2.5)
    return None


def run():
    heads, authenticated = origins()
    prep, modeled = model(heads)
    native, candidates = qualify(heads,prep)
    earlier = {label:pose for label,pose in heads.items() if DATES[label][1] == 6964}
    late_shapes, earlier_model = model(earlier,6971,2_000_000)
    earlier_native, earlier_candidates = qualify(earlier,late_shapes,6971,7_500,"earlier-")
    pin = retain(candidates+earlier_candidates)
    return dict(authenticated=authenticated,model=dict(modeled,by_origin=prep),native=native,pinned=pin,
                earlier_head=dict(model=dict(earlier_model,by_origin=late_shapes),native=earlier_native))


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
