#!/usr/bin/env python3
"""Compare stock wide-camera running preparation and the later lift jump."""

from collections import Counter
from functools import cache
from itertools import product
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E535"
E470 = HERE.parent / "E470-four-two-6943-release-phase"
E472 = HERE.parent / "E472-four-two-6943-bridge-lift-carry"
FIRST, BRIDGE, PACE, LAST = 6966, 6982, 7044, 7056
CAP, GAP, RB, A = 40, 131, 65, 128

sys.path.insert(0,str(HERE.parent/"E512-four-two-faster-head-bump-takeoff"))
from takeoff import carry, window, prior, floor


def jump_arc(launch,held):
    gravity = prior.gravity
    state = gravity.leap(25)
    result = {}
    for f in range(launch,BRIDGE+1):
        state = gravity.fall(state,f < launch+held)
        result[f] = state
    return result


def clear(x, arc, terrain):
    x //= 16
    y, speed = arc[:2]
    if speed < 0 and (y+18)%16 >= 4 and terrain.get(((x+8)//16)*16,0) and 144 <= y+18 < 160:
        return False
    if 120 <= y <= 135 and any(terrain.get(((x+offset)//16)*16,0) for offset in (2,13)):
        return False
    return True


def references():
    evidence = carry.load(E472/"evidence.json")["pins"]
    result, receipts = {}, {}
    for label in ("x745","x746"):
        movie = E472/"candidates"/f"{label}-lift-and-shore.fm2"
        trace = OUT.parent/"E472"/f"pinned-{label}"/"fceux-a6-on-6973"
        rows,sha = carry.pin_samples(movie,trace)
        proof = evidence[label]
        assert sha == proof["trace_sha256"] and carry.digest(movie) == proof["movie_sha256"]
        arc = jump_arc(6973,6)
        geometry = {x:floor.tile(rows[6972],x,144) for x in (864,880,896)}
        for f in range(FIRST+2,BRIDGE+1):
            x,motion = window.motion(rows[f-1])
            pace = prior.trajectory(f <= 6973,f == 6973,motion,rows[f][0x6fc])
            assert (x+pace[0],pace) == window.motion(rows[f])
            if f in arc:
                assert arc[f][:2] == (rows[f][0xCE],carry.signed(rows[f][0x9F]))
                assert clear(x+pace[0],arc[f],geometry)
        result[label] = rows
        receipts[label] = dict(movie_sha256=carry.digest(movie),trace_sha256=sha,matched_model=BRIDGE-FIRST-1,
                               bridge=carry.pose(BRIDGE,rows[BRIDGE]),shore=carry.pose(PACE,rows[PACE]))
    return result,receipts


def origins():
    evidence = carry.load(E470/"evidence.json")
    root_states, traces, receipts = {}, {}, {}
    geometry = None
    for batch, section in (("native","release"),("east","east"),("neighbors","neighbors")):
        source = OUT.parent/"E470"/batch
        receipt = carry.load(source/"run.json")
        sha = carry.digest(source/"trace.csv")
        assert receipt["status"] == "complete" and receipt["counters"] == evidence[section]["counters"]
        assert sha == evidence[section]["trace_sha256"] == receipt["outputs_sha256"]["trace.csv"]
        by_case = {}
        for name,f,ram in carry.observed(source):
            if f >= FIRST:
                by_case.setdefault(name,{})[f] = ram
        chosen = 0
        for name,tape in by_case.items():
            row = tape[FIRST]
            cam = carry.camera(row)
            x,motion = window.motion(row)
            gap = x//16-cam
            if (carry.live(row) and cam in (745,746) and gap >= GAP and row[0xCE] == 176
                    and row[0x1D] == 0 and row[0x785] == 1 and row[0x490] == 255 and motion[0] >= 20):
                label = f"{batch}/{name}"
                grid = {x:floor.tile(row,x,144) for x in (848,864,880,896,912)}
                assert [grid[x] for x in (848,864,880,896,912)] == [0,0xc0,0xc1,0xc0,0]
                assert all(floor.tile(row,x,208)==0x54 for x in (864,880,896))
                assert geometry is None or geometry == grid
                geometry = grid
                movie = source/"candidates"/f"{name}.fm2"
                assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
                root_states.setdefault((gap,x,motion),label)
                traces[label] = movie,tape
                chosen += 1
        receipts[batch] = dict(trace_sha256=sha,qualifying=chosen)
    return root_states,traces,geometry,receipts


@cache
def directions(ground,jump,motion):
    result = {}
    for raw in sorted(window.choices(ground and not jump).values(),key=lambda p:(p!=RB,p)):
        after = prior.trajectory(ground,jump,motion,raw)
        if after[0] >= 0:
            result.setdefault(after,raw)
    return tuple(result.items())


def step(active,arc,geometry,ground,jump,work):
    out = {}
    for (gap,motion),(x,label,path) in active.items():
        if jump and (motion[2] < 25 or x >= 909*16):
            continue
        for after,pad in directions(ground,jump,motion):
            work += 1
            end = x+after[0]
            if arc is not None and not clear(end,arc,geometry):
                continue
            if arc is None and end >= 909*16:
                continue
            key = gap,after
            if key not in out or end > out[key][0]:
                out[key] = end,label,path+(pad,)
    assert work <= 12_000_000 and len(out) <= 120_000
    return out,work


def exact(roots,geometry,current,first=6971,last=6975,holds=range(5,9),budget=12_000_000):
    floor_states = {}
    for (gap,x,motion),label in roots.items():
        index = gap,motion
        if index not in floor_states or x > floor_states[index][0]:
            floor_states[index] = x,label,()
    work, leaders, change = 0, {}, []
    for day in range(FIRST+1,last+1):
        if day >= first:
            for duration in holds:
                arc = jump_arc(day,duration)
                air,work = step(floor_states,arc[day],geometry,True,True,work)
                for f in range(day+1,BRIDGE+1):
                    air,work = step(air,arc[f],geometry,False,False,work)
                best = max(air.items(),key=lambda item:(item[1][0],item[0][1][0],item[0][0]),default=None)
                if best is None:
                    leaders[f"j{day}-a{duration}"] = None
                    continue
                (gap,motion),(x,label,path) = best
                entry = dict(launch=day,hold=duration,x16=x,gap=gap,motion=motion,source=label,path=path,
                             layers_at_bridge=len(air))
                leaders[f"j{day}-a{duration}"] = entry
                if motion[0] == 40 and (x,gap) > (carry.x16(current[BRIDGE]),GAP):
                    change.append(entry)
        floor_states,work = step(floor_states,None,geometry,True,False,work)
        assert work <= budget
    unique = {}
    for row in sorted(change,key=lambda e:(e["x16"],e["gap"],-e["launch"],-e["hold"]),reverse=True):
        unique.setdefault((row["source"],row["launch"],row["path"]),row)
    return list(unique.values())[:2],dict(checks=work,qualifies=len(unique),cases=leaders)


def lift_top(row):
    for slot in range(5):
        if (row[0x0F+slot] and row[0x16+slot] == 0x27 and row[0x6E+slot]*256+row[0x87+slot] == 940
                and not row[0x1D] and row[0x3A2+slot] != 255 and row[0xCE] == row[0xCF+slot]-32):
            return True
    return False


def replay(plans,traces,control,stage="long"):
    staged, results, successes = {}, {}, []
    for index, row in enumerate(plans):
        name = row["source"]
        movie, samples = traces[name]
        guides = staged.setdefault(name,{})
        for hold in sorted({row["hold"],max(2,row["hold"]-1),min(10,row["hold"]+1)}):
            prefix = list(row["path"]) + [RB]*(LAST-BRIDGE)
            for f in range(row["launch"],row["launch"]+hold):
                prefix[f-FIRST-1] |= A
            guides[f"p{index}-a{hold}"] = tuple(map(window.controller_text,prefix))
    max_frames = 0
    for number,(name,schedules) in enumerate(staged.items()):
        movie, samples = traces[name]
        carry.OUT = OUT
        job = carry.job_for(movie,FIRST,LAST,schedules.items(),((FIRST,LAST),))
        max_frames += job["limits"]["max_emulated_frames"]
        assert max_frames <= 17_000
        data, receipt = carry.batch(f"{stage}-lift-{number}",movie,job,True)
        unchanged = data.pop("baseline")
        assert all(unchanged[f] == samples[f] for f in unchanged.keys() & samples.keys())
        outcomes = {}
        for label,tape in data.items():
            ground = next((f for f in range(6983,7030) if lift_top(tape[f])),None)
            points = {f:carry.pose(f,tape[f]) for f in (BRIDGE,PACE,LAST)}
            observed = dict(first_lift=ground,points=points)
            outcomes[label] = observed
            shore = points[PACE]
            if carry.live(tape[PACE]) and (shore["y"],shore["speed"],shore["state"]) == (176,40,0):
                if shore["separation"] >= GAP and (shore["x"],shore["separation"]) > (carry.x16(control[PACE])/16,GAP):
                    successes.append((shore["x"],shore["separation"],label,receipt,tape))
        results[name] = dict(receipt={k:v for k,v in receipt.items() if k != "candidates"},cases=outcomes)
    selected = None
    if successes:
        _,_,label,receipt,tape = max(successes,key=lambda r:r[:3])
        chosen = OUT/receipt["batch"]/"candidates"/f"{label}.fm2"
        assert carry.digest(chosen) == receipt["candidates"][chosen.name]
        window.OUT,window.FIRST,window.LAST = OUT,FIRST,LAST
        rows,sha = window.pin(chosen,f"wide-{stage}-lift")
        assert rows == tape
        target = HERE/"candidates"/f"faster-wide-{stage}-lift.fm2"
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(chosen,target)
        selected = dict(movie=target.relative_to(HERE).as_posix(),movie_sha256=carry.digest(target),trace_sha256=sha,
                        matches=len(rows),shore=carry.pose(PACE,rows[PACE]),bridge=carry.pose(BRIDGE,rows[BRIDGE]))
    return dict(batches=results,pin=selected)


def edge(roots,geometry):
    active = {}
    for (gap,x,motion),label in roots.items():
        key = gap,motion
        if key not in active or x > active[key][0]:
            active[key] = x,label,()
    work = 0
    for f in range(FIRST+1,6972):
        active,work = step(active,None,geometry,True,False,work)
    arc = jump_arc(6972,5)
    for f in range(6972,6979):
        active,work = step(active,arc[f],geometry,f==6972,f==6972,work)
    active,work = step(active,None,geometry,False,False,work)
    x = max(v[0] for v in active.values())
    assert work <= 500_000 and arc[6979][0]+18 in range(148,160)
    return dict(moves=work,head_date=6979,max_incoming_x16=x,short_by_x16=904*16-x,arc=arc[6979])


def exact_a4(candidate,traces):
    movie, expected = traces[candidate["source"]]
    prefix = list(candidate["path"]) + [RB]*(LAST-BRIDGE)
    for f in range(6972,6976):
        prefix[f-FIRST-1] |= A
    name = "exact-a4-6972"
    carry.OUT = OUT
    job = carry.job_for(movie,FIRST,LAST,[(name,tuple(map(window.controller_text,prefix)))],((FIRST,LAST),))
    assert job["limits"]["max_emulated_frames"] <= 7_400
    native,receipt = carry.batch("edge-a4",movie,job,True)
    unchanged = native.pop("baseline")
    assert all(unchanged[f] == expected[f] for f in unchanged.keys() & expected.keys())
    rows = native[name]
    assert carry.x16(rows[BRIDGE]) == candidate["x16"] and rows[BRIDGE][0x57] == 40
    support = next((f for f in range(6983,7030) if lift_top(rows[f])),None)
    prior_dir = OUT.parent/"E472/x746-later"
    prior_receipt = carry.load(prior_dir/"run.json")
    prior_sha = carry.digest(prior_dir/"trace.csv")
    assert prior_sha == prior_receipt["outputs_sha256"]["trace.csv"]
    assert prior_sha == carry.load(E472/"evidence.json")["batches"]["x746"]["later"]["trace_sha256"]
    a3 = next(row for trial,f,row in carry.observed(prior_dir) if trial == "a3-on-6972" and f == 6989)
    a4 = rows[6989]
    slot = next(i for i in range(5) if a4[0x0F+i] and a4[0x16+i] == 0x27)
    assert a4[0x57] == a3[0x57] == 0 and a4[0x785] == a3[0x785] == 16
    selected = None
    if a4[0xCE] < a3[0xCE] and carry.x16(a4) == carry.x16(a3):
        tape = OUT/receipt["batch"]/"candidates"/f"{name}.fm2"
        assert carry.digest(tape) == receipt["candidates"][tape.name]
        window.OUT,window.FIRST,window.LAST = OUT,FIRST,LAST
        replayed,sha = window.pin(tape,"wide-lift-a4-edge")
        assert replayed == rows
        kept = HERE/"candidates/wide-lift-a4-edge.fm2"
        kept.parent.mkdir(exist_ok=True)
        shutil.copyfile(tape,kept)
        selected = dict(movie=kept.relative_to(HERE).as_posix(),matches=len(replayed),trace_sha256=sha,
                        movie_sha256=carry.digest(kept))
    receipt.pop("candidates")
    return dict(receipt=receipt,lift_support=support,
                points={f:carry.pose(f,rows[f]) for f in (6979,6982,6989,6991,7044,7056)},
                contrast=dict(frame=6989,old_a3=carry.pose(6989,a3),new_a4=carry.pose(6989,a4),
                              lift_top=a4[0xcf+slot]-32,archive_sha256=prior_sha),pinned=selected)


def run():
    control,pins = references()
    roots,traces,geometry,receipts = origins()
    choices,report = exact(roots,geometry,control["x746"])
    short,close = exact(roots,geometry,control["x746"],6969,6972,(3,4),8_000_000)
    edge_bound = edge(roots,geometry)
    a4 = exact_a4(close["cases"]["j6972-a4"],traces)
    return dict(e472_controls=pins,archive=receipts,distinct_floor_phases=len(roots),
                checked=report,native=replay(choices,traces,control["x746"]) if choices else None,
                short=dict(checked=close,native=replay(short,traces,control["x746"],"short") if short else None),
                edge_bound=edge_bound,exact_a4=a4)


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
