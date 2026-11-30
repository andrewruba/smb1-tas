#!/usr/bin/env python3
"""Compare measured early wide NES 4-2 floor forces and lift approach."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
OUT = EXP.parent / "local/experiments/E546"
E215 = EXP / "E215-four-two-shelf-coast-force"
E441 = EXP / "E441-four-two-west-lift-contact"
E541 = EXP / "E541-four-two-wide-last-held-facing"
FIRST, BRIDGE, SHORE, END = 6959, 6982, 7044, 7056
CAP, A, RB = 40, 128, 65

spec = spec_from_file_location("e541", E541/"held.py")
later = module_from_spec(spec)
spec.loader.exec_module(later)
carry, floor, window, prior, lift = later.carry, later.floor, later.window, later.prior, later.older


def archive():
    folder = OUT.parent/"E215/coast-001"
    report = carry.load(E215/"evidence.json")
    receipt = carry.load(folder/"run.json")
    assert receipt["status"] == "complete" and receipt["counters"] == report["counters"]
    assert carry.digest(folder/"run.json") == report["run_manifest_sha256"]
    sha = carry.digest(folder/"trace.csv")
    assert sha == report["trace_sha256"] == receipt["outputs_sha256"]["trace.csv"]
    tapes = {}
    for label,f,row in carry.observed(folder):
        if FIRST-1 <= f <= FIRST+4:
            tapes.setdefault(label,{})[f] = row
    starts, sources, counts, geometry = {}, {}, Counter(), None
    matched = 0
    for label,tape in tapes.items():
        r = tape[FIRST]
        x,motion = window.motion(r)
        timer = r[0x785]
        if not (869*16 <= x < 872*16 and carry.live(r)
                and (r[0xce],r[0x1d],r[0x490],carry.camera(r)) == (176,0,255,745)
                and tape[FIRST-1][0x1d] != 0 and timer in (3,4,5)):
            continue
        last = FIRST+timer-1
        for f in range(FIRST+1,last+1):
            before,move = window.motion(tape[f-1])
            after = prior.trajectory(True,False,move,tape[f][0x6fc])
            assert (before+after[0],after) == window.motion(tape[f])
            assert (tape[f][0xce],tape[f][0x1d],tape[f][0x785],carry.camera(tape[f])) == (176,0,1+last-f,745)
            matched += 1
        tiles = {x:floor.tile(r,x,144) for x in (848,864,880,896,912)}
        assert list(tiles.values()) == [0,0xc0,0xc1,0xc0,0]
        assert all(floor.tile(r,c,208) == 0x54 for c in (864,880,896))
        assert all(floor.tile(r,c,176) == floor.tile(r,c,192) == 0 for c in (864,880,896))
        assert geometry is None or geometry == tiles
        geometry = tiles
        movie = folder/"candidates"/f"{label}.fm2"
        assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
        starts.setdefault((last,x,motion),label)
        sources[label] = movie,tape
        counts[last] += 1
    return starts,sources,geometry,dict(trace_sha256=sha,admitted=counts,unique=len(starts),matched=matched)


def references(geometry):
    movie = E441/"candidates/lift-fast-shore.fm2"
    rows,sha = carry.pin_samples(movie,OUT.parent/"E441/fceux-earlier-thin-strip-a6-on-6970-left-prep")
    assert (carry.x16(rows[BRIDGE]),carry.x16(rows[SHORE])) == (14684,17164)
    arc = lift.jump_arc(6970,6)
    compared = 0
    for f in range(max(6964,min(rows)+1),BRIDGE+1):
        before,motion = window.motion(rows[f-1])
        after = prior.trajectory(f <= 6970,f == 6970,motion,rows[f][0x6fc])
        assert (before+after[0],after) == window.motion(rows[f])
        if f in arc:
            assert arc[f][:2] == (rows[f][0xce],carry.signed(rows[f][0x9f]))
            assert lift.clear(before+after[0],arc[f],geometry)
        compared += 1
    pin = carry.load(E541/"evidence.json")["pinned"]
    movie = E541/pin["movie"]
    later_shore,later_sha = carry.pin_samples(movie,OUT.parent/"E541/fceux-wide-held-carry-offscreen")
    assert later_sha == pin["trace_sha256"] and carry.digest(movie) == pin["movie_sha256"]
    assert (carry.x16(later_shore[BRIDGE]),carry.x16(later_shore[SHORE])) == (14643,17123)
    return rows,later_shore,dict(trace_sha256=sha,reproduced=compared,e541_reference=later_sha,
                                shore=carry.pose(SHORE,rows[SHORE]),bridge=carry.pose(BRIDGE,rows[BRIDGE]))


def held(starts, last):
    active = {}
    for (date,x,motion),label in starts.items():
        if date == last and (motion not in active or x > active[motion][0]):
            active[motion] = x,label,()
    count = 0
    for f in range(FIRST+1,last+1):
        moved = {}
        for motion,(x,label,path) in active.items():
            for after,pad in lift.directions(True,False,motion):
                count += 1
                end = x+after[0]
                if after not in moved or end > moved[after][0]:
                    moved[after] = end,label,path+(pad,)
        active = moved
    return {(x//16-745,m):v for m,v in active.items() if (x:=v[0])//16-745 >= 131}, count, max(x for x,_,_ in active.values())


def first_denied_step(states, launch, date, profile):
    farthest, count = 0, 0
    for (_,motion),(x,_,_) in states.items():
        if date == launch and (motion[2] < 25 or x >= 909*16):
            continue
        for after,_ in lift.directions(date == launch,date == launch,motion):
            count += 1
            farthest = max(farthest,x+after[0])
    return dict(frame=date,x16=farthest,y=profile[date][0]),count


def score(starts, geometry, reference, later_shore):
    leaders, work, qualifies = {}, 0, []
    for last in sorted({d for d,_,_ in starts}):
        ground,count,farthest = held(starts,last)
        work += count
        leaders[last] = group = dict(last_x16=farthest,held_states=len(ground),bridges={})
        for f in range(last+1,6972):
            if not ground:
                break
            if 6968 <= f:
                for length in range(4,8):
                    profile = lift.jump_arc(f,length)
                    air = ground
                    entry = group["bridges"][f"j{f}-a{length}"] = {}
                    for g in range(f,BRIDGE+1):
                        before = air
                        air,work = lift.step(before,profile[g],geometry,g==f,g==f,work)
                        if not air:
                            denied,extra = first_denied_step(before,f,g,profile)
                            work += extra
                            entry["denied"] = denied
                            break
                    for minimum in (131,132):
                        ordered = ((separation,x,label,pads) for (separation,motion),(x,label,pads) in air.items()
                                   if separation >= minimum and motion[0] == CAP)
                        best = max(ordered,key=lambda a:(a[1],a[0]),default=None)
                        if best:
                            gap,x,label,pads = best
                            result = dict(gap=gap,x16=x,label=label,pads=pads,launch=f,hold=length)
                            entry[minimum] = result
                            if (gap >= 132 and x >= carry.x16(later_shore[BRIDGE])) or x > carry.x16(reference[BRIDGE]):
                                qualifies.append(result)
            ground,work = lift.step(ground,None,geometry,True,False,work)
    assert work <= 12_000_000
    unique = {(r["label"],r["pads"],r["hold"]):r for r in qualifies}
    ranked = sorted(unique.values(),key=lambda r:(r["gap"],r["x16"],-r["launch"],-r["hold"]),reverse=True)
    return ranked[:4],dict(moves=work,cohorts=leaders,qualifying=len(unique))


def plays(plans, sources, reference, later_shore):
    carry.OUT = OUT
    groups, outcomes, best = {}, {}, None
    for i,recipe in enumerate(plans):
        for length in (recipe["hold"],recipe["hold"]+1):
            pads = list(recipe["pads"])+[RB]*(END-BRIDGE)
            for f in range(recipe["launch"],recipe["launch"]+length):
                pads[f-FIRST-1] |= A
            groups.setdefault(recipe["label"],{})[f"p{i}-a{length}"] = tuple(map(window.controller_text,pads)),recipe
    total = 0
    for i,(label,variants) in enumerate(groups.items()):
        movie,control = sources[label]
        job = carry.job_for(movie,FIRST,END,((n,r[0]) for n,r in variants.items()),((FIRST,END),))
        total += job["limits"]["max_emulated_frames"]
        assert total <= 32_000
        rows,proof = carry.batch(f"prep-{i}",movie,job,True)
        restored = rows.pop("baseline")
        assert all(restored[f] == ram for f,ram in control.items() if f in restored)
        measured = {}
        for n,tape in rows.items():
            _,plan = variants[n]
            bridge = tape[BRIDGE]
            if n.endswith(f"-a{plan['hold']}"):
                assert (carry.x16(bridge),bridge[0x57],carry.x16(bridge)//16-carry.camera(bridge)) == (plan["x16"],CAP,plan["gap"])
            r = tape[SHORE]
            x,y,s,g,state,_ = prior.mark(r)
            support = next((f for f in range(BRIDGE+1,7021) if lift.lift_top(tape[f])),None)
            west = next((f for f in range(BRIDGE+1,7000) if tape[f][0x785] == 16
                         and tape[f-1][0x57] > 0 and tape[f][0x57] == 0), None)
            measured[n] = dict(bridge=carry.pose(BRIDGE,bridge),shore=carry.pose(SHORE,r),support=support,
                               head=carry.pose(6976,tape[6976]),west_stop=carry.pose(west,tape[west]) if west else None)
            good = (g>=132 and x>=carry.x16(later_shore[SHORE])) or (g>=131 and x>carry.x16(reference[SHORE]))
            if good and carry.live(r) and (y,s,state)==(176,CAP,0):
                candidate = g,x,n,proof,tape
                if best is None or candidate[:3] > best[:3]:
                    best = candidate
        outcomes[label] = dict(receipt={k:v for k,v in proof.items() if k!="candidates"},paths=measured)
    return outcomes,best


def pin(best):
    gap,x,name,proof,tape = best
    movie = later.movie_for(name,proof)
    window.OUT,window.FIRST,window.LAST = OUT,FIRST,END
    rows,sha = window.pin(movie,"early-wide-force")
    assert rows == tape
    target = HERE/"candidates/early-wide-force.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie,target)
    return dict(shore=carry.pose(SHORE,rows[SHORE]),matches=len(tape),
                trace_sha256=sha,movie_sha256=carry.digest(target))


def run():
    origins,sources,geometry,archive_proof = archive()
    reference,later_shore,comparisons = references(geometry)
    plans,model = score(origins,geometry,reference,later_shore)
    later.OUT = OUT
    tests,best = plays(plans,sources,reference,later_shore)
    return dict(archive=archive_proof,reference=comparisons,model=model,native=tests,
                pinned=pin(best) if best else None)


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
