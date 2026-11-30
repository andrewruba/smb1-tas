#!/usr/bin/env python3
"""Compare late 4-2 floor jumps in ordinary NES controller playback."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E520"
E519 = HERE.parent / "E519-four-two-held-floor-hop"
START, PACE, BRIDGE, SHORE, END = 6959, 6971, 6982, 7055, 7059

spec = spec_from_file_location("e519", E519 / "hop.py")
prior = module_from_spec(spec)
spec.loader.exec_module(prior)
carry, window, floor = prior.carry, prior.window, prior.floor


def controls():
    info = prior.controls()
    result = {}
    for label,(movie,rows,trace_sha) in info.items():
        source = prior.E512 if label == "E512" else prior.E516
        evidence = carry.load(source / "evidence.json")
        record = evidence["onward"]["pinned"] if label == "E512" else evidence["held_diagnostic"]
        assert carry.digest(movie) == record["movie_sha256"] and trace_sha == record["trace_sha256"]
        for date in range(6960,6970):
            row = rows[date]
            assert carry.live(row) and (row[0xce],row[0x1d],row[0x490]) == (176,0,255)
            assert row[0x700] == row[0x57] and row[0x57] >= 25 and not row[0x6fc] & 128
            assert all(floor.tile(row,x,144) in (0xc0,0xc1) for x in (880,896))
        result[label] = dict(movie_sha256=carry.digest(movie),trace_sha256=trace_sha,
                             floor=[carry.pose(f,rows[f]) for f in range(6960,6970)])
    return info,result


def route(movie, launch, length, prep, vine=None):
    original = carry.fm2.read_movie(movie)[3]
    initial = [prior.original_pad(row[1]) for row in original[START:launch-1]]
    if prep:
        initial[-1] = prep
    jumps = [(launch,length)]
    if vine:
        jumps.append(vine)
    return tuple(initial)+carry.route(launch-1,END,jumps)


def plans():
    named = {}
    preps = {"same":None,"left":carry.BRAKE,"both":carry.BOTH}
    for launch in range(6961,6970):
        preparations = ("same","left")
        lengths = (3,4,5,17,27) if launch in (6965,6966) else (5,17,27)
        for length, prep in product(lengths,preparations):
            named[f"j{launch}-a{length}-{prep}"] = (launch,length,preps[prep])
        if 6965 <= launch <= 6967:
            named[f"j{launch}-a17-both"] = (launch,17,preps["both"])
    return named


def replay(stage, movie, control, schedules, budget):
    carry.OUT = OUT
    job = carry.job_for(movie,START,END,schedules.items(),((START,END),))
    assert job["limits"]["max_emulated_frames"] <= budget
    data,receipt = carry.batch(stage,movie,job,True)
    unchanged = data.pop("baseline")
    assert all(unchanged[f] == control[f] for f in unchanged.keys() & control.keys())
    return data,receipt


def support(ram):
    for i in range(5):
        if (ram[0x0F+i] and ram[0x16+i] == 0x27 and ram[0x6E+i]*256+ram[0x87+i] == 940
                and carry.live(ram) and not ram[0x1D] and ram[0x03A2+i] != 255 and ram[0xCE] == ram[0xCF+i]-32):
            return True
    return False


def shore_ok(ram):
    return carry.live(ram) and (ram[0xce],ram[0x1d],ram[0x57]) == (176,0,40) and prior.gap(ram) >= 123


def view(rows,control):
    low_bump = None
    for f in range(6961,7000):
        if rows[f][0x784] != 16:
            continue
        tiles = [x for x in (864,880,896) if (floor.tile(rows[f-1],x,144),floor.tile(rows[f],x,144))
                 in ((0xc0,0x23),(0xc1,0x23))]
        if tiles:
            low_bump = dict(column=tiles[0],**carry.pose(f,rows[f]))
            break
    first_lift = next((f for f in range(6978,7030) if support(rows[f])),None)
    return dict(low_bump=low_bump,first_lift=carry.pose(first_lift,rows[first_lift]) if first_lift else None,
                checkpoints={f:carry.pose(f,rows[f]) | dict(dx16=carry.x16(rows[f])-carry.x16(control[f]))
                             for f in (PACE,BRIDGE,SHORE)}, dry=shore_ok(rows[SHORE]),
                live_bridge=carry.live(rows[BRIDGE]))


def expected_lift_date(rows):
    return [f for f in range(6988,7008) if support(rows[f]) and rows[f][0x57] == 40 and not rows[f][0x6fc] & 128]


def next_round(groups, control):
    lifted, clean = [], []
    for label,(_,rows,_,_) in groups.items():
        for name,tape in rows.items():
            result = view(tape,control)
            ground = expected_lift_date(tape)
            if ground and carry.x16(tape[ground[0]]) > carry.x16(control[ground[0]]) and prior.gap(tape[ground[0]]) >= 123:
                lifted.append((carry.x16(tape[ground[0]])-carry.x16(control[ground[0]]),label,name,ground[:2]))
            elif result["low_bump"] is None and result["live_bridge"] and tape[BRIDGE][0x57] == 40:
                dx = carry.x16(tape[BRIDGE])-carry.x16(control[BRIDGE])
                if dx > 0:
                    clean.append((dx,label,name,()))
    shortlist = lifted if lifted else clean
    unique = set()
    batches = {}
    for _,label,name,detail in sorted(shortlist,reverse=True):
        movie,_,_,base = groups[label]
        launch, hold, prep = base[name]
        signature = label,launch,prep if not lifted else tuple(detail)
        if signature in unique:
            continue
        unique.add(signature)
        cases = batches.setdefault(label,{})
        if lifted:
            for f, length in product(detail,(15,18,22)):
                if f+1 >= launch+hold+1:
                    cases[f"{name}-vine{f+1}-a{length}"] = route(movie,launch,hold,prep,(f+1,length))
        else:
            for length in (13,15,16,18,20,22):
                cases[f"{name}-fine{length}"] = route(movie,launch,length,prep)
        if len(unique) == 2:
            break
    assert sum(map(len,batches.values())) <= 12
    return batches


def cap_score(rows,control):
    x, gap = carry.x16(rows[SHORE]), prior.gap(rows[SHORE])
    return x-carry.x16(control[SHORE]),gap


def pin_best(candidates,control,kind):
    if not candidates:
        return None
    _,_,name,receipt,tape = max(candidates,key=lambda row:(row[0],row[1],row[2]))
    movie = OUT/receipt["batch"]/"candidates"/f"{name}.fm2"
    assert carry.digest(movie) == receipt["candidates"][movie.name]
    window.OUT,window.FIRST,window.LAST = OUT,START,END
    actual,sha = window.pin(movie,"late-hop")
    assert actual == tape
    retained = HERE/"candidates/late-hop.fm2"
    retained.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie,retained)
    return dict(movie=retained.relative_to(HERE).as_posix(),movie_sha256=carry.digest(retained),trace_sha256=sha,
                matches=len(actual),case=name,kind=kind,outcome=view(actual,control),
                late_head_sample=carry.pose(6973,actual[6973]))


def summarize(rows,receipt,control):
    def leader(items,frame):
        live = [n for n in items if carry.live(rows[n][frame]) and rows[n][frame][0x57] == 40]
        best = max(live,key=lambda n:(carry.x16(rows[n][frame]),prior.gap(rows[n][frame]),n),default=None)
        return (dict(case=best,**carry.pose(frame,rows[best][frame]),
                    dx16=carry.x16(rows[best][frame])-carry.x16(control[frame])) if best else None)

    views = {n:view(tape,control) for n,tape in rows.items()}
    by_launch = Counter(n.split("-")[0] for n,r in views.items() if r["low_bump"])
    dry = {n:r for n,r in views.items() if r["dry"]}
    return dict(receipt={k:v for k,v in receipt.items() if k!="candidates"},bump_by_launch=dict(by_launch),
                lifts=sum(r["first_lift"] is not None for r in views.values()),dry_shores=len(dry),
                best_pace=leader(rows,PACE),best_bridge=leader(rows,BRIDGE),best_shore=leader(dry,SHORE),
                shores={n:v["checkpoints"][SHORE] for n,v in dry.items()})


def run():
    info, authenticated = controls()
    reference = info["E512"][1]
    groups, summaries, candidates = {}, {}, []
    budget = 0
    for label,(movie,control,_) in info.items():
        configured = plans()
        schedules = {n:route(movie,*args) for n,args in configured.items()}
        rows,receipt = replay(label.lower(),movie,control,schedules,14_000)
        groups[label] = movie,rows,receipt,configured
        for name,tape in rows.items():
            launch,_,_ = configured[name]
            assert tape[launch-1][0xCE] == 176 and tape[launch-1][0x1D] == 0 and tape[launch][0x9F] >= 128
        budget += receipt["advances"]
        summaries[label] = summarize(rows,receipt,reference)
    assert budget <= 28_000 and sum(len(group[1]) for group in groups.values()) <= 130

    second, spent = {}, 0
    for label,cases in next_round(groups,reference).items():
        movie,control,_ = info[label]
        rows,proof = replay(f"fine-{label.lower()}",movie,control,cases,8_000)
        spent += proof["advances"]
        second[label] = summarize(rows,proof,reference)
        groups[f"fine-{label}"] = movie,rows,proof,{}
    assert spent <= 16_000

    phases = []
    for _,rows,receipt,parameters in groups.values():
        for name,tape in rows.items():
            dx,gap = cap_score(tape,reference)
            if shore_ok(tape[SHORE]) and (dx,gap) > (0,123):
                candidates.append((dx,gap,name,receipt,tape))
            elif parameters and shore_ok(tape[SHORE]) and dx == 0:
                measured = view(tape,reference)
                if measured["first_lift"] and measured["low_bump"] is None:
                    launch,_,prep = parameters[name]
                    phases.append((-launch,int(prep == carry.BRAKE),name,receipt,tape))
    pinned = pin_best(candidates,reference,"shore gain") if candidates else pin_best(phases,reference,"earlier lift phase")
    return dict(controls=authenticated,opening=summaries,follow=second,pinned=pinned)


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
