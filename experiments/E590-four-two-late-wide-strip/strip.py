#!/usr/bin/env python3
"""Measure a late low brick recovery with local stock NES pad input."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/"local/experiments/E590"
E586 = HERE.parent/"E586-four-two-shifted-early-shelf"
spec = spec_from_file_location("e586_shelf",E586/"shelf.py")
shelf = module_from_spec(spec)
spec.loader.exec_module(shelf)
foot, carry, older, window = shelf.foot,shelf.carry,shelf.older,shelf.window
START, SIDE, BRIDGE, END, SHORE, REHOP_END = 6887,6975,7012,7021,7055,7080
RB, B, LB = "R.....B.","......B.",".L....B."


def authenticate():
    movie, rows, proof = shelf.authenticate()
    native = shelf.OUT/"takeoffs"
    archived = carry.load(E586/"evidence.json")["launches"]
    receipt = carry.load(native/"run.json")
    sha = carry.digest(native/"trace.csv")
    assert receipt["status"]=="complete" and sha==archived["trace_sha256"]==receipt["outputs_sha256"]["trace.csv"]
    names = ("walk-6946-a2","walk-6947-a1")
    tapes = {n:{} for n in names}
    for name,f,row in carry.observed(native):
        if name in tapes:
            tapes[name][f] = row
    origins = {}
    for i,(name,tape) in enumerate(tapes.items()):
        path = native/"candidates"/f"{name}.fm2"
        assert carry.digest(path)==receipt["candidate_sha256"][path.name]
        r = tape[SIDE]
        assert (carry.x16(r),r[0xce],carry.camera(r),r[0x57],r[0x490],r[0x785]) == (13622,133+i,719,0,254,16)
        for f in range(SIDE-7,SIDE):
            assert tape[f][0x57]==24 and tape[f][0x1d]!=0
        origins[i] = (path,tape)
    return movie,rows,origins,dict(parent=proof,seed_archive=sha,movies={i:carry.digest(path) for i,(path,_) in origins.items()})


def dry(row, minimum):
    return (carry.live(row) and (row[0xce],row[0x1d],row[0x57])==(176,0,40)
            and carry.x16(row)>=minimum*16 and carry.x16(row)//16-carry.camera(row)>=133)


def summarize(tape):
    held = next(f for f in range(SIDE,END+1) if tape[f][0x785]==1)
    grounded = next((f for f in range(SIDE+1,END+1) if (tape[f][0xce],tape[f][0x1d])==(176,0)),None)
    cap = next((f for f in range(SIDE+1,END+1) if dry(tape[f],0)),None)
    launch = next((f for f in range(SIDE+1,END) if dry(tape[f],900)),None)
    fields = ("frame","x","y","camera","separation","state","speed","force","timer")
    points = {}
    for f in sorted({f for f in (SIDE,SIDE+1,grounded,held,cap,launch,BRIDGE,END) if f}):
        d = carry.pose(f,tape[f])
        points[f] = {k:d[k] for k in fields}
    return dict(held=held,grounded=grounded,cap=cap,launch=launch,points=points)


def recover(movie, rows, origins):
    control = carry.fm2.read_movie(movie)[3]
    plans, original_of = {}, {}
    for i,(path,tape) in origins.items():
        target = carry.fm2.read_movie(path)[3]
        assert target[:START]==control[:START]
        assert all((a[0],a[2])==(b[0],b[2]) for a,b in zip(target[START:END],control[START:END]))
        prefix = older.p1(path)[START:SIDE]
        for count,(label, response) in product(range(8),(("right",RB),("left",LB))):
            masks = list(prefix)
            for f in range(SIDE-count,SIDE):
                index = f-START-1
                assert masks[index]==RB
                masks[index] = B
            name = f"y{133+i}-c{count}-{label}"
            plans[name] = tuple(masks)+(response,)+(RB,)*(END-SIDE-1)
            original_of[name] = i
    foot.OUT = OUT
    paths, receipt = foot.replay("hold",movie,rows,START,END,plans,12_000)
    observed = {}
    for name, (_, tape) in paths.items():
        expected = origins[original_of[name]][1]
        if "-c0-right" in name:
            assert all(tape[f]==r for f,r in expected.items())
        for f in range(SIDE-7,SIDE+1):
            actual = tape[f]
            prior = expected[f]
            assert (carry.x16(actual),carry.camera(actual),actual[0xce],actual[0x57],actual[0x785]) == (
                carry.x16(prior),carry.camera(prior),prior[0xce],prior[0x57],prior[0x785])
        observed[name] = summarize(tape)
    return paths, observed,receipt


def farther(name, observed):
    base = observed[name[:4]+"-c0-right"]
    new = observed[name]["points"][BRIDGE]
    old = base["points"][BRIDGE]
    return new["speed"]==40 and new["separation"]>=max(133,old["separation"]) and new["x"]>old["x"]


def continue_shore(movie, rows, paths, observed):
    leaders = [n for n,p in observed.items() if p["launch"] and farther(n,observed)]
    leaders.sort(key=lambda n:(observed[n]["points"][BRIDGE]["x"],n),reverse=True)
    named, donors = {}, {}
    for n in leaders[:2]:
        source,tape = paths[n]
        prefix = older.p1(source)[START:END]
        ready = observed[n]["launch"]
        for jump, hours in product(range(ready+1,ready+3),(3,5,7)):
            if not dry(tape[jump-1],900):
                continue
            seq = tuple(prefix[f-START-1] if f<jump else (RB[:-1]+"A" if f<jump+hours else RB)
                        for f in range(START+1,SHORE+1))
            label = f"{n}-j{jump}-a{hours}"
            named[label] = seq
            donors[label] = n,jump
    if not named:
        return {},None
    tapes,receipt = foot.replay("lift",movie,rows,START,SHORE,named,10_000)
    summaries = {}
    for label, (_,tape) in tapes.items():
        n,jump = donors[label]
        assert all(tape[f]==paths[n][1][f] for f in range(START,jump))
        end = tape[SHORE]
        lift_top = next((f for f in range(jump+1,SHORE+1) if supported_on_lift(tape[f],f)),None)
        summaries[label] = dict(root=n,jump=jump,end=carry.pose(SHORE,end),dry=dry(end,999),
                                first_lift=carry.pose(lift_top,tape[lift_top]) if lift_top else None)
    return tapes,dict(receipt=receipt,observed=summaries)


def supported_on_lift(row, date):
    measured = older.older.lift.observe(date,row)
    return (measured["live"] and measured["grounded"] and measured["raw"]==40
            and measured["active"] is not None and measured["active"]==measured["lift_flag"])


def from_lift(movie, rows, approaches, shore):
    if not shore:
        return {},None
    parents = {}
    for name, sample in shore["observed"].items():
        if name.endswith("-a3") and sample["first_lift"]:
            root = sample["root"]
            if root not in parents or sample["jump"]<shore["observed"][parents[root]]["jump"]:
                parents[root] = name
    planned, grafted = {}, {}
    for name in parents.values():
        source,tape = approaches[name]
        first = shore["observed"][name]["first_lift"]["frame"]
        inherited = older.p1(source)
        for when,length in product((1,3,6),(1,3,6)):
            launch = first+when
            if not supported_on_lift(tape[launch-1],launch-1):
                continue
            label = f"{name}-rehop{launch}-a{length}"
            planned[label] = inherited[START:launch-1]+(RB[:-1]+"A",)*length+(RB,)*(REHOP_END-launch-length+1)
            grafted[label] = name,launch
    if not planned:
        return {},None
    carry.OUT = OUT
    job = carry.job_for(movie,START,REHOP_END,planned.items(),((START,REHOP_END),))
    assert len(job["trials"])<=18 and job["limits"]["max_emulated_frames"]<=11_000
    tapes,receipt = carry.batch("lift-rehops",movie,job,True)
    unchanged = tapes.pop("baseline")
    assert all(unchanged[f]==rows[f] for f in range(START,SHORE+1))
    paths, evidence = {}, {}
    for label,tape in tapes.items():
        original,launch = grafted[label]
        assert all(approaches[original][1][f]==tape[f] for f in range(START,launch))
        path = OUT/"lift-rehops/candidates"/f"{label}.fm2"
        assert carry.digest(path)==receipt["candidates"][path.name]
        paths[label] = path,tape
        first_shore = next((f for f in range(launch+1,REHOP_END+1) if dry(tape[f],996)),None)
        capped = all(carry.x16(tape[f])-carry.x16(tape[f-1])==40 for f in range(BRIDGE+1,REHOP_END+1))
        evidence[label] = dict(launch=launch,first_shore=carry.pose(first_shore,tape[first_shore]) if first_shore else None,
                               end=carry.pose(REHOP_END,tape[REHOP_END]),dry=dry(tape[REHOP_END],996),cap_preserved=capped)
    receipt.pop("candidates")
    return paths,dict(receipt=receipt,observed=evidence)


def pin(paths, observed, carry_paths, shore):
    chosen = None
    if shore:
        alive = [n for n,p in shore["observed"].items() if p["dry"]]
        if alive:
            chosen = max(alive,key=lambda n:(shore["observed"][n]["end"]["x"],
                         -shore["observed"][n]["first_shore"]["frame"],n))
    if chosen:
        movie,tape = carry_paths[chosen]
    else:
        improved = [n for n in observed if farther(n,observed)]
        if not improved:
            return None
        chosen = max(improved,key=lambda n:(observed[n]["points"][BRIDGE]["x"],n))
        movie,tape = paths[chosen]
    window.OUT,window.FIRST,window.LAST = OUT,min(tape),max(tape)
    known, sha = window.pin(movie,"late-wide-shore" if max(tape)>END else "late-wide-strip")
    assert known==tape
    location = movie.relative_to(ROOT).as_posix()
    if max(tape)>END:
        target = HERE/"candidates/late-wide-shore.fm2"
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,target)
        location = target.relative_to(HERE).as_posix()
    return dict(name=chosen,movie=location,movie_sha256=carry.digest(movie),trace_sha256=sha,matches=len(tape),
                final=carry.pose(max(tape),tape[max(tape)]))


def run():
    movie, rows, seeds, auth = authenticate()
    paths, observed, receipt = recover(movie,rows,seeds)
    carry_paths, shore = continue_shore(movie,rows,paths,observed)
    lifted, rehop = from_lift(movie,rows,carry_paths,shore)
    witness = pin(paths,observed,lifted,rehop)
    return dict(authenticated=auth,receipt=receipt,observed=observed,shore=shore,rehops=rehop,pin=witness)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
