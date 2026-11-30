#!/usr/bin/env python3
"""Compare full-speed stock 4-2 floor phases at the late running jump."""

from collections import Counter
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E525"
E516 = HERE.parent / "E516-four-two-capped-head-recovery"
E520 = HERE.parent / "E520-four-two-later-running-floor-hop"
E521 = HERE.parent / "E521-four-two-low-brick-running-pace"
SHELF, DEPART, STOP, FLOOR, HOLD, SHORE, END = 6926, 6929, 6938, 6949, 6953, 7055, 7059
CAP, HEAD_LIMIT, GAP = 40, 904*16, 123
B, RB, BOTH, A = 64, 65, 67, 128

spec = spec_from_file_location("e516", E516 / "coast.py")
old = module_from_spec(spec)
spec.loader.exec_module(old)
carry, window, physics, floor, masks = old.carry, old.window, old.prior, old.floor, old.masks


@cache
def transitions(grounded, jumping, motion):
    observed = {}
    for pad in sorted(window.choices(grounded and not jumping).values(), key=lambda p:(p!=RB,p)):
        after = physics.trajectory(grounded,jumping,motion,pad)
        if after[0] >= 0:
            observed.setdefault(after,pad)
    return tuple(observed.items())


def measured_floor(control):
    for f in range(FLOOR,HOLD+19):
        row = control[f]
        assert carry.live(row) and (row[0xce],row[0x1d],row[0x490]) == (176,0,255)
        assert floor.tile(row,896,144) == 0xc0 and floor.tile(row,896,208) == 0x54
        if f <= FLOOR:
            continue
        x, motion = window.motion(control[f-1])
        moved = physics.trajectory(True,False,motion,row[0x6fc])
        assert (x+moved[0],moved) == window.motion(row)
        scroll = 0 if row[0x785] else (x+moved[0])//16-x//16
        assert carry.camera(row)-carry.camera(control[f-1]) == scroll


def pre_reset(begin):
    phases = begin
    checks, layers = 0, {}
    for f in range(SHELF+1,STOP+1):
        following = {}
        for (x,motion),(name,pad_history) in phases.items():
            for after,pad in transitions(f<=DEPART,False,motion):
                checks += 1
                end = x + after[0]
                if end + CAP*(STOP-f) < 851*16 or f == DEPART and end < 829*16:
                    continue
                assert f == STOP or end < 851*16
                following.setdefault((end,after),(name,pad_history+(pad,)))
        phases = following
        layers[f] = len(phases)
        assert len(phases) <= 250_000 and checks <= 25_000_000
    observations, prefixes, cameras = {}, {}, Counter()
    for (x,motion),(root,buttons) in phases.items():
        cam = x//16-112
        assert cam in (739,740)
        _, dry = old.e500.recover(cam,x-16,old.e500.bump_state(motion))
        x_floor,state = dry[FLOOR]
        key = cam,x_floor,state
        if key not in observations:
            label = len(observations)
            observations[key] = label
            prefixes[label] = dict(root=root,pads=buttons,first_floor_x16=x_floor,first_floor_camera=cam)
        cameras[cam] += 1
        checks += len(dry)
    previous = carry.load(E516/"evidence.json")["second_strip"]
    assert dict(cameras) == {int(k):v for k,v in previous["cameras"].items()}
    assert len(observations) == previous["exact"]["distinct_floors"]
    return observations,prefixes,dict(checks=checks,layers=layers,floor_states=len(observations))


def advance(states, frame, grounded, jumping, checks):
    following = {}
    for (reference,motion),(x,root,path) in states.items():
        if jumping and motion[2] < 25:
            continue
        for after,pad in transitions(grounded,jumping,motion):
            checks += 1
            moved = x + after[0]
            camera_or_gap = moved//16-reference if frame == HOLD else reference
            if frame >= HOLD and camera_or_gap < GAP:
                continue
            key = camera_or_gap,after
            if key not in following or moved > following[key][0]:
                following[key] = moved,root,path+bytes((pad,))
    assert checks <= 25_000_000 and len(following) <= 250_000
    return following,checks


def exact(observations, prefixes, control):
    active = {}
    for (cam,x,motion),root in observations.items():
        key = cam,motion
        if key not in active or x > active[key][0]:
            active[key] = x,root,b""
    work, leaders, good = 0, {}, []
    for f in range(FLOOR+1,6969):
        if f >= 6965:
            air, work = advance(active,f,True,True,work)
            for date in range(f+1,f+8):
                air,work = advance(air,date,False,False,work)
            (gap,motion),(end,root,path) = max(air.items(),key=lambda item:(item[1][0],item[0][0],item[0][1][0]))
            dx = end-carry.x16(control[f+7])
            leader = dict(launch=f,head_frame=f+7,x16=end,dx16=dx,gap=gap,motion=motion,seed=prefixes[root],
                          pads=list(path),head_states=len(air))
            leaders[f] = leader
            if end >= HEAD_LIMIT and (dx,gap) > (0,GAP) and motion[0] == 40:
                good.append(leader)
        active,work = advance(active,f,True,False,work)
    return sorted(good,key=lambda row:(row["dx16"],row["gap"]),reverse=True)[:2],dict(checks=work,leaders=leaders)


def native_shore(leaders, control):
    if not leaders:
        return None
    named = {}
    for i, (leader,length) in enumerate(product(leaders,(15,17,19,21))):
        prefix = (*leader["seed"]["pads"],B,BOTH,*([RB]*9),*leader["pads"])
        pads = [RB]*(END-old.START)
        pads[:len(prefix)] = prefix
        launch = leader["launch"]
        for f in range(launch,launch+length):
            pads[f-old.START-1] |= A
        named[f"lead{i}-j{launch}-a{length}"] = masks(pads)
    carry.OUT = OUT
    job = carry.job_for(old.MOVIE,old.START,END,named.items(),((old.START,END),))
    assert len(named) <= 8 and job["limits"]["max_emulated_frames"] <= 8_900
    native, receipt = carry.batch("shore",old.MOVIE,job,True)
    baseline = native.pop("baseline")
    assert all(baseline[f] == row for f,row in control.items() if f in baseline)
    viable = {}
    for name,tape in native.items():
        x,y,speed,gap,state,_ = physics.mark(tape[SHORE])
        if carry.live(tape[SHORE]) and (y,speed,state) == (176,40,0) and gap >= GAP and (x,gap) > (carry.x16(control[SHORE]),GAP):
            viable[name] = x,gap
    selected = None
    if viable:
        best = max(viable,key=viable.get)
        movie = OUT/"shore/candidates"/f"{best}.fm2"
        assert carry.digest(movie) == receipt["candidates"][movie.name]
        window.OUT,window.FIRST,window.LAST = OUT,old.START,END
        samples,sha = window.pin(movie,"joint-shore")
        assert samples == native[best]
        retained = HERE/"candidates/joint-shore.fm2"
        retained.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,retained)
        selected = dict(movie=retained.relative_to(HERE).as_posix(),movie_sha256=carry.digest(retained),
                        trace_sha256=sha,matches=len(samples),shore=carry.pose(SHORE,samples[SHORE]))
    receipt.pop("candidates")
    return dict(receipt=receipt,qualifies=viable,pinned=selected)


def native_short(leader, control):
    if leader["x16"] <= 901*16+10:
        return None
    prefix = (*leader["seed"]["pads"],B,BOTH,*([RB]*9),*leader["pads"])
    pads = [RB]*(END-old.START)
    pads[:len(prefix)] = prefix
    for f in range(6965,6969):
        pads[f-old.START-1] |= A
    carry.OUT = OUT
    job = carry.job_for(old.MOVIE,old.START,END,[("wider-short",masks(pads))],((old.START,END),))
    assert job["limits"]["max_emulated_frames"] <= 7_400
    data,receipt = carry.batch("exact-short",old.MOVIE,job,True)
    base = data.pop("baseline")
    assert all(base[f] == row for f,row in control.items() if f in base)
    rows = data["wider-short"]
    assert carry.x16(rows[6972]) == leader["x16"]
    assert all(rows[f][0x784] != 16 for f in range(6971,6980))
    first_side = next((f for f in range(6980,7000) if rows[f][0x785] == 16 and rows[f][0x57] == 0),None)
    wanted = sorted({6964,6972,6973,6982,6983,6984,6985,7055} | ({first_side} if first_side else set()))
    result = dict(samples={f:carry.pose(f,rows[f]) for f in wanted},first_side=first_side,pinned=None)
    if carry.x16(rows[6982]) > 926*16+10 and carry.live(rows[6982]) and rows[6982][0x57] == 40:
        movie = OUT/"exact-short/candidates/wider-short.fm2"
        assert carry.digest(movie) == receipt["candidates"][movie.name]
        window.OUT,window.FIRST,window.LAST = OUT,old.START,END
        fceux,sha = window.pin(movie,"wider-short")
        assert fceux == rows
        retained = HERE/"candidates/earlier-two-sixteenths.fm2"
        retained.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,retained)
        result["pinned"] = dict(movie=retained.relative_to(HERE).as_posix(),movie_sha256=carry.digest(retained),
                                trace_sha256=sha,matches=len(fceux))
    receipt.pop("candidates")
    return dict(receipt=receipt,**result)


def re_press():
    first = 6972
    archive = OUT.parent/"E520/e512"
    receipt = carry.load(archive/"run.json")
    label = "j6965-a4-left"
    movie = archive/"candidates"/f"{label}.fm2"
    archive_hash = carry.digest(archive/"trace.csv")
    old_proof = carry.load(E520/"evidence.json")["opening"]["E512"]["receipt"]
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert archive_hash == receipt["outputs_sha256"]["trace.csv"] == old_proof["trace_sha256"]
    assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
    baseline = {f:ram for n,f,ram in carry.observed(archive) if n == label and first <= f <= END}
    assert (carry.x16(baseline[first]),baseline[first][0xce],baseline[first][0x709],baseline[first][0x70a]) == (
        14426,142,144,144)
    named = {}
    for release, direction in product((6990,6994),(carry.RIGHT,carry.NEUTRAL)):
        pads = [line.split("|")[2] for line in movie.read_text().splitlines() if line.startswith("|")][first:END]
        for f in range(first+1,release+1):
            pads[f-first-1] = direction[:-1]+"A"
        named[f"to{release}-{'run' if direction==carry.RIGHT else 'coast'}"] = tuple(pads)
    carry.OUT = OUT
    job = carry.job_for(movie,first,END,named.items(),((first,END),))
    assert job["limits"]["max_emulated_frames"] <= 7_600
    actual,proof = carry.batch("re-press",movie,job,True)
    assert actual.pop("baseline") == baseline
    fields = (0xce,0x9f,0x416,0x433,0x709,0x70a,0x1d,0x785,0x490)
    divergence = {}
    for name,tape in actual.items():
        assert all(all(tape[f][i] == baseline[f][i] for i in fields) for f in range(first,END+1))
        x = next((f for f in range(first,END+1) if carry.x16(tape[f]) != carry.x16(baseline[f])),None)
        cam = next((f for f in range(first,END+1) if carry.camera(tape[f]) != carry.camera(baseline[f])),None)
        divergence[name] = dict(first_x=x,first_camera=cam)
    slot = next(i for i in range(5) if baseline[6983][0x0f+i] and baseline[6983][0x16+i] == 0x27)
    diagnostics = {f: dict(carry.pose(f,baseline[f]),lift_top=baseline[f][0xcf+slot]-32,
                           fall_force=baseline[f][0x709]) for f in (6973,6982,6983,6990,6994,7055)}
    proof.pop("candidates")
    return dict(archive_sha256=archive_hash,control_movie_sha256=carry.digest(movie),
                receipt=proof,matched_vertical_paths=len(actual),divergence=divergence,observations=diagnostics)


def run():
    control, origins, proof = old.roots()
    measured_floor(control)
    pinned_516 = E516/"candidates/held-sixteenth.fm2"
    secondary, sha = carry.pin_samples(pinned_516,OUT.parent/"E516/fceux-held-sixteenth")
    assert sha == carry.load(E516/"evidence.json")["held_diagnostic"]["trace_sha256"]
    measured_floor(secondary)
    initial, phase = old.air(origins,control)
    floors,prefixes, prep = pre_reset(initial)
    leaders, model = exact(floors,prefixes,control)
    assert prep["checks"]+model["checks"] <= 25_000_000
    return dict(controls=proof,second_pinned_sha256=sha,coast_phases=len(phase["distinct_forces"]),
                prep=prep,head=model,shore=native_shore(leaders,control),short_jump=re_press(),
                short_lead=native_short(model["leaders"][6965],control))


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
