#!/usr/bin/env python3
"""Keep E598's measured vertical carry through a stock NES catwalk run-off."""

import argparse
from collections import Counter
import importlib.util
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E600"
E598 = EXP / "E598-four-two-direct-catwalk-from-high-pipe"
FIRST, ROOT_FRAME, HANDOFF, DRY_END, LOCK = 7380, 7464, 7465, 7515, 7596
B, RIGHT, LEFT, A = 64, 1, 2, 128
RB, CAP, CAP_X = B|RIGHT, 40, 8873

spec = importlib.util.spec_from_file_location("original_catwalk", E598 / "direct_catwalk.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
carry, stairs, earlier = prior.carry, prior.stairs, prior.earlier
earlier.OUT = carry.OUT = OUT


def cap_at(frame):
    return CAP_X+(frame-HANDOFF)*CAP


def describe(frame, pose):
    return prior.pose(frame,pose) | dict(vy=pose.vy,fall_force=pose.fall,cost=(cap_at(frame)-pose.x)/16,
                                        side_flags=pose.sides)


def authenticate():
    base, donor, reference = prior.authenticate()
    leader = E598 / "candidates/high-pipe-direct-catwalk.fm2"
    actual_receipt = carry.load(E598 / "evidence.json")["physical"]
    archive = LOCAL / "E598/fceux-direct-catwalk-minimal"
    tape,trace = carry.pin_samples(leader,archive)
    assert (carry.digest(leader),trace) == (actual_receipt["pinned"]["sha256"],actual_receipt["pinned"]["trace_sha256"])
    native = LOCAL / "E598/chain"
    receipt = carry.load(native / "run.json")
    assert receipt["status"] == "complete"
    assert receipt["outputs_sha256"]["trace.csv"] == carry.digest(native / "trace.csv") == actual_receipt["native_trace_sha256"]
    other = native / "candidates/j7396-a14.fm2"
    assert carry.digest(other) == receipt["candidate_sha256"][other.name]
    second = {f:raw for label,f,raw in carry.observed(native)
              if label=="j7396-a14" and ROOT_FRAME<=f<=DRY_END}
    assert list(second) == list(range(ROOT_FRAME,DRY_END+1))
    bases = {32:(leader,tape),136:(other,second),160:(prior.DONOR,donor)}
    parent_pads = carry.fm2.read_movie(prior.PARENT)[3]
    reset = {}
    for fraction,(movie,data) in bases.items():
        pads = carry.fm2.read_movie(movie)[3]
        assert pads[:FIRST]==parent_pads[:FIRST]
        assert all(a[::2]==b[::2] for a,b in zip(pads,parent_pads,strict=True))
        at_handoff = stairs.pose(data[HANDOFF])
        assert at_handoff.x == CAP_X and at_handoff.motion == (40,104,40,1,1,True,10)
        assert (at_handoff.y,at_handoff.state,at_handoff.fraction,at_handoff.fall)==(32,0,fraction,144)
        assert not at_handoff.previous_a and carry.live(data[HANDOFF])
        reset[fraction] = describe(HANDOFF+1,stairs.pose(data[HANDOFF+1]))
        assert data[HANDOFF+1][0x6fc]&A and data[HANDOFF+1][0x416]==0
        for f in range(ROOT_FRAME+1,DRY_END+1):
            assert stairs.wall.step(stairs.pose(data[f-1]),data[f][0x6fc])==stairs.pose(data[f]), f
    assert reset[32]==reset[136]==reset[160]
    solid = stairs.wall.solid
    assert solid(559,64) and not solid(560,64)
    assert solid(607,160) and not solid(608,160)
    assert solid(640,192) and not solid(639,192)
    assert solid(656,176) and not solid(655,176)
    return base,bases,dict(reference,catwalk_native_sha256=actual_receipt["native_trace_sha256"],
                           original_start_catwalk_sha256=trace,post_jump_reset=reset)


def runout(fraction, state, edits, checks):
    changes = dict(edits)
    rows = {ROOT_FRAME:state}
    departed, first, obstacle = None,None,None
    for f in range(ROOT_FRAME+1,DRY_END+1):
        pad = changes.get(f,RB)
        state = stairs.wall.step(state,pad)
        checks[0]+=1
        if state.sides!=3 and obstacle is None:
            obstacle = f
        if obstacle is None and cap_at(f)-state.x>8:
            return None
        rows[f]=state
        if f>HANDOFF and state.state and departed is None:
            departed=f
        if departed and not state.state and first is None:
            first=f
    assert departed and rows[departed].fraction==fraction
    return dict(fraction=fraction,edit_rows=edits,departure=departed,first=first,obstacle=obstacle,rows=rows)


def result(run):
    rows = run["rows"]
    support,hit = run["first"],run["obstacle"]
    return dict(fraction=run["fraction"],edits={f:earlier.mask(pad) for f,pad in run["edit_rows"]},
                release=describe(run["departure"],rows[run["departure"]]),
                first_stair=describe(support,rows[support]) if support else None,
                first_obstacle=describe(hit,rows[hit]) if hit else None,
                checkpoint=describe(DRY_END,rows[DRY_END]))


def rank(run):
    p = run["rows"][DRY_END]
    f = run["first"] or 9999
    at_foot = run["rows"][f] if f!=9999 else p
    return cap_at(DRY_END)-p.x, -p.motion[0], f, -at_foot.motion[0], len(run["edit_rows"]),run["edit_rows"]


def dry_grid(bases):
    all_runs,leaders,controls = [],{},{}
    counts = Counter()
    before,extra = [0],[0]
    early = [()] + [((f,pad),) for f,pad in product(range(7466,7471),(B,B|LEFT))]
    late = [()] + [((f,pad),) for f,pad in product(range(7494,7506),(B,B|LEFT))]
    for fraction,(_,data) in bases.items():
        root = stairs.pose(data[ROOT_FRAME])
        for a,b in product(early,late):
            edits = a+b
            run = runout(fraction,root,edits,before)
            if run is None:
                counts["over_small_offset"]+=1
                continue
            all_runs.append(run)
            if not edits:
                controls[fraction]=result(run)
        special_a = [item for item in early if not item or item[0][0] in (7466,7467)]
        special_b = [item for item in late if not item or item[0][0] in (7498,7501)]
        for a,b in product(special_a,special_b):
            run = runout(fraction,root,((HANDOFF,B),)+a+b,extra)
            if run is None:
                counts["over_small_offset"]+=1
            else:
                all_runs.append(run)
    for fraction in bases:
        family = [run for run in all_runs if run["fraction"]==fraction]
        if family:
            leaders[fraction]=min(family,key=rank)
    for run in all_runs:
        counts["retained"]+=1
        f = run["first"]
        if f is None:
            continue
        p = run["rows"][f]
        counts[f"Y{p.y}"]+=1
        if p.motion[0]>=24:
            counts["useful_fast_stair"]+=1
    assert before[0]<=90_000 and extra[0]<=15_000
    eligible = sorted((r for r in all_runs if r["first"] is not None
                       and r["rows"][r["first"]].motion[0]>=24),key=rank)
    groups = {}
    for r in eligible:
        f = r["first"]
        groups.setdefault((f,r["rows"][f]),r)
    releases = Counter(r["departure"] for r in all_runs)
    contacts = Counter(r["obstacle"] for r in all_runs)
    speeds = {fraction:max(r["rows"][r["first"]].motion[0] for r in all_runs
                           if r["fraction"]==fraction and r["first"] is not None)
              for fraction in bases}
    return controls,leaders,list(groups.values())[:2],dict(checks=before[0],early_change_checks=extra[0],
                counts=dict(counts),release_dates=dict(sorted(releases.items())),
                first_obstacle_dates=dict(sorted(contacts.items())),max_first_stair_speed=speeds)


def grounded_candidates(start, pose, hold_range, dates, limit, heights, checks):
    for takeoff,hold in product(dates,hold_range):
        current = pose
        for f in range(start+1,limit+1):
            should_jump = takeoff<=f<takeoff+hold
            if f==takeoff and (current.state or current.previous_a):
                break
            current = stairs.wall.step(current,RB|A if should_jump else RB)
            checks[0]+=1
            if checks[0]>50_000:
                raise RuntimeError("Renewed jump allowance exhausted")
            if f>takeoff and not current.state:
                if current.y in heights and current.motion[0]>=24:
                    yield f,current,(takeoff,hold)
                break


def renew(eligible):
    middle,roof,checks = {},[],[0]
    for root in eligible:
        start = root["first"]
        pose = root["rows"][start]
        for f,p,r in grounded_candidates(start,pose,range(1,33),range(start+1,start+5),7540,(96,112),checks):
            middle.setdefault((f,p),(root,r))
    distinct = sorted(middle,key=lambda k:(cap_at(k[0])-k[1].x,k[0],k[1].y,k[1].fraction))[:4]
    for f,state in distinct:
        for nf,nxt,recipe in grounded_candidates(f,state,range(8,25),range(f+1,f+4),LOCK,(32,),checks):
            if nxt.x>=756*16:
                roof.append((nf,nxt,recipe,middle[f,state][1]))
    return dict(ordered_checks=checks[0],tested_roots=len(eligible),upper_stair_states=len(middle),
                main_roof_poses=len(roof),
                best=describe(*min(roof,key=lambda t:(cap_at(t[0])-t[1].x,t[0]))[:2]) if roof else None)


def source_pads(movie):
    _,rows,indices,_ = carry.fm2.read_movie(movie)
    return {f:rows[index].split(b"|")[2].decode("ascii") for f,index in enumerate(indices,1)}


def physical(base,bases,leads,play):
    native_cases = {}
    for fraction in (32,136,160):
        chosen = leads[fraction]
        if fraction==160 and all(leads[p]["edit_rows"]==chosen["edit_rows"] for p in (32,136)):
            continue
        native_cases[f"carry-{fraction}"] = chosen
    if not native_cases:
        return None
    plans = {}
    for label,run in native_cases.items():
        media = bases[run["fraction"]][0]
        source = source_pads(media)
        edits = dict(run["edit_rows"])
        plans[label] = tuple(source[f] if f<=ROOT_FRAME else earlier.mask(edits.get(f,RB))
                             for f in range(FIRST+1,DRY_END+1))
    job = carry.job_for(prior.PARENT,FIRST,DRY_END,plans.items(),((FIRST,DRY_END),))
    assert len(plans)<=3 and job["limits"]["max_emulated_frames"]<=10_000
    tapes,receipt = carry.batch("dry",prior.PARENT,job,play)
    assert tapes.pop("baseline")=={f:base[f] for f in range(FIRST,DRY_END+1)}
    old = carry.fm2.read_movie(prior.PARENT)[3]
    for label,tape in tapes.items():
        run = native_cases[label]
        assert all(stairs.pose(tape[f])==p for f,p in run["rows"].items())
        assert tape[HANDOFF][0x416]==run["fraction"]
        movie = OUT / "dry/candidates" / f"{label}.fm2"
        assert receipt["candidates"][movie.name]==carry.digest(movie)
        now = carry.fm2.read_movie(movie)[3]
        assert now[:FIRST]==old[:FIRST] and now[DRY_END:]==old[DRY_END:]
        assert all(a[::2]==b[::2] for a,b in zip(now,old,strict=True))
    label = min(native_cases,key=lambda name:rank(native_cases[name]))
    chosen = native_cases[label]
    movie = OUT / "dry/candidates" / f"{label}.fm2"
    pin,trace = earlier.original_start(movie,"dry-carry",7161,DRY_END,play)
    assert all(pin[f]==raw for f,raw in tapes[label].items())
    assert pin[7161][0x0e]==3 and pin[7161][0x6ff]==0
    assert all(pin[f][0x750:0x752]==bytes((47,0)) for f in range(7161,7237))
    assert (pin[7236][0x0e],pin[7236][0xce])==(8,176)
    saved = HERE / "candidates/catwalk-dry-stair.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,saved)
    assert carry.digest(saved)==carry.digest(movie)
    return dict(native_advances=receipt["advances"],native_trace_sha256=receipt["trace_sha256"],
                retained=dict(case=label,movie=saved.name,sha256=carry.digest(saved),trace_sha256=trace,
                              matched_native_samples=len(tapes[label]),outcome=result(chosen)),
                comparison={label:result(r) for label,r in native_cases.items()})


def run(play):
    base,bases,auth = authenticate()
    controls,leaders,renewed,bounds = dry_grid(bases)
    rehop = renew(renewed)
    actual = physical(base,bases,leaders,play)
    return dict(controls=auth,dry_controls=controls,screen=bounds,renewal=rehop,physical=actual)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play",action="store_true")
    print(json.dumps(run(parser.parse_args().play),indent=2))
