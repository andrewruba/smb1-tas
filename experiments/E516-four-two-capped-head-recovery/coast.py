#!/usr/bin/env python3
"""Change the fractional phase after Mario's running 4-2 head bump."""

from collections import Counter
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E516"
E512 = HERE.parent / "E512-four-two-faster-head-bump-takeoff"
MOVIE = E512 / "candidates/faster-head-bump-shore.fm2"
PIN = OUT.parent / "E512/fceux-faster-shore"
START, HEAD, SHELF, DEPART, STOP, PACE, SHORE = 6896, 6914, 6926, 6929, 6938, 6971, 7059
CAP, RB, B, BOTH = 40, 65, 64, 67

spec = spec_from_file_location("e512", E512 / "takeoff.py")
old = module_from_spec(spec)
spec.loader.exec_module(old)
carry, window, prior, floor, e500 = old.carry, old.window, old.prior, old.floor, old.old


def masks(pads):
    return tuple(map(window.controller_text, pads))


def roots():
    pinned, sha = carry.pin_samples(MOVIE, PIN)
    proof = carry.load(E512 / "evidence.json")
    archived = OUT.parent / "E512/approach"
    receipt = carry.load(archived / "run.json")
    assert proof["onward"]["pinned"]["trace_sha256"] == sha
    assert proof["onward"]["pinned"]["movie_sha256"] == carry.digest(MOVIE)
    trace_sha = carry.digest(archived / "trace.csv")
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert trace_sha == receipt["outputs_sha256"]["trace.csv"] == proof["native"]["receipt"]["trace_sha256"]
    traces = {}
    for n,f,r in carry.observed(archived):
        if n.endswith("-a3") and HEAD <= f <= SHELF:
            traces.setdefault(n,{})[f] = r
    assert len(traces) == 12
    origins = {}
    vertical = (0xCE,0x9F,0x433,0x416,0x709,0x70A,0x1D)
    base_inputs = carry.fm2.read_movie(MOVIE)[3]
    for n,tape in traces.items():
        fm2 = archived/"candidates"/f"{n}.fm2"
        assert carry.digest(fm2) == receipt["candidate_sha256"][fm2.name]
        other = carry.fm2.read_movie(fm2)[3]
        assert base_inputs[:START] == other[:START]
        assert all((a[0],a[2]) == (b[0],b[2]) for a,b in zip(base_inputs[START:HEAD],other[START:HEAD]))
        control_text = [line.split("|")[2] for line in fm2.read_text().splitlines() if line.startswith("|")]
        buttons = tuple(sum(1<<i for i,c in enumerate(pad) if c not in ". ") for pad in control_text[START:HEAD])
        origins[n] = buttons,window.motion(tape[HEAD])
        for f in range(HEAD,SHELF+1):
            a,b = tape[f],pinned[f]
            assert (carry.x16(a),carry.camera(a),a[0x57],a[0x490],a[0x785]) == (
                    carry.x16(b),carry.camera(b),CAP,255,0)
            assert all(a[i] == b[i] for i in vertical)
            assert floor.tile(a,800,80) == floor.tile(b,800,80)
            assert floor.tile(a,816,144) == floor.tile(b,816,144) == 0xC0
            if f == HEAD:
                assert (a[0xCE],a[0x784],floor.tile(a,800,80)) == (76,16,0x23)
            else:
                x,motion = window.motion(tape[f-1])
                assert (x+CAP,prior.trajectory(False,False,motion,RB)) == window.motion(a)
    return pinned,origins,dict(movie_sha256=carry.digest(MOVIE),pinned_sha256=sha,archive_sha256=trace_sha,
                               matched_descent_updates=12*(SHELF-HEAD),contacts=len(traces))


def air(origins, control):
    states = {motion:(name,prefix) for name,(prefix,motion) in origins.items()}
    count, layers = 0, {}
    pads = sorted(window.choices(False).values(),key=lambda p:(p!=RB,p!=B,p))
    for f in range(HEAD+1,SHELF+1):
        next_states = {}
        for (x,motion), (name,prefix) in states.items():
            for pad in pads:
                next_motion = prior.trajectory(False,False,motion,pad)
                count += 1
                if next_motion[0] != CAP:
                    continue
                key = x+CAP,next_motion
                next_states.setdefault(key,(name,prefix+(pad,)))
        states = next_states
        layers[f] = len(states)
        assert count <= 50_000
    assert window.motion(control[SHELF]) in states
    coverage = sorted({motion[1] for _,motion in states})
    return states,dict(moves=count,layers=layers,distinct_forces=coverage,shelf_x16=carry.x16(control[SHELF]))


def direct_coast(control):
    carry.OUT = OUT
    duration = SHELF-HEAD
    job = carry.job_for(MOVIE,HEAD,SHELF,[("coast",masks((B,)*duration))],((HEAD,SHELF),))
    native, receipt = carry.batch("coast",MOVIE,job,True)
    assert native.pop("baseline") == {f:control[f] for f in range(HEAD,SHELF+1)}
    actual = native["coast"]
    for f in range(HEAD,SHELF+1):
        assert (carry.x16(actual[f]),carry.camera(actual[f]),actual[f][0xCE]) == (
                carry.x16(control[f]),carry.camera(control[f]),control[f][0xCE])
        x,motion = window.motion(actual[f])
        assert x == carry.x16(control[HEAD])+CAP*(f-HEAD)
        assert motion == window.motion(control[HEAD])[1]
    assert actual[SHELF][0x1D] == 0
    receipt.pop("candidates")
    return dict(receipt=receipt,landed=carry.pose(SHELF,actual[SHELF]))


def a_phase_bound(control):
    launch = 6904
    gravity = prior.gravity

    def vertical(row):
        return (row[0xce],carry.signed(row[0x9f]),row[0x433],row[0x416],row[0x709],row[0x70a],row[0x1d])

    def trace(bits):
        initial = gravity.leap(control[launch-1][0x700])
        state = gravity.fall((112,*initial[1:]),True)
        previous = True
        yield launch,state
        for f, held in enumerate(bits,launch+1):
            # After the first update Y is 107. The one-pixel release
            # threshold remains met throughout this upward window.
            state = gravity.fall(state,held and previous)
            yield f,state
            previous = held

    original = tuple(bool(control[f][0x6fc] & 128) for f in range(launch+1,HEAD+1))
    for f,state in trace(original):
        assert state == (vertical(control[f]) if f < HEAD else tuple(
            -1 if i == 1 else v for i,v in enumerate(vertical(control[f]))))
    state = vertical(control[HEAD])
    for f in range(HEAD+1,SHELF):
        state = gravity.fall(state,False)
        assert state == vertical(control[f])
    assert 112 <= gravity.fall(state,False)[0] <= 116

    moves, variants, earliest, viable = 0, Counter(), None, {}
    for pattern in product((False,True),repeat=HEAD-launch):
        before_stop = list(trace(pattern))
        moves += len(before_stop)
        if any(carry.x16(control[f])//16 + 13 >= 800 and 80 <= v[0]+24 < 96
               for f,v in before_stop[:-1]):
            variants["side_before_head"] += 1
            continue
        _,v = before_stop[-1]
        y,speed = v[:2]
        if not (72 <= y <= 77 and speed < 0):
            variants["other_contact_height"] += 1
            continue
        v = y,0,*v[2:]
        for f in range(HEAD+1,SHELF+5):
            v = gravity.fall(v,False)
            moves += 1
            if v[0] >= 112 and v[1] >= 0:
                assert v[0] <= 116
                assert 800 <= (carry.x16(control[HEAD])+40*(f-HEAD))//16 + 3 < 832
                viable.setdefault(f"{y}/{f}",0)
                viable[f"{y}/{f}"] += 1
                if earliest is None or f < earliest[0]:
                    earliest = f,y,[int(p) for p in pattern]
                break
    assert moves <= 30_000
    return dict(moves=moves,rejected=dict(variants),head_height_and_support=viable,earliest=earliest)


def second_strip(phases,control):
    @cache
    def transitions(grounded,motion):
        pads = sorted(window.choices(grounded).values(),key=lambda p:(p!=RB,p))
        result = {}
        for pad in pads:
            result.setdefault(prior.trajectory(grounded,False,motion,pad),pad)
        return tuple(result.items())

    layers, count = {}, 0
    for f in range(SHELF+1,STOP+1):
        following = {}
        for (x,motion),(name,prefix) in phases.items():
            for after,pad in transitions(f<=DEPART,motion):
                count += 1
                end = x+after[0]
                if end + CAP*(STOP-f) < 851*16 or f == DEPART and end < 829*16:
                    continue
                assert f == STOP or end < 851*16
                following.setdefault((end,after),(name,prefix+(pad,)))
        phases = following
        layers[f] = len(phases)
        assert len(phases) <= 250_000 and count <= 35_000_000

    dry_phases, plans, cameras = {}, {}, Counter()
    for (x,motion),(name,prefix) in phases.items():
        camera = x//16-112
        assert camera in (739,740)
        gap, recovery = e500.recover(camera,x-16,e500.bump_state(motion))
        key = camera,*recovery[e500.FLOOR]
        count += len(recovery)
        cameras[camera] += 1
        if key not in dry_phases:
            label = str(len(dry_phases))
            dry_phases[key] = label
            plans[label] = dict(start=name,pads=prefix,camera=camera,reset_x16=x-16,reset_force=motion[1],
                                floor_x16=recovery[e500.FLOOR][0],known_air_gap=gap)
    floor.CHECKS, floor.LAYER_LIMIT, floor.GAP = 35_000_000-count,250_000,123
    _, exact = floor.exhaustive(dry_phases,control)
    exact["total_moves"] = count+exact["moves"]
    exact["distinct_floors"] = len(dry_phases)
    choices = []
    for gap,(x,label,pads) in exact["best_6971_raw40"].items():
        exact["best_6971_raw40"][gap] = dict(x16=x,ground_inputs=pads,seed=plans[label])
        if (x,gap) > (carry.x16(control[PACE]),123):
            choices.append((gap,x,label,pads))
    picks = [(gap,x,plans[label],pads) for gap,x,label,pads in sorted(choices,reverse=True)[:2]]
    held = held_recipe(dry_phases,plans,exact["max_held_x16"][739],control)
    return picks,dict(pre_reset_checks=count,contact_layers=layers,cameras=dict(cameras),exact=exact,
                      held_recipe=held)


def held_recipe(phases,plans,limit,control):
    if limit <= carry.x16(control[6953]):
        return None
    heads = {}
    for (cam,x,motion),label in phases.items():
        if cam == 739 and (motion not in heads or x > heads[motion][0]):
            heads[motion] = x,label,()
    work = 0
    for f in range(e500.FLOOR+1,6954):
        following = {}
        for motion,(x,label,pads) in heads.items():
            for pad in window.choices(True).values():
                after = prior.trajectory(True,False,motion,pad)
                work += 1
                if after[0] < 0:
                    continue
                moved = x+after[0]
                if after not in following or moved > following[after][0]:
                    following[after] = moved,label,pads+(pad,)
        heads = following
        assert work <= 1_000_000
    pace,path,seed = None,None,None
    for motion,(x,label,pads) in heads.items():
        if x != limit:
            continue
        for f in range(6954,PACE+1):
            motion = prior.trajectory(True,False,motion,RB)
            x += motion[0]
        if pace is None or x > pace:
            pace,path,seed = x,pads,label
    assert pace is not None
    return dict(plans[seed],ground_inputs=path,held_x16=limit,pace_x16=pace,checks=work)


def verify_held(candidate,control):
    if not candidate or candidate["held_x16"] <= carry.x16(control[6953]):
        return None
    prefix = tuple(candidate["pads"])+(B,BOTH)+(RB,)*9+tuple(candidate["ground_inputs"])+(RB,)*(PACE-6953)
    assert len(prefix) == PACE-START
    carry.OUT = OUT
    job = carry.job_for(MOVIE,START,PACE,[("held-sixteenth",masks(prefix))],((START,PACE),))
    assert job["limits"]["max_emulated_frames"] <= 7_200
    data, receipt = carry.batch("held-corrected",MOVIE,job,True)
    assert data.pop("baseline") == {f:control[f] for f in range(START,PACE+1)}
    changed = data["held-sixteenth"]
    assert (carry.x16(changed[6953]),carry.x16(changed[PACE])) == (candidate["held_x16"],candidate["pace_x16"])
    movie = OUT/"held-corrected/candidates/held-sixteenth.fm2"
    assert carry.digest(movie) == receipt["candidates"][movie.name]
    window.OUT,window.FIRST,window.LAST = OUT,START,PACE
    pinned,sha = window.pin(movie,"held-sixteenth")
    assert pinned == changed
    target = HERE/"candidates/held-sixteenth.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie,target)
    return dict(movie=target.relative_to(HERE).as_posix(),movie_sha256=carry.digest(target),trace_sha256=sha,
                matches=len(pinned),points={f:carry.pose(f,pinned[f]) for f in (HEAD,SHELF,STOP,6953,PACE)})


def shore(picks,control):
    if not picks:
        return None
    trials = {}
    for index,(gap,x,seed,pads) in enumerate(picks):
        common = tuple(seed["pads"])+(B,BOTH)+ (RB,)*9 + tuple(pads)
        assert len(common) == PACE-START
        for launch,hold in product(range(6972,6975),(15,17)):
            trials[f"p{index}-j{launch}-a{hold}"] = masks(common)+carry.route(PACE,SHORE,[(launch,hold)])
        if gap == 123:
            joined = carry.route(PACE,SHORE,[(6972,17),(6998,18)])
            graft = list(joined)
            graft[6980-PACE-1] = carry.RIGHT
            trials[f"p{index}-vine"] = masks(common)+tuple(graft)
    carry.OUT = OUT
    job = carry.job_for(MOVIE,START,SHORE,trials.items(),((START,SHORE),))
    assert len(trials) <= 14 and job["limits"]["max_emulated_frames"] <= 9_600
    native, receipt = carry.batch("shore",MOVIE,job,True)
    unchanged = native.pop("baseline")
    assert all(unchanged[f] == control[f] for f in range(START,7056))
    valid = {}
    for n,rows in native.items():
        x,y,speed,gap,state,_ = prior.mark(rows[7055])
        if carry.live(rows[7055]) and (y,speed,state) == (176,40,0) and gap >= 123:
            if (x,gap) > (carry.x16(control[7055]),123):
                valid[n] = x,gap
    best = max(valid,key=valid.get,default=None)
    selected = None
    if best:
        movie = OUT/"shore/candidates"/f"{best}.fm2"
        assert carry.digest(movie) == receipt["candidates"][movie.name]
        window.OUT,window.FIRST,window.LAST = OUT,START,SHORE
        pinned, sha = window.pin(movie,"coast-shore")
        assert pinned == native[best]
        target = HERE/"candidates/capped-coast-shore.fm2"
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,target)
        selected = dict(movie=target.relative_to(HERE).as_posix(),movie_sha256=carry.digest(target),trace_sha256=sha,
                        matches=len(pinned),points={f:carry.pose(f,pinned[f]) for f in (SHELF,STOP,PACE,7055)})
    receipt.pop("candidates")
    return dict(receipt=receipt,qualifying=valid,pinned=selected)


def run():
    control, origins, proof = roots()
    phases, cone = air(origins,control)
    checked = direct_coast(control)
    picks, exact = second_strip(phases,control)
    return dict(control=proof,air=cone,coast_control=checked,second_strip=exact,native=shore(picks,control),
                alternate_a=a_phase_bound(control),held_diagnostic=verify_held(exact["held_recipe"],control))


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
