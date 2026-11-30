#!/usr/bin/env python3
"""Use the last actual catwalk footing for a later stock NES 4-2 jump."""

import argparse
from collections import Counter
import importlib.util
from itertools import product
import json
from pathlib import Path
import shutil
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E605"
FIRST, TAKEOFF, STAIR_HORIZON, TURN, FINISH = 7464, 7467, 7526, 7615, 7661
A, B, R, L, CAP = 128, 64, 1, 2, 40
RB = R|B

spec = importlib.util.spec_from_file_location(
    "last_catwalk_parent", EXP / "E600-four-two-catwalk-dry-stair-carry/dry_stair.py")
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
carry, stairs, earlier = parent.carry, parent.stairs, parent.earlier
earlier.OUT = carry.OUT = OUT
falls = earlier.turn.envelope.falls
profiles = {falls.signature(value):value for value in (0,248)}


class Route(NamedTuple):
    pads: tuple
    tape: dict
    footing: int


def at(f, pose):
    phase = profiles[falls.signature(pose.fraction)] if pose.y==32 and not pose.state else None
    return parent.describe(f,pose) | dict(dry_profile=phase)


def authenticate():
    _, roots, catwalk = parent.authenticate()
    movie, before = roots[32]
    e579 = EXP / "E579-four-two-earlier-west-offset-turn/candidates/earlier-offset-support.fm2"
    return_tape, trace = carry.pin_samples(e579,LOCAL / "E579/fceux-earlier-offset-support-minimal")
    assert all(a[::2]==b[::2] for a,b in zip(carry.fm2.read_movie(movie)[3],
                                              carry.fm2.read_movie(e579)[3],strict=True))
    assert before[7466][0x6fc]&A and before[7466][0x416]==0
    assert parent.cap_at(7466)==8913 and stairs.pose(before[FIRST]).x==8833
    assert (carry.x16(return_tape[7641]),return_tape[7641][0xce],return_tape[7641][0x490])==(15328,52,255)
    assert (carry.x16(return_tape[7660]),return_tape[7660][0xce],return_tape[7660][0x57])==(14969,128,232)
    for f in range(TURN+1,7661):
        assert stairs.wall.step(stairs.pose(return_tape[f-1]),return_tape[f][0x6fc])==stairs.pose(return_tape[f])
    terrain = stairs.wall.solid
    assert terrain(559,64) and not terrain(560,64)
    assert terrain(688,144) and not terrain(687,144)
    assert terrain(768,64) and not terrain(767,64)
    return movie,before,return_tape,dict(e600=catwalk,e579_trace_sha256=trace,
                  e579_saved_support=carry.pose(7660,return_tape[7660]),
                  e579_last_side=carry.pose(7641,return_tape[7641]))


def stair_grid(samples):
    begins = {}
    for buttons in product((RB,B,L|B),repeat=2):
        p = stairs.pose(samples[FIRST])
        route = {FIRST:p}
        for f,pad in enumerate(buttons,FIRST+1):
            p = stairs.wall.step(p,pad)
            route[f] = p
        deficit = parent.cap_at(7466)-p.x
        if 2<=deficit<=8 and p.state==0 and p.y==32 and not p.previous_a:
            begins[buttons] = route
    assert begins
    approaches,all_cases,counts,checks = {},{},Counter(),0
    for (prep,route),hold in product(begins.items(),range(1,33)):
        p = route[7466]
        measured = route.copy()
        pads = list(prep)
        for f in range(TAKEOFF,STAIR_HORIZON+1):
            pad = RB|A if f<TAKEOFF+hold else RB
            p = stairs.wall.step(p,pad)
            pads.append(pad)
            measured[f] = p
            checks += 1
            if f==TAKEOFF:
                assert p.state==1 and p.fraction==0
            if f>TAKEOFF and not p.state:
                item = Route(tuple(pads),measured,f)
                key = prep,hold
                all_cases[key] = item
                counts[f"Y{p.y}"]+=1
                if p.y==96 and p.motion[0]==40 and f<=7524 and 2<=parent.cap_at(f)-p.x<=8:
                    approaches.setdefault((f,p),item)
                break
        else:
            counts["airborne_at_horizon"]+=1
    assert checks<=22_000 and sum(counts.values())==len(begins)*32
    ranking = lambda item:(parent.cap_at(item[0][0])-item[0][1].x,item[0][0],item[0][1].fraction)
    leaders = [item[1] for item in sorted(approaches.items(),key=ranking)[:4]]
    nearest = leaders[0] if leaders else min(all_cases.values(),key=lambda c:(
        parent.cap_at(c.footing)-c.tape[c.footing].x,c.tape[c.footing].y,c.footing))
    return leaders,nearest,dict(checks=checks,prep_pairs=len(begins),first_support_counts=dict(counts),
                  retained_stair_states=len(approaches),
                  leaders=[at(r.footing,r.tape[r.footing]) for r in leaders],
                  last_feet={"/".join(map(earlier.mask,key)):at(7466,r[7466]) for key,r in begins.items()})


def roof_grid(leaders,budget):
    roof,counts = {},Counter()
    for r in leaders:
        for wait,hold in product(range(1,4),range(10,33)):
            start = r.footing
            takeoff = start+wait
            p = r.tape[start]
            route = r.tape.copy()
            inputs = list(r.pads)
            first = None
            for f in range(start+1,TURN+1):
                if f==takeoff and (p.state or p.previous_a or p.y!=96):
                    break
                pad = RB|A if takeoff<=f<takeoff+hold else RB
                p = stairs.wall.step(p,pad)
                budget[0]+=1
                assert budget[0]<=150_000
                inputs.append(pad)
                route[f] = p
                if f>takeoff and not p.state and first is None:
                    if p.y!=32 or p.x<756*16 or p.motion[0]!=CAP:
                        counts[f"first_Y{p.y}"]+=1
                        break
                    first = f
            else:
                if first and p.state==0 and p.y==32 and 2<=parent.cap_at(TURN)-p.x<=8 and p.motion[0]==CAP:
                    counts["cap_main_roof"]+=1
                    phase = profiles[falls.signature(p.fraction)]
                    key = parent.cap_at(TURN)-p.x,phase
                    roof.setdefault(key,Route(tuple(inputs),route,first))
                else:
                    counts["no_cap_roof"]+=1
    return roof,dict(completed=dict(counts),distinct_offset_phase=len(roof))


def phase_match(route,target,budget):
    # The two grounded preparation rows define the intended X shift.
    # Vary only rows which are already at full pace before and after.
    levels = {False:[],True:[]}
    for f in range(TAKEOFF+1,TURN+1):
        old, now = (route.tape[k] for k in (f-1,f))
        if old.motion[0]==now.motion[0]==CAP and old.sides==now.sides==3:
            levels[bool(old.state)].append(f)
    window = set(levels[False][:16]+levels[True][:16])
    states = {route.tape[FIRST]:()}
    for f,pad in enumerate(route.pads,FIRST+1):
        following = {}
        for old,history in states.items():
            for action in ((pad,pad&~R) if f in window else (pad,)):
                p = stairs.wall.step(old,action)
                budget[0]+=1
                assert budget[0]<=150_000
                kept = route.tape[f]
                if p[:2]!=kept[:2] or p.motion[0]!=kept.motion[0] or p[3:]!=kept[3:]:
                    continue
                edits = history+((f,) if action!=pad else ())
                if p not in following or (len(edits),edits)<(len(following[p]),following[p]):
                    following[p]=edits
        states=following
        assert route.tape[f] in states
    matched={}
    for p,edits in states.items():
        if p.motion[:1]==target[:1] and p.motion[2:]==target[2:]:
            force=p.motion[1]
            if force not in matched or (len(edits),edits)<(len(matched[force]),matched[force]):
                matched[force]=edits
    return matched,dict(considered_rows=len(window),states=len(states),cleared_right=matched.get(target[1]))


def apply_phase(route,edits):
    pads=tuple(pad&~R if f in edits else pad for f,pad in enumerate(route.pads,FIRST+1))
    tape={FIRST:route.tape[FIRST]}
    for f,pad in enumerate(pads,FIRST+1):
        tape[f]=stairs.wall.step(tape[f-1],pad)
    return Route(pads,tape,route.footing)


def neighboring_phases(route,phases,expected):
    outcomes, wins, moves = {}, [],0
    incumbent = score(7660,stairs.pose(expected[7660]))
    for force in (0,4,8,16,20,24):
        if force not in phases:
            outcomes[force]=None
            continue
        candidate, report=drop(apply_phase(route,phases[force]),expected)
        moves+=report["cases"]*(FINISH-TURN)
        outcomes[force]=dict(cleared_right=phases[force],comparison=report)
        if candidate:
            value=score(candidate.footing,candidate.tape[candidate.footing])
            if value<incumbent:
                wins.append((value,force,candidate))
    assert moves<=7_500
    return dict(ordered_moves=moves,results=outcomes),wins


def score(f,pose):
    return pose.x-sum(min(40,-pose.motion[0]+2*age) for age in range(1,7710-f+1))


def drop(route,expected):
    terminal,results={},{}
    for (changed,lr) in [(0,0),*product(range(7637,7643),range(4))]:
        p=route.tape[TURN]
        trace=route.tape.copy()
        pads=list(route.pads)
        support=None
        for f in range(TURN+1,FINISH+1):
            pad=expected[f][0x6fc] if f in expected else B|L
            if f==changed:
                pad=(pad&~3)|lr
            p=stairs.wall.step(p,pad)
            pads.append(pad)
            trace[f]=p
            if f>=7650 and p.state==0 and p.y==128 and 916*16<=p.x<957*16 and support is None:
                support=f
        name="fixed" if not changed else f"{changed}-{lr}"
        if support:
            terminal[name]=Route(tuple(pads),trace,support)
        results[name]=dict(last_side=at(7641,trace[7641]),clearance=at(7642,trace[7642]),
                           support=at(support,trace[support]) if support else None,
                           favorable_7710=score(support,trace[support])/16 if support else None)
    if not terminal:
        return None,dict(cases=len(results),support_cases=0,fixed=results["fixed"])
    leading=min(terminal,key=lambda k:(results[k]["favorable_7710"],terminal[k].footing,k))
    return terminal[leading],dict(cases=len(results),support_cases=len(terminal),fixed=results["fixed"],
                                  best=results[leading],case=leading)


def verify(movie,control,route,report,play,second_pin=False):
    horizon=max(route.tape)
    pads=tuple(map(earlier.mask,route.pads))
    job=carry.job_for(movie,FIRST,horizon,(("last-catwalk",pads),),((FIRST,horizon),))
    assert job["limits"]["max_emulated_frames"]<=11_000
    batch=f"last-{horizon}" + ("-neighbor" if second_pin else "")
    native,receipt=carry.batch(batch,movie,job,play)
    assert native["baseline"]=={f:control[f] for f in range(FIRST,horizon+1)}
    tape=native["last-catwalk"]
    assert all(stairs.pose(tape[f])==p for f,p in route.tape.items())
    export=OUT / batch / "candidates/last-catwalk.fm2"
    assert receipt["candidates"][export.name]==carry.digest(export)
    old,new=(carry.fm2.read_movie(p)[3] for p in (movie,export))
    assert new[:FIRST]==old[:FIRST] and new[horizon:]==old[horizon:]
    assert all(a[::2]==b[::2] for a,b in zip(old,new,strict=True))
    replay,trace=earlier.original_start(export,batch,7161,horizon,play)
    assert all(replay[f]==ram for f,ram in tape.items())
    assert replay[7161][0x0e]==3 and replay[7161][0x6ff]==0 and carry.live(replay[7236])
    assert all(replay[f][0x750:0x752]==bytes((47,0)) for f in range(7161,7237))
    activate=next((f for f,r in replay.items() if r[0x6d6]==6),None)
    lock=next((f for f,r in replay.items() if r[0x6d6]==6 and carry.camera(r)==770),None)
    y96=next((f for f,r in replay.items() if TAKEOFF<f and r[0xce]==96 and r[0x1d]==0),None)
    locked_columns=sorted({carry.camera(r) for f,r in replay.items() if activate is not None and f>=activate})
    if horizon==FINISH and not second_pin:
        assert activate==7596 and lock is None and locked_columns==[769]
    saved=HERE / "candidates/last-catwalk-jump.fm2"
    if play and (not saved.exists() or carry.digest(saved)!=carry.digest(export)):
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(export,saved)
    assert carry.digest(export)==carry.digest(saved)
    return dict(movie=saved.name,sha256=carry.digest(saved),trace_sha256=trace,native_advances=receipt["advances"],
                matching_native_samples=len(tape),horizon=horizon,lock=carry.pose(lock,replay[lock]) if lock else None,
                warp_control=carry.pose(activate,replay[activate]) if activate else None,
                observed_camera_columns_after_activation=locked_columns,
                first_y96=at(y96,stairs.pose(replay[y96])) if y96 else None,
                last_catwalk=at(7466,stairs.pose(replay[7466])),takeoff=at(TAKEOFF,stairs.pose(replay[TAKEOFF])),
                selected=report)


def run(play):
    movie,control,expected,proof=authenticate()
    leaders,nearest,stair=stair_grid(control)
    checks=[0]
    caps,roofs=roof_grid(leaders,checks)
    results,scored={},[]
    near,better=None,[]
    target=stairs.pose(expected[TURN]).motion
    for key,route in sorted(caps.items())[:2]:
        phases,match=phase_match(route,target,checks)
        label=f"{key[0]}-carry-{key[1]}"
        results[label]=dict(roof=at(route.footing,route.tape[route.footing]),matched=match)
        if target[1] in phases:
            candidate,response=drop(apply_phase(route,phases[target[1]]),expected)
            results[label]["drop"]=response
            if candidate:
                rank=score(candidate.footing,candidate.tape[candidate.footing])
                scored.append((rank,label,candidate))
        if key==(3,248):
            near,better=neighboring_phases(route,phases,expected)
    selected=dict(stair=at(nearest.footing,nearest.tape[nearest.footing]))
    if scored:
        _, label, full=min(scored)
        nearest=full
        selected=results[label]
    if better:
        _,force,nearest=min(better)
        selected=near["results"][force]
    pin=verify(movie,control,nearest,selected,play,bool(better))
    return dict(controls=proof,stair=stair,roof=roofs,matching_checks=checks[0],tested=results,
                nearby_fast_forces=near,pinned=pin)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play",action="store_true")
    print(json.dumps(run(parser.parse_args().play),indent=2))
