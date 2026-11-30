#!/usr/bin/env python3
"""Recheck the gap-133 walking handoff and its stock running restart."""

from collections import Counter
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E531"
E479 = HERE.parent / "E479-four-two-gap-133-restart"
E483 = HERE.parent / "E483-four-two-paired-crest-prep"
MOVIE = E479 / "candidates/faster-gap-133-shore.fm2"
PIN = OUT.parent / "E479/fceux-gain"
WALK, LAUNCH, FLOOR, HOLD, PACE, LAST = 6915, 6902, 6944, 6948, 6964, 7054
GAP, RB, A = 133, 65, 128

sys.path.insert(0,str(HERE.parent/"E320-four-two-fast-release-source"))
import carry

spec = spec_from_file_location("e479", E479/"restart.py")
older = module_from_spec(spec)
spec.loader.exec_module(older)
window = older.window


def p1(movie):
    return tuple(line.split("|")[2] for line in movie.read_text().splitlines() if line.startswith("|"))


def tile(row,x,y):
    column = x//16 % 32
    return row[(0x500 if column < 16 else 0x5d0)+column%16+y-32]


def contacts(tape):
    initial = next((carry.pose(f,row) for f,row in tape.items() if WALK <= f <= 6936 and row[0x785] == 16
                    and row[0x57] == 0 and row[0x490] == 254),None)
    pushes = [carry.pose(f,row) for f,row in tape.items() if 6925 <= f <= 6939 and row[0x785] == 16
              and row[0x57] == 0 and row[0x490] == 253 and carry.x16(row) > carry.x16(tape[f-1])]
    held = next((carry.pose(f,row) for f,row in tape.items() if 6942 <= f <= 6955 and row[0x785] == 1), None)
    footing = next((carry.pose(f,row) for f,row in tape.items() if 6937 <= f <= 6954 and row[0x1D] == 0
                    and row[0xCE] == 112),None)
    relevant = carry.pose(LAST,tape[LAST])
    dry = carry.live(tape[LAST]) and (relevant["speed"],relevant["y"],relevant["state"]) == (40,176,0)
    return dict(stop=initial,east_checks=len(pushes),last_east=pushes[-1] if pushes else None,
                floor=footing,hold=held,shore=relevant,dry=dry)


def archive():
    pinned, trace_sha = carry.pin_samples(MOVIE,PIN)
    gain = carry.load(E479/"evidence.json")["pin"]
    assert trace_sha == gain["trace_sha256"]
    assert carry.x16(pinned[6933]) == 12813 and (pinned[6933][0xce],pinned[6934][0xce]) == (69,72)
    assert (carry.x16(pinned[PACE]),carry.x16(pinned[LAST])) == (13573,17173)
    evidence = carry.load(E483/"evidence.json")
    routes, receipts = {"e479":(MOVIE,pinned)}, {}
    for label,key in (("coasts","receipt"),("coasts-remaining","completion_receipt")):
        folder = OUT.parent/"E483"/label
        receipt = carry.load(folder/"run.json")
        sha = carry.digest(folder/"trace.csv")
        assert receipt["status"] == "complete" and receipt["counters"] == evidence[key]["counters"]
        assert sha == evidence[key]["trace_sha256"] == receipt["outputs_sha256"]["trace.csv"]
        cases = {}
        for name,f,row in carry.observed(folder):
            if f >= WALK:
                cases.setdefault(name,{})[f] = row
        for name,tape in cases.items():
            if (tape[FLOOR][0xce],tape[FLOOR][0x1d],tape[FLOOR][0x785],carry.camera(tape[FLOOR])) != (112,0,5,680):
                continue
            movie = folder/"candidates"/f"{name}.fm2"
            assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
            routes[f"{label}/{name}"] = movie,tape
        receipts[label] = dict(trace_sha256=sha,trials=len(cases)-1)
    candidate = next(n for n in routes if n.endswith("/"+evidence["fastest"]))
    assert carry.x16(routes[candidate][1][LAST]) == carry.x16(pinned[LAST])
    return pinned,routes,candidate,dict(e479_movie=carry.digest(MOVIE),e479_trace=trace_sha,archives=receipts)


def walking(routes,paired):
    shown, proposals = {}, {}
    carry.OUT = OUT
    for label, seed in (("e479","e479"),("e483",paired)):
        movie,frame_rows = routes[seed]
        original = p1(movie)
        plans = {}
        for count,release in product(range(15,23),range(6934,6937)):
            buttons = list(original[WALK:LAST])
            for f in range(WALK+1,6924):
                buttons[f-WALK-1] = buttons[f-WALK-1][:-1]+("A" if f < LAUNCH+count else ".")
            for f in range(6934,release):
                buttons[f-WALK-1] = carry.NEUTRAL
            plans[f"hold{count}-run{release}"] = tuple(buttons)
        job = carry.job_for(movie,WALK,LAST,plans.items(),((WALK,LAST),))
        assert job["limits"]["max_emulated_frames"] <= 11_000
        tapes,receipt = carry.batch(f"walk-{label}",movie,job,True)
        unchanged = tapes.pop("baseline")
        assert all(unchanged[f] == frame_rows[f] for f in unchanged.keys() & frame_rows.keys())
        evidence = {}
        for name, tape in tapes.items():
            observed = contacts(tape)
            evidence[name] = observed
            exported = OUT/receipt["batch"]/"candidates"/f"{name}.fm2"
            assert carry.digest(exported) == receipt["candidates"][exported.name]
            proposals[f"walk-{label}/{name}"] = exported,tape
        receipt.pop("candidates")
        shown[label] = dict(receipt=receipt,first_contacts=dict(Counter(r["stop"]["frame"] for r in evidence.values() if r["stop"])),
                            last_east=dict(Counter(r["last_east"]["frame"] for r in evidence.values() if r["last_east"])),
                            dry_shores=sum(r["dry"] and r["shore"]["separation"]>=GAP for r in evidence.values()),
                            cases=evidence)
    assert sum(r["receipt"]["advances"] for r in shown.values()) <= 22_000
    return shown,proposals


def floor_roots(routes):
    phases, matches = {}, 0
    for label,(movie,tape) in routes.items():
        if any(row[0x785] == 16 and row[0x57] == 0 and row[0x490] == 254
               for f,row in tape.items() if WALK <= f < 6924):
            continue
        row = tape[FLOOR]
        if not (carry.live(row) and (row[0xCE],row[0x1D],row[0x785],row[0x490],carry.camera(row)) == (112,0,5,255,680)):
            continue
        assert [tile(row,x,144) for x in (800,816,832)] == [0xc0,0xc0,0]
        assert [tile(row,x,128) for x in (800,816,832)] == [0,0,0]
        x,motion = window.motion(row)
        phases.setdefault((680,x,motion),label)
        for f in range(FLOOR+1,PACE+1):
            if tape[f][0x490] != 255:
                break
            x,motion = window.motion(tape[f-1])
            grounded = not tape[f-1][0x1d]
            hop = bool(tape[f][0x6fc] & A and not tape[f-1][0x6fc] & A and grounded)
            motion_x, effect = older.horizontal(x,motion,tape[f][0x6fc],grounded,hop)
            assert (motion_x,effect) == window.motion(tape[f]), (label,f)
            expected = motion_x//16-x//16 if not tape[f][0x785] else 0
            assert carry.camera(tape[f])-carry.camera(tape[f-1]) == expected
            matches += 1
    return phases,matches


def exact(roots, incumbent):
    work = 0
    ground_masks = tuple(window.choices(True).values())
    air_masks = tuple(window.choices(False).values())

    @cache
    def offsets(motion,remaining):
        nonlocal work
        if not remaining:
            return 0,motion[0],()
        candidates = []
        for pad in air_masks:
            head,after = older.horizontal(0,motion,pad,False)
            work += 1
            if head < 0:
                continue
            tail = offsets(after,remaining-1)
            if tail is not None:
                candidates.append((head+tail[0],tail[1],(pad,*tail[2])))
        return max(candidates,default=None)

    active = {}
    for (cam,x,motion),label in roots.items():
        key = cam,motion
        if key not in active or x > active[key][0]:
            active[key] = x,label,()
    layers, winners, held = {}, {}, 0
    for date in range(FLOOR+1,6957):
        if date > HOLD:
            for (gap,motion),(x,seed,path) in active.items():
                assert x < 829*16
                if motion[2] < 25:
                    continue
                vertical_class = 28 if motion[2] >= 28 else 25
                for pad in air_masks:
                    x0,start = older.horizontal(x,motion,pad|A,True,True)
                    work += 1
                    if x0 < x:
                        continue
                    extra = offsets(start,PACE-date)
                    if extra is None:
                        continue
                    projected = x0+extra[0]
                    rank = projected, extra[1], gap
                    key = date,vertical_class,gap
                    if key not in winners or rank > winners[key][0]:
                        winners[key] = rank,dict(launch=date,vertical_class=vertical_class,seed=seed,pace_x16=projected,
                                                 gap=gap,speed=extra[1],pads=(*path,pad|A,*extra[2]))
        if date == 6956:
            break
        subsequent = {}
        for (cam_or_gap,motion),(x,seed,path) in active.items():
            for pad in ground_masks:
                moved,after = older.horizontal(x,motion,pad,True)
                work += 1
                if moved < x:
                    continue
                ref = moved//16-cam_or_gap if date == HOLD else cam_or_gap
                if date == HOLD:
                    held = max(held,moved)
                if date >= HOLD and ref < GAP:
                    continue
                key = ref,after
                if key not in subsequent or moved > subsequent[key][0]:
                    subsequent[key] = moved,seed,(*path,pad)
        active = subsequent
        layers[date] = len(active)
        assert work <= 8_000_000 and len(active) <= 150_000
    assert work <= 8_000_000
    podium = [result for _,result in winners.values()]
    podium.sort(key=lambda row:(row["launch"],row["vertical_class"],row["gap"]))
    best = max(podium,key=lambda row:(row["pace_x16"],row["speed"],row["gap"]))
    usable = [r for r in podium if r["speed"] == 40 and (r["pace_x16"],r["gap"]) > (carry.x16(incumbent[PACE]),GAP)]
    return sorted(usable,key=lambda r:(r["pace_x16"],r["gap"]),reverse=True)[:2],dict(moves=work,layers=layers,
                farthest_held_x16=held,best=best,leaders=podium)


def keep(movie,label,trace,begin,finish):
    window.OUT,window.FIRST,window.LAST = OUT,begin,finish
    rows,sha = window.pin(movie,label)
    assert rows == {f:trace[f] for f in range(begin,finish+1)}
    target = HERE/"candidates"/f"{label}.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie,target)
    return dict(movie=target.relative_to(HERE).as_posix(),movie_sha256=carry.digest(target),trace_sha256=sha,
                samples=len(rows),observation=contacts(trace))


def carry_shore(choices,routes,control):
    if not choices:
        return None
    root = 6887
    named = {}
    for i,r in enumerate(choices):
        source = routes[r["seed"]][0]
        start_rows = carry.fm2.read_movie(source)[3]
        baseline = carry.fm2.read_movie(MOVIE)[3]
        assert start_rows[:root] == baseline[:root]
        assert all((a[0],a[2]) == (b[0],b[2]) for a,b in zip(start_rows[root:LAST],baseline[root:LAST]))
        for hold,edge in product((1,2),range(6987,6990)):
            seq = list(p1(source)[root:LAST])
            for f,pad in enumerate(r["pads"],FLOOR+1):
                if r["launch"] <= f < r["launch"]+hold:
                    pad |= A
                seq[f-root-1] = window.controller_text(pad)
            for f in range(6987,6990):
                seq[f-root-1] = carry.RIGHT[:-1]+("A" if f == edge else ".")
            named[f"p{i}-a{hold}-edge{edge}"] = tuple(seq)
    carry.OUT = OUT
    job = carry.job_for(MOVIE,root,LAST,named.items(),((root,LAST),))
    assert len(named) <= 12 and job["limits"]["max_emulated_frames"] <= 9_500
    native,receipt = carry.batch("shore",MOVIE,job,True)
    base = native.pop("baseline")
    assert all(base[f] == control[f] for f in base.keys() & control.keys())
    observed = {n:contacts(tape) for n,tape in native.items()}
    improved = [n for n,r in observed.items() if r["dry"] and r["shore"]["separation"] >= GAP
                and (r["shore"]["x"],r["shore"]["separation"]) > (carry.x16(control[LAST])/16,GAP)]
    pinned = None
    if improved:
        name = max(improved,key=lambda n:(observed[n]["shore"]["x"],observed[n]["shore"]["separation"]))
        movie = OUT/"shore/candidates"/f"{name}.fm2"
        assert carry.digest(movie) == receipt["candidates"][movie.name]
        pinned = keep(movie,"faster-gap133",native[name],root,LAST)
    receipt.pop("candidates")
    return dict(receipt=receipt,results=observed,pinned=pinned)


def run():
    control,routes,paired,authentication = archive()
    approach,new = walking(routes,paired)
    roots,matched = floor_roots(routes | new)
    picks,model = exact(roots,control)
    late = carry_shore(picks,routes | new,control)
    altered = [(name,contacts(tape)) for name,(_,tape) in new.items()]
    extra = [(name,r) for name,r in altered if r["last_east"] and r["last_east"]["frame"] > 6933
             and r["last_east"]["camera"] <= 680]
    diagnostic = None
    if extra and not (late and late["pinned"]):
        name,_ = max(extra,key=lambda pair:(pair[1]["last_east"]["frame"],pair[1]["last_east"]["x"]))
        movie,tape = new[name]
        diagnostic = keep(movie,"later-east-correction",tape,WALK,LAST)
    return dict(authenticated=authentication,neighbors=approach,distinct_floor_phases=len(roots),
                checked_floor_updates=matched,model=model,shore=late,diagnostic=diagnostic)


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
