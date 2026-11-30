#!/usr/bin/env python3
"""Compare an actual farther-east stacked-brick contact in NES 4-2."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
OUT = EXP.parent/"local/experiments/E571"
E479 = EXP/"E479-four-two-gap-133-restart"
E483 = EXP/"E483-four-two-paired-crest-prep"
E531 = EXP/"E531-four-two-gap133-handoff-phases"
E570 = EXP/"E570-four-two-sparse-precrest"
ROOT_FRAME, CONTACT, CORRECTION, FLOOR, HELD, PACE = 6887, 6932, 6933, 6944, 6948, 6964
B, LB = "......B.",".L....B."

spec = spec_from_file_location("e531_handoff", E531/"handoff.py")
older = module_from_spec(spec)
spec.loader.exec_module(older)
carry,window = older.carry,older.window


def key(row):
    return window.motion(row),tuple(row[a] for a in (0xce,0x9f,0x1d,0x490,0x416,0x433,0x709,0x70a,0x785,0x0d))


def known(row):
    return (row[0xce],row[0x57],row[0x785],row[0x490],carry.camera(row))==(65,0,16,253,680) and carry.live(row)


def batch_samples(experiment, label, sha):
    folder=OUT.parent/experiment/label
    receipt=carry.load(folder/"run.json")
    assert receipt["status"]=="complete"
    assert carry.digest(folder/"trace.csv")==sha==receipt["outputs_sha256"]["trace.csv"]
    return folder,receipt


def earlier_contacts():
    e479=carry.load(E479/"evidence.json")
    e483=carry.load(E483/"evidence.json")
    e531=carry.load(E531/"evidence.json")
    origins=(
        ("E479","earlier-phase",e479["earlier"]["single_receipt"]),
        ("E479","earlier-phase-with-crest",e479["earlier"]["paired_receipt"]),
        ("E479","later-crest-phase",e479["phase_receipt"]),
        ("E483","coasts",e483["receipt"]),
        ("E483","coasts-remaining",e483["completion_receipt"]),
        ("E531","walk-e479",e531["neighbors"]["e479"]["receipt"]),
        ("E531","walk-e483",e531["neighbors"]["e483"]["receipt"]),
    )
    past,proof,floors=set(),{},{FLOOR:0,HELD:0,PACE:0}
    for e,label,reference in origins:
        sha=reference["trace_sha256"]
        folder,_=batch_samples(e,label,sha)
        count=0
        for _,f,row in carry.observed(folder):
            if f==CONTACT and known(row):
                past.add(key(row))
                count+=1
            if f==FLOOR and (row[0xce],row[0x1d],row[0x785],carry.camera(row))==(112,0,5,680):
                floors[FLOOR]=max(floors[FLOOR],carry.x16(row))
            if f==HELD and (row[0xce],row[0x1d],row[0x785],carry.camera(row))==(112,0,1,680):
                floors[HELD]=max(floors[HELD],carry.x16(row))
        proof[f"{e}/{label}"]=dict(trace_sha256=sha,qualified=count)
    return past,proof,floors


def archives():
    past,proof,high=earlier_contacts()
    phase=carry.load(E570/"evidence.json")["comparisons"]
    roots,new_notes={},{}
    for label,result in phase.items():
        observed=result["measured"]
        sha=observed["trace_sha256"]
        folder,receipt=batch_samples("E570",label,sha)
        counts=Counter()
        for case,f,row in carry.observed(folder):
            if f!=CONTACT or case=="baseline" or not known(row) or carry.x16(row)!=12798:
                continue
            counts["farthest"]+=1
            state=key(row)
            if state in past:
                continue
            counts["novel"]+=1
            movie=folder/"candidates"/f"{case}.fm2"
            assert carry.digest(movie)==receipt["candidate_sha256"][movie.name]
            roots.setdefault(state,(case,movie,row))
        new_notes[label]=dict(trace_sha256=sha,**counts)
    selected=sorted(roots.values(),key=lambda v:(v[2][0x705],v[0]))[:24]
    return selected,dict(older=proof,older_distinct=len(past),newer=new_notes,
                         distinct_new=len(roots),tested=len(selected)),high


def native(roots,control):
    movie=older.MOVIE
    base=older.p1(movie)
    inputs=carry.fm2.read_movie(movie)[3]
    plans,checks={},{}
    for case,source,row in roots:
        source_inputs=carry.fm2.read_movie(source)[3]
        assert source_inputs[:ROOT_FRAME]==inputs[:ROOT_FRAME]
        assert all((a[0],a[2])==(b[0],b[2]) for a,b in zip(source_inputs[ROOT_FRAME:CONTACT],inputs[ROOT_FRAME:CONTACT]))
        prefix=older.p1(source)[ROOT_FRAME:CONTACT]
        for option,mask in (("coast",B),("left",LB)):
            label=f"{case}-{option}"
            plans[label]=prefix+(mask,)+base[CORRECTION:PACE]
            checks[label]=row
    carry.OUT=OUT
    job=carry.job_for(movie,ROOT_FRAME,PACE,plans.items(),((ROOT_FRAME,PACE),))
    assert len(job["trials"])<=48 and job["limits"]["max_emulated_frames"]<=11_000
    rows,proof=carry.batch("later-handoff",movie,job,True)
    assert all(control[f]==r for f,r in rows.pop("baseline").items())
    out,stats,matched={}, {},0
    for n,tape in rows.items():
        assert tape[CONTACT]==checks[n]
        matched+=1
        r=tape[CORRECTION]
        shoved=(r[0x785],r[0x57],r[0x490],carry.camera(r))==(16,0,253,680) and carry.x16(r)>carry.x16(tape[CONTACT])
        stats[n]=dict(corrected=shoved,positions={f:carry.pose(f,tape[f]) for f in (CORRECTION,FLOOR,HELD,PACE)})
        if not shoved:
            continue
        trial=OUT/"later-handoff/candidates"/f"{n}.fm2"
        assert carry.digest(trial)==proof["candidates"][trial.name]
        out[n]=(trial,tape)
    positions = (CORRECTION, FLOOR, HELD, PACE)
    maxima = {f:max(sample["positions"][f]["x"] for sample in stats.values()) for f in positions}
    return out,dict(receipt={k:v for k,v in proof.items() if k!="candidates"},matches=matched,
                    east_corrections=sum(t["corrected"] for t in stats.values()),maxima=maxima)


def timer_facing(control):
    stock = older.p1(older.MOVIE)
    other = older.older.SOURCE
    parents = (("e479", older.MOVIE), ("e474", other))
    plans = {}
    for name, movie in parents:
        inputs = carry.fm2.read_movie(movie)[3]
        reference = carry.fm2.read_movie(older.MOVIE)[3]
        assert inputs[:ROOT_FRAME] == reference[:ROOT_FRAME]
        assert all((a[0], a[2]) == (b[0], b[2])
                   for a, b in zip(inputs[ROOT_FRAME:6900], reference[ROOT_FRAME:6900]))
        for coasts in range(16):
            seq = list(older.p1(movie)[ROOT_FRAME:6900] + stock[6900:PACE])
            for frame in range(6891, 6900):
                assert seq[frame-ROOT_FRAME-1] == "R.....B."
                seq[frame-ROOT_FRAME-1] = "R......."
            seq[6901-ROOT_FRAME-1] = "R......."
            seq[6902-ROOT_FRAME-1] = "R......A"
            for frame in range(6903, 6919):
                seq[frame-ROOT_FRAME-1] = "R.....BA"
            for frame in range(6919-coasts, 6919):
                seq[frame-ROOT_FRAME-1] = "......BA"
            plans[f"{name}-c{coasts:02d}"] = tuple(seq)

    expired = plans["e479-c00"]
    current = list(expired)
    current[6891-ROOT_FRAME-1:6899-ROOT_FRAME] = stock[6891-1:6899]
    plans["e479-live-timer"] = tuple(current)
    current = list(expired)
    current[6902-ROOT_FRAME-1] = "R.....BA"
    plans["e479-rearm"] = tuple(current)

    carry.OUT = OUT
    job = carry.job_for(older.MOVIE, ROOT_FRAME, PACE, plans.items(), ((ROOT_FRAME, PACE),))
    assert len(job["trials"]) == 34 and job["limits"]["max_emulated_frames"] <= 11_000
    rows, proof = carry.batch("timer-facing", older.MOVIE, job, True)
    assert all(control[f] == r for f, r in rows.pop("baseline").items())
    routes, footings, main = {}, Counter(), {}
    points = (6899, 6900, 6901, 6902, 6910, 6919, 6920, 6924, 6925, CORRECTION, FLOOR, HELD, PACE)
    for name, tape in rows.items():
        movie = OUT/"timer-facing/candidates"/f"{name}.fm2"
        assert carry.digest(movie) == proof["candidates"][movie.name]
        routes[name] = movie, tape
        if name.split("-")[1].startswith("c"):
            assert all(tape[f][0x57] == 40 and carry.x16(tape[f])-carry.x16(tape[6890]) == 40*(f-6890)
                       for f in range(6891, 6900))
            assert (tape[6901][0x57], tape[6901][0x33], tape[6901][0x783]) == (24, 1, 0)
            assert (tape[6902][0x57], tape[6902][0x33], tape[6902][0x783]) == (24, 1, 0)
            first_stop = next(f for f in range(6910, 6925) if tape[f][0x785] == 16)
            footings[first_stop,carry.camera(tape[first_stop])] += 1
            main[name] = tape
    best = max(main, key=lambda n:(carry.x16(main[n][FLOOR]),carry.x16(main[n][HELD]),n))
    selected = {name:rows[name] for name in ("e479-c00",best,"e479-live-timer","e479-rearm")}
    selected["control"] = control
    samples = {name:{f:dict(carry.pose(f, tape[f]),cached=tape[f][0x700],running_timer=tape[f][0x783])
                     for f in points}
               for name,tape in selected.items()}
    return routes,dict(receipt={k:v for k,v in proof.items() if k!="candidates"},walking_facing_one=len(main),
                       first_stops=[dict(frame=f,camera=c,count=n) for (f,c),n in sorted(footings.items())],
                       best=best,selected=samples)


def held_screen(phases):
    active = {}
    for cam, x, motion in phases:
        active[cam, motion] = max(x, active.get((cam, motion), 0))
    moves, sizes = 0, {}
    for f in range(FLOOR+1, HELD+1):
        following = {}
        for (cam, motion), x in active.items():
            for pad in window.choices(True).values():
                moved, after = older.older.horizontal(x, motion, pad, True)
                moves += 1
                if moved >= x:
                    following[cam, after] = max(moved, following.get((cam, after), 0))
        active = following
        sizes[f] = len(active)
    qualifying = sum(x//16-cam >= older.GAP for (cam, _), x in active.items())
    return dict(moves=moves, layers=sizes, gap133_states=qualifying, held_max=max(active.values(), default=0))


def keep_contact(routes, control):
    choices = []
    for name, (movie, tape) in routes.items():
        row = tape[CORRECTION]
        if known(tape[CONTACT]) and (row[0xce], row[0x785], row[0x490], carry.camera(row)) == (69, 16, 253, 680):
            x = carry.x16(row)
            if x > carry.x16(control[CORRECTION]):
                choices.append((x, carry.x16(tape[FLOOR]), name, movie, tape))
    if not choices:
        return None
    _, _, name, movie, tape = max(choices, key=lambda v:v[:3])
    window.OUT, window.FIRST, window.LAST = OUT, ROOT_FRAME, PACE
    rows, sha = window.pin(movie, "later-contact-diagnostic")
    assert tape == rows
    return dict(case=name, path=str(movie.relative_to(EXP.parent)), movie_sha256=carry.digest(movie),
                trace_sha256=sha, matches=len(rows), points={f:carry.pose(f, rows[f]) for f in
                (6924, 6925, CONTACT, CORRECTION, FLOOR, HELD, PACE)})


def keep_landing(routes,high):
    choices=[]
    for label,(movie,tape) in routes.items():
        r=tape[FLOOR]
        if not (carry.live(r) and (r[0xce],r[0x1d],r[0x785],carry.camera(r))==(112,0,5,680)):
            continue
        fx,hx=carry.x16(r),carry.x16(tape[HELD])
        if fx>high[FLOOR] or (hx>high[HELD] and tape[HELD][0x785]==1):
            choices.append((fx,hx,label,movie,tape))
    if not choices:
        return None
    _,_,label,movie,tape=max(choices,key=lambda q:q[:3])
    window.OUT,window.FIRST,window.LAST=OUT,ROOT_FRAME,PACE
    rows,sha=window.pin(movie,"later-sparse-landing")
    assert rows==tape
    target=HERE/"candidates/later-sparse-landing.fm2"
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(movie.read_bytes())
    return dict(case=label,movie=target.relative_to(HERE).as_posix(),movie_sha256=carry.digest(target),trace_sha256=sha,
                matches=len(rows),points={f:carry.pose(f,rows[f]) for f in (CONTACT,CORRECTION,FLOOR,HELD,PACE)})


def run():
    control,_,_,auth=older.archive()
    assert (carry.x16(control[CONTACT]),carry.x16(control[PACE]))==(12797,13573)
    seeds,opening,high=archives()
    for f in high:
        high[f]=max(high[f],carry.x16(control[f]))
    routes,prepared=native(seeds,control)
    first_phases,_=older.floor_roots(routes)
    first_held=held_screen(first_phases)
    added,facing=timer_facing(control)
    routes.update(added)
    phases,ground_checks=older.floor_roots(routes)
    held=first_held if phases.keys()==first_phases.keys() else held_screen(phases)
    leaders,model=older.exact(phases,control) if held["gap133_states"] else ([],None)
    older.OUT,older.HERE=OUT,HERE
    shore=older.carry_shore(leaders,routes,control)
    pinned=keep_landing(routes,high) if not shore or not shore["pinned"] else None
    contact=keep_contact(routes,control) if not pinned and not (shore and shore["pinned"]) else None
    return dict(control=auth,archives=opening,old_high=high,prepared=prepared,ground_checks=ground_checks,
                first_held=first_held,facing=facing,distinct_floors=len(phases),held=held,
                model=model,shore=shore,pinned=pinned,contact=contact)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
