#!/usr/bin/env python3
"""Measure early walking and running takeoffs on the shifted NES 4-2 shelf."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/"local/experiments/E586"
E582 = HERE.parent/"E582-four-two-shifted-side-force"
spec = spec_from_file_location("e582_force",E582/"force.py")
shifted = module_from_spec(spec)
spec.loader.exec_module(shifted)
foot, carry, older, window = shifted.foot, shifted.carry, shifted.older, shifted.window
FLOOR, HELD, CAP, END, SHORE = 6945, 6949, 6965, 6984, 7055
RB, A = 65, 128


def authenticate():
    report = carry.load(E582/"evidence.json")["pin"]
    movie = E582/report["path"]
    rows, trace = carry.pin_samples(movie,shifted.OUT/"fceux-shifted-gap")
    assert (carry.digest(movie), trace) == (report["movie_sha256"],report["trace_sha256"])
    old, _, _, previous = older.archive()
    assert (carry.x16(rows[FLOOR]),rows[FLOOR][0xce],rows[FLOOR][0x1d],rows[FLOOR][0x785]) == (12925,112,0,5)
    fields = (0xce,0x1d,0x57,0x700,0x705,0x33,0x45,0x783,0x785,0x490,0x09f,0x0433)
    for frame in range(FLOOR,SHORE+1):
        assert [old[frame-1][a] for a in fields] == [rows[frame][a] for a in fields]
        assert (carry.x16(old[frame-1]),carry.camera(old[frame-1])) == (carry.x16(rows[frame]),carry.camera(rows[frame]))
    return movie, rows, dict(movie_sha256=report["movie_sha256"],trace_sha256=trace,
                             aligned_fields=fields,aligned_samples=SHORE-FLOOR+1,prior=previous)


def projected(rows):
    horizontal = older.older.horizontal
    initial = window.motion(rows[FLOOR])
    state = initial
    for f in range(FLOOR+1,CAP+1):
        planted = rows[f-1][0x1d]==0
        state = horizontal(*state,rows[f][0x6fc],planted,f==6952)
        assert state == window.motion(rows[f])
        assert rows[f][0x490]==255

    active = {initial[1]:(initial[0],())}
    maxima, sizes, moves = {}, {}, 0
    air, ground = window.choices(False).values(), window.choices(True).values()
    for date in range(FLOOR+1,6952):
        if date>=6950:
            for motion, (x,prefix) in active.items():
                cached = motion[2]
                if cached<25:
                    continue
                assert x<828*16
                jump_class = 28 if cached>=28 else 25
                for launch in air:
                    pad = launch|A
                    after_x, after = horizontal(x,motion,pad,True,True)
                    moves += 1
                    for _ in range(date+1,CAP+1):
                        after_x, after = horizontal(after_x,after,RB,False)
                        moves += 1
                    result = dict(frame=date,jump_class=jump_class,pads=[*prefix,pad],projected_x16=after_x,
                                  raw=after[0],takeoff_x16=x,cached=cached)
                    key = date,jump_class
                    rank = after_x, after[0], x
                    if key not in maxima or rank>maxima[key][0]:
                        maxima[key] = rank,result
            if date==6951:
                break
        next_layer = {}
        for motion, (x,prefix) in active.items():
            for pad in ground:
                after_x, after = horizontal(x,motion,pad,True)
                moves += 1
                if after_x<x or (date==HELD and after_x<813*16):
                    continue
                if after not in next_layer or after_x>next_layer[after][0]:
                    next_layer[after] = after_x,(*prefix,pad)
        active = next_layer
        sizes[date] = len(active)
        assert moves<=250_000 and len(active)<=20_000
    assert moves<=250_000
    return [value[1] for _,value in sorted(maxima.items())],dict(checks=moves,layers=sizes,control_checks=CAP-FLOOR)


def schedules(movie, running):
    p1 = older.p1(movie)
    rb = window.controller_text(RB)
    plans = {}
    for date, size in product(range(FLOOR+1,HELD+1),range(1,5)):
        plans[f"walk-{date}-a{size}"] = p1[FLOOR:date-1]+tuple(
            rb[:-1]+("A" if f<date+size else ".") for f in range(date,END+1))
    for lead in running:
        date = lead["frame"]
        for size in (1,3):
            prefix = tuple(window.controller_text(mask) for mask in lead["pads"])
            if size>1:
                prefix += (rb[:-1]+"A",)*(size-1)
            plans[f"run-{date}-j{lead['jump_class']}-a{size}"] = prefix+(rb,)*(END-FLOOR-len(prefix))
    assert len(plans)<=24
    return plans


def contacts(tape, launch):
    first = next((f for f in range(launch+1,END+1)
                  if (tape[f][0xce],tape[f][0x1d])==(112,0) and carry.x16(tape[f])<=828*16),None)
    second = next((f for f in range(launch+1,END+1)
                   if (tape[f][0xce],tape[f][0x1d])==(112,0) and carry.x16(tape[f])>=852*16),None)
    events = [launch-1,launch,HELD,CAP,END]+[f for f in (first,second) if f]
    fields = ("frame","x","y","state","camera","separation","speed","force","timer","collision")
    points = {}
    for f in sorted(set(events)):
        row = carry.pose(f,tape[f])
        points[f] = {key:row[key] for key in fields}|{"cache":tape[f][0x700]}
    return dict(first=first,second=second,points=points)


def rehop(movie, rows, paths, details):
    found = []
    for name, p in details.items():
        if not name.startswith("walk") or not p["first"] or p["points"][HELD]["separation"]<133:
            continue
        x = p["points"][p["first"]]["x"]
        found.append((p["first"],-x,name))
    schedules = {}
    rb = window.controller_text(RB)
    for first, _, name in sorted(found)[:2]:
        current,tape = paths[name]
        ready = [f+1 for f in range(first,6964) if (tape[f][0xce],tape[f][0x1d])==(112,0) and tape[f][0x700]>=25]
        for f in ready[:2]:
            schedules[f"{name}-rehop-{f}"] = older.p1(current)[FLOOR:f-1]+(rb[:-1]+"A",)+(rb,)*(END-f)
    if not schedules:
        return {},None
    output, receipt = foot.replay("rehops",movie,rows,FLOOR,END,schedules,8_200)
    return output,dict(receipt=receipt,observed={n:contacts(t,int(n[-4:])) for n,(_,t) in output.items()})


def progress(tape, control, contact, original_contact):
    return (carry.live(tape[END]) and carry.x16(tape[HELD])>=813*16
            and carry.camera(tape[HELD])==680 and tape[END][0x57]==40 and carry.x16(tape[END])//16-carry.camera(tape[END])>=133
            and (carry.x16(tape[END])>carry.x16(control[END]) or
                 (contact["second"] and contact["second"]<original_contact["second"]
                  and carry.x16(tape[END])==carry.x16(control[END]))))


def carry_shore(movie, rows, selected):
    name, early, early_tape = selected
    replacement, stock = older.p1(early), older.p1(movie)
    plans = {}
    for edge in range(6988,6991):
        suffix = list(stock[END:SHORE])
        for f in range(6988,6991):
            suffix[f-END-1] = window.controller_text(RB|(A if f==edge else 0))
        plans[f"edge-{edge}"] = replacement[FLOOR:END]+tuple(suffix)
    results, receipt = foot.replay("shore",movie,rows,FLOOR,SHORE,plans,8_000)
    assert all(tape[f]==r for _,tape in results.values() for f,r in early_tape.items())
    scored = {n:carry.pose(SHORE,tape[SHORE]) for n,(_,tape) in results.items()}
    eligible = [n for n,p in scored.items() if (p["state"],p["y"],p["speed"],p["separation"])==(0,176,40,133)
                and p["x"]>carry.x16(rows[SHORE])/16]
    if not eligible:
        return dict(root=name,receipt=receipt,shore=scored,pin=None)
    n = max(eligible,key=lambda n:scored[n]["x"])
    candidate,tape = results[n]
    window.OUT, window.FIRST, window.LAST = OUT, FLOOR, SHORE
    fceux, sha = window.pin(candidate,"earlier-shifted-shore")
    assert fceux==tape
    target = HERE/"candidates/earlier-shifted-shore.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(candidate,target)
    return dict(root=name,receipt=receipt,shore=scored,pin=dict(name=n,movie=target.relative_to(HERE).as_posix(),
                movie_sha256=carry.digest(target),trace_sha256=sha,matches=len(fceux)))


def pin_shelf(paths, observed, original):
    targets = []
    for name, p in observed.items():
        date = p["second"]
        if date is None or date>=original["second"]:
            continue
        support = p["points"][date]
        if (support["speed"],support["separation"]) == (40,133):
            targets.append((date,-support["x"],name))
    if not targets:
        return None
    date, _, name = min(targets)
    movie, tape = paths[name]
    window.OUT, window.FIRST, window.LAST = OUT, FLOOR, END
    original_start, sha = window.pin(movie,"earlier-second-brick")
    assert original_start==tape
    return dict(name=name,movie=movie.relative_to(ROOT).as_posix(),movie_sha256=carry.digest(movie),
                trace_sha256=sha,matches=len(tape),first_support=carry.pose(date,tape[date]),
                bridge=carry.pose(END,tape[END]))


def run():
    movie,rows,auth = authenticate()
    foot.OUT = OUT
    leads, model = projected(rows)
    proposals = schedules(movie,leads)
    paths, receipt = foot.replay("takeoffs",movie,rows,FLOOR,END,proposals,8_200)
    details = {name:contacts(tape,int(name.split("-")[1])) for name,(_,tape) in paths.items()}
    for lead in leads:
        name = f"run-{lead['frame']}-j{lead['jump_class']}-a1"
        _, tape = paths[name]
        assert (carry.x16(tape[CAP]),tape[CAP][0x57]) == (lead["projected_x16"],lead["raw"])
    original = contacts(rows,6952)
    more, rehops = rehop(movie,rows,paths,details)
    separate = details| (rehops["observed"] if rehops else {})
    all_paths = paths|more
    leaders = [(n,*all_paths[n]) for n,p in separate.items() if progress(all_paths[n][1],rows,p,original)]
    best = max(leaders,key=lambda candidate:carry.x16(candidate[2][END])) if leaders else None
    shore = carry_shore(movie,rows,best) if best else None
    diagnostic = pin_shelf(paths,details,original) if not (shore and shore["pin"]) else None
    return dict(authenticated=auth,model=model,running=leads,launches=receipt,original=original,observed=details,
                returned=sum(p["first"] is not None for p in details.values()),rehops=rehops,shore=shore,diagnostic=diagnostic)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
