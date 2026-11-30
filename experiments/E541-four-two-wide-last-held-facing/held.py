#!/usr/bin/env python3
"""Retune the last stock NES 4-2 hold before the early wide lift."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E541"
E444 = HERE.parent / "E444-four-two-later-strip-force-carry"
E449 = HERE.parent / "E449-four-two-complete-later-strip-phases"
E535 = HERE.parent / "E535-four-two-wide-lift-preparation"
E536 = HERE.parent / "E536-four-two-earlier-wide-release"
E540 = HERE.parent / "E540-four-two-wide-shore-vine-carry"
BRIDGE, SHORE, END, CHECK, PIPE_END = 6982, 7044, 7059, 7080, 7163
GAP, CAP, A, RB = 131, 40, 128, 65

spec = spec_from_file_location("e535", E535/"lift.py")
older = module_from_spec(spec)
spec.loader.exec_module(older)
carry, floor, window, prior = older.carry, older.floor, older.window, older.prior


def archived():
    old444 = carry.load(E444/"evidence.json")
    old449 = carry.load(E449/"evidence.json")
    records = (("E444","native-initial",old444["initial"]["native"]),
               ("E444","native-all",old444["all"]["native"]),
               ("E449","native",old449["native"]),
               ("E449","after-hold",carry.load(E449/"evidence-after-hold.json")))
    origins, controls, notes, terrain = {}, {}, {}, None
    updates = 0
    for ex,batch,expected in records:
        base = OUT.parent/ex/batch
        receipt = carry.load(base/"run.json")
        sha = carry.digest(base/"trace.csv")
        assert receipt["status"] == "complete" and receipt["counters"] == expected["counters"]
        assert sha == receipt["outputs_sha256"]["trace.csv"] == expected["trace_sha256"]
        tapes = {}
        for name,f,row in carry.observed(base):
            if f >= 6959:
                tapes.setdefault(name,{})[f] = row
        counts = Counter()
        for name,tape in tapes.items():
            for f in (6960,6961):
                row = tape[f]
                if not (carry.live(row) and (row[0xCE],row[0x1D],row[0x785],row[0x490],carry.camera(row)) == (176,0,5,255,745)
                        and tape[f-1][0x1D] != 0):
                    continue
                for date in range(f+1,f+5):
                    x,motion = window.motion(tape[date-1])
                    after = prior.trajectory(True,False,motion,tape[date][0x6fc])
                    assert (x+after[0],after) == window.motion(tape[date])
                    assert (tape[date][0xCE],tape[date][0x1D],tape[date][0x785],carry.camera(tape[date])) == (176,0,5+f-date,745)
                    updates += 1
                grid = {x:floor.tile(row,x,144) for x in (848,864,880,896,912)}
                assert list(grid.values()) == [0,0xc0,0xc1,0xc0,0]
                assert all(floor.tile(row,x,208) == 0x54 for x in (864,880,896))
                assert all(floor.tile(row,x,176) == floor.tile(row,x,192) == 0 for x in (864,880,896))
                assert terrain is None or terrain == grid
                terrain = grid
                pose = (f,*window.motion(row))
                label = f"{ex}/{batch}/{name}"
                if pose not in origins:
                    movie = base/"candidates"/f"{name}.fm2"
                    assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
                    controls[label] = movie,tape,f
                    origins[pose] = label
                counts[f] += 1
        notes[f"{ex}/{batch}"] = dict(trace_sha256=sha,admitted=dict(counts))
    return origins,controls,terrain,dict(receipts=notes,floor_matched=updates,unique=len(origins))


def references():
    movie = E536/"candidates/earlier-wide-lift.fm2"
    evidence = carry.load(E536/"evidence.json")["pinned"]
    observed,sha = carry.pin_samples(movie,OUT.parent/"E536/fceux-earlier-wide-lift-6971-a5")
    assert (carry.digest(movie),sha) == (evidence["movie_sha256"],evidence["trace_sha256"])
    route = E540/"candidates/wide-vine-source.fm2"
    vine,pin = carry.pin_samples(route,OUT.parent/"E540/fceux-wide-source")
    assert carry.x16(vine[7152]) == 21433
    return observed,vine,dict(e536=sha,e540=pin)


def held_steps(origins, start):
    active = {}
    for (date,x,motion),label in origins.items():
        if date == start and (motion not in active or x > active[motion][0]):
            active[motion] = x,label,()
    budget = 0
    states = {}
    for f in range(start+1,start+5):
        next_states = {}
        for motion,(x,label,path) in active.items():
            for after,pad in older.directions(True,False,motion):
                budget += 1
                moved = x+after[0]
                if after not in next_states or moved > next_states[after][0]:
                    next_states[after] = moved,label,path+(pad,)
        active = next_states
        states[f] = len(active)
    first = {(x//16-745,motion):(x,label,path) for motion,(x,label,path) in active.items() if x//16-745 >= GAP}
    highest = max(first.items(),key=lambda item:(item[1][0],item[0][0],item[0][1][3]))
    return first,budget,dict(layers=states,max_x16=highest[1][0],max_gap=max(gap for gap,_ in first),
                             retained=len(first),opposite_facing=sum(bool(m[3]!=m[4]) for _,m in first))


def solve(origins,grid,reference):
    work, outcomes, proposals = 0, {}, []
    for start in sorted({f for f,_,_ in origins}):
        standing, opening, held = held_steps(origins,start)
        work += opening
        leaves = {}
        for f in range(start+5,6973):
            if f >= 6970:
                for duration in (5,6,7):
                    arc = older.jump_arc(f,duration)
                    branch = standing
                    exact_head = None
                    for date in range(f,BRIDGE+1):
                        branch,work = older.step(branch,arc[date],grid,date==f,date==f,work)
                        if date == f+7:
                            exact_head = max((s[0] for s in branch.values()),default=None)
                    chosen = max(branch.items(),key=lambda item:(item[1][0],item[0][0],item[0][1][0]),default=None)
                    if chosen:
                        (gap,motion),(x,label,pads) = chosen
                        r = dict(launch=f,hold=duration,x16=x,raw=motion[0],gap=gap,source=label,pads=pads,head_x16=exact_head)
                        if motion[0] == CAP and (x,gap) > (carry.x16(reference[BRIDGE]),GAP):
                            proposals.append(r)
                        leaves[f"j{f}-a{duration}"] = r
                    else:
                        leaves[f"j{f}-a{duration}"] = None
            standing,work = older.step(standing,None,grid,True,False,work)
        outcomes[start] = dict(held=held,jumps=leaves)
    assert work <= 12_000_000
    # Prefer a new physical date or source phase before replaying a hold neighbor.
    best = {}
    for r in sorted(proposals,key=lambda item:(item["x16"],item["gap"],-item["launch"],-item["hold"]),reverse=True):
        best.setdefault((r["launch"],r["source"],r["pads"]),r)
    return list(best.values())[:3],dict(moves=work,origins=outcomes,qualified=len(best))


def prep_replays(proposals,sources,reference):
    grouped, receipts, options = {}, {}, []
    for i,plan in enumerate(proposals):
        label = plan["source"]
        _,_,first = sources[label]
        entries = grouped.setdefault(label,{})
        for length in sorted({plan["hold"],max(5,plan["hold"]-1),min(8,plan["hold"]+1)}):
            pads = list(plan["pads"]) + [RB]*(END-BRIDGE)
            for f in range(plan["launch"],plan["launch"]+length):
                pads[f-first-1] |= A
            entries[f"p{i}-a{length}"] = tuple(map(window.controller_text,pads)),plan
    carry.OUT = OUT
    total = 0
    for i,(label,entries) in enumerate(grouped.items()):
        movie,baseline,first = sources[label]
        work = carry.job_for(movie,first,END,((n,r[0]) for n,r in entries.items()),((first,END),))
        total += work["limits"]["max_emulated_frames"]
        assert total <= 24_000
        data,proof = carry.batch(f"prep-{i}",movie,work,True)
        unchanged = data.pop("baseline")
        assert all(unchanged[f] == baseline[f] for f in unchanged.keys() & baseline.keys())
        scored = {}
        for n,rows in data.items():
            plan = entries[n][1]
            if n.endswith(f"-a{plan['hold']}"):
                bridge = rows[BRIDGE]
                assert (carry.x16(bridge),bridge[0x57],carry.x16(bridge)//16-carry.camera(bridge)) == (plan["x16"],CAP,plan["gap"])
            r = rows[SHORE]
            x,y,raw,gap,state,_ = prior.mark(r)
            live = carry.live(r) and (y,raw,state) == (176,CAP,0)
            support = next((f for f in range(6983,7030) if older.lift_top(rows[f])),None)
            scored[n] = dict(shore=carry.pose(SHORE,r),first_lift=support,bridge=carry.pose(BRIDGE,rows[BRIDGE]),live=live)
            if live and gap >= GAP and (x,gap) > (carry.x16(reference[SHORE]),GAP):
                options.append((x,gap,-(support or END),n,proof,rows))
        receipts[label] = dict(receipt={k:v for k,v in proof.items() if k != "candidates"},runs=scored)
    return receipts, max(options,key=lambda row:row[:4],default=None)


def movie_for(name,proof):
    movie = OUT/proof["batch"]/"candidates"/f"{name}.fm2"
    assert carry.digest(movie) == proof["candidates"][movie.name]
    return movie


def plant(row):
    return any(row[0x0f+i] and row[0x16+i]==0x0d and row[0x6e+i]*256+row[0x87+i]==1352 for i in range(5))


def pin(movie,tape):
    window.OUT,window.FIRST,window.LAST = OUT,min(tape),max(tape)
    rows,sha = window.pin(movie,"wide-held-carry-offscreen")
    assert rows == tape
    target = HERE/"candidates/wide-held-carry.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie,target)
    observations = (6964,6965,6978,6982,6987,7002,7024,7052,7055,7146,7152,7155,7156,7157,7160)
    return dict(movie=target.relative_to(HERE).as_posix(),movie_sha256=carry.digest(target),trace_sha256=sha,
                matches=len(rows),points={f:carry.pose(f,rows[f]) for f in observations if f in rows})


def vine_and_pipes(best):
    if not best:
        return None,None
    x,gap,_,name,receipt,control = best
    base = movie_for(name,receipt)
    candidates = {}
    for launch,length in product((7003,7004),(20,22,24)):
        if older.lift_top(control[launch-1]) and not control[launch-1][0x6fc]&A:
            candidates[f"vine{launch}-a{length}"] = carry.route(7002,CHECK,[(launch,length)])
    if not candidates:
        return None,pin(base,control)
    job = carry.job_for(base,7002,CHECK,candidates.items(),((7002,CHECK),))
    assert job["limits"]["max_emulated_frames"] <= 8_000
    data,proof = carry.batch("vine",base,job,True)
    restored = data.pop("baseline")
    assert all(restored[f] == control[f] for f in restored.keys() & control.keys())
    phases = {}
    for n,rows in data.items():
        vines = [f for f,r in rows.items() if r[0x14] and r[0x1b] == 0x2f and r[0x73] == 4 and r[0x8c] == 0]
        if not vines or any(plant(r) for r in rows.values()):
            continue
        shore = rows[7055]
        if carry.x16(shore) == x+(7055-SHORE)*CAP and shore[0x57] == CAP and (shore[0xCE],shore[0x1D]) == (176,0):
            phases[n] = min(vines)
    clean = {k:v for k,v in proof.items() if k!="candidates"}
    if not phases:
        return dict(vine=clean,real_vines=phases),pin(base,control)
    selected = min(phases,key=lambda n:(phases[n],n != "vine7003-a22",n))
    via = movie_for(selected,proof)
    controls = data[selected]
    if not (controls[7056][0x1D] == 0 and controls[7056][0xCE] == 176):
        return dict(vine=clean,real_vines=phases),pin(via,{**control,**controls})
    varied = [(f"near17-tall{length}",carry.route(7056,PIPE_END,[(7057,17),(7088,length)])) for length in (29,30)]
    pipe_job = carry.job_for(via,7056,PIPE_END,varied,((7056,PIPE_END),))
    assert pipe_job["limits"]["max_emulated_frames"] <= 8_000
    pipes,pipe_receipt = carry.batch("pipes",via,pipe_job,True)
    unchanged = pipes.pop("baseline")
    assert all(unchanged[f] == controls[f] for f in unchanged.keys() & controls.keys())
    outcome = {}
    for label,rows in pipes.items():
        safe = [(f,r) for f,r in rows.items() if 7140 <= f <= 7160 and carry.live(r) and carry.camera(r) <= 1216
                and list(r[0x750:0x752]) == [47,0] and (r[0xCE],r[0x1D]) == (128,0)]
        farthest = max(safe,key=lambda v:carry.x16(v[1]),default=None)
        descent = rows[7146]
        outcome[label] = dict(farthest=carry.pose(*farthest) if farthest else None,
                              plant_free=not any(plant(r) for r in rows.values()),cape=carry.pose(7152,rows[7152]),
                              descent=carry.pose(7146,descent),
                              vertical={f"{a:04x}":descent[a] for a in (0x9f,0xb5,0xce,0x416,0x433,0x434,0x706,0x70a)})
    advance = max(outcome,key=lambda n:(outcome[n]["plant_free"],outcome[n]["cape"]["x"],n))
    return dict(vine=clean,real_vines=phases,selected=selected,pipe={k:v for k,v in pipe_receipt.items() if k!="candidates"},
                outcomes=outcome),pin(movie_for(advance,pipe_receipt),{**control,**controls,**pipes[advance]})


def run():
    seeds,sources,grid,proof = archived()
    reference, source, controls = references()
    choices,modeled = solve(seeds,grid,reference)
    attempts,best = prep_replays(choices,sources,reference)
    follow, selected = vine_and_pipes(best)
    controls["e536_points"] = {f:carry.pose(f,reference[f]) for f in (6964,6965,6978,6982,6987,7044)}
    controls["e540_points"] = {f:carry.pose(f,source[f]) for f in (7024,7052,7055,7146,7152,7155)}
    return dict(authenticated=proof,controls=controls,model=modeled,native=attempts,
                via_vine=follow,pinned=selected,e540_source=carry.pose(7152,source[7152]))


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
