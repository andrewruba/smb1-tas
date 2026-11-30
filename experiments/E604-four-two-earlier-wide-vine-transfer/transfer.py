#!/usr/bin/env python3
"""Test earlier physical lift departures on the stock NES wide source route."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPS = HERE.parent
OUT = ROOT/"local/experiments/E604"
E602 = EXPS/"E602-four-two-tall-foot-facing"
E576 = EXPS/"E576-four-two-early-shore-tall-pipe"
spec = spec_from_file_location("prior_facing",E602/"facing.py")
facing = module_from_spec(spec)
spec.loader.exec_module(facing)
wide,carry,source,room = facing.wide,facing.carry,facing.source,facing.room

LIFT, SHORE, SOURCE = 7004,7053,7153
RB, A, LEFT = "R.....B.","R.....BA",".L......"


def authenticated():
    movie,rows,baseline = facing.read_parent()
    assert rows[LIFT][0xce]==125 and source.lift(rows[LIFT])
    donor_ref = carry.load(E576/"evidence.json")["pinned"]
    donor = E576/donor_ref["movie"]
    donor_rows,sha = carry.pin_samples(donor,OUT.parent/"E576"/donor_ref["archive"])
    assert (carry.digest(donor),sha)==(donor_ref["movie_sha256"],donor_ref["trace_sha256"])
    assert wide.footing(donor_rows[7052],176,1072,1152) and wide.footing(donor_rows[7112],64,1248,1280)
    donor_dates = (7052,7074,7112,7151)
    assert [carry.x16(donor_rows[f])-carry.x16(rows[f]) for f in donor_dates]==[8,8,8,7]
    assert all(wide.gap(donor_rows[f])==132 and wide.gap(rows[f])==133 for f in donor_dates)
    e602 = carry.load(E602/"evidence.json")
    rep = e602["pinned"]
    retained = E602/rep["movie"]
    retained_rows,retained_sha = carry.pin_samples(retained,OUT.parent/"E602"/rep["archive"])
    assert (carry.digest(retained),retained_sha)==(rep["movie_sha256"],rep["trace_sha256"])
    assert carry.pose(7161,retained_rows[7161])==rep["latch"]
    left = e602["dry_brakes"]["prepare-0-east-coast0"]
    assert (left["floor"]["x"],left["floor"]["facing"],left["floor"]["force"],left["minimum"]["gate"]["extra_pixels"])==(1333,2,168,1.125)
    original = OUT.parent/"E602/handoff"
    receipt = carry.load(original/"run.json")
    path = original/"candidates/prepare-0-east-coast0.fm2"
    assert carry.digest(path)==receipt["candidate_sha256"][path.name]
    left_sha = carry.digest(original/"trace.csv")
    assert left_sha==receipt["outputs_sha256"]["trace.csv"]==e602["handoff"]["receipt"]["trace_sha256"]
    left_tape = {f:r for n,f,r in carry.observed(original) if n==path.stem}
    assert left_tape[7113]==rows[7113] and carry.pose(7151,left_tape[7151])==left["floor"]
    e566 = carry.load(next(EXPS.glob("E566-*/evidence.json")))["position_needed_7160"]
    proof = dict(incumbent=baseline,donor=dict(movie_sha256=carry.digest(donor),trace_sha256=sha,
                                              points={f:carry.pose(f,donor_rows[f]) for f in (7052,7074,7112,7151)}),
                 left_floor=left["floor"],left_trace=left_sha,known_7160_margin=e566["closest"],
                 wider_latch=dict(movie_sha256=carry.digest(retained),trace_sha256=retained_sha,latch=rep["latch"]))
    return movie,rows,left_tape[7151],proof


def readouts(candidate, control):
    first_vine = next((f for f,r in candidate.items() if source.vine(r)),None)
    shore = next((f for f,r in candidate.items() if f>=7040 and wide.footing(r,176,1072,1152)),None)
    cap = all(carry.live(r) and carry.x16(r)==carry.x16(control[f]) and r[0x57]==40 and wide.gap(r)==133
              for f,r in candidate.items())
    stop = next((f for f,r in candidate.items() if r[0x785]==16 and r[0x57]==0),None)
    points = {f:carry.pose(f,candidate[f]) for f in sorted({f for f in (first_vine,shore,stop,7024,7025,7052,7053)
                                                        if f is not None and f in candidate})}
    return dict(vine=first_vine,shore=shore,cap_kept=cap,first_stop=stop,points=points)


def lift(movie, control):
    plans = {}
    for jump,held in product((7005,7006),range(8,19)):
        plans[f"lift-{jump}-a{held}"] = tuple(A if jump<=f<jump+held else RB for f in range(LIFT+1,SHORE+1))
    plans["retained-7010-a10"] = tuple(room.pads(movie)[f] for f in range(LIFT+1,SHORE+1))
    room.OUT = OUT
    tapes,receipt = room.batch("earlier-lift",movie,LIFT,SHORE,plans,control,9_000,True)
    assert tapes["retained-7010-a10"]=={f:control[f] for f in range(LIFT,SHORE+1)}
    paths, evidence = {}, {}
    for name,tape in tapes.items():
        if name.startswith("lift"):
            jump = int(name.split("-")[1])
            pos = tape[jump-1]
            assert pos[0x1d]==0 and not pos[0x0d]&128 and tape[jump][0x1d]==1
        path = OUT/"earlier-lift/candidates"/f"{name}.fm2"
        assert carry.digest(path)==receipt["candidates"][path.name]
        paths[name] = path,tape
        evidence[name] = readouts(tape,control)
    receipt.pop("candidates")
    return paths,dict(receipt=receipt,observed=evidence)


def graft(movie,control,left_floor,lift_paths,notes):
    choices = [(d["shore"],d["vine"] is None,n) for n,d in notes.items()
               if d["cap_kept"] and d["shore"] and d["shore"]<=7052
               and wide.footing(lift_paths[n][1][7052],176,1072,1152)]
    if not choices:
        return None,None
    recipes, donors = {}, {}
    stock = room.pads(movie)
    for _,_,name in sorted(choices)[:2]:
        path,tape = lift_paths[name]
        prefix = room.pads(path)
        for a,direct in product((9,10),(7075,7076)):
            n = f"{name}-near{a}-tall{direct}"
            recipes[n] = tuple(prefix[f] if f<7053 else A if (7053<=f<7053+a or direct<=f<direct+28)
                               else LEFT if f==7114 else stock[f] if f>=7115 else RB for f in range(LIFT+1,SOURCE+1))
            donors[n]=name,direct
    tapes,receipt = room.batch("geometry",movie,LIFT,SOURCE,recipes,control,9_000,True)
    samples,evidence = {},{}
    for label,tape in tapes.items():
        name,direct = donors[label]
        archive = lift_paths[name][1]
        assert all(tape[f]==archive[f] for f in range(LIFT,7053))
        p = OUT/"geometry/candidates"/f"{label}.fm2"
        assert carry.digest(p)==receipt["candidates"][p.name]
        samples[label] = p,tape
        grounded_near = wide.footing(tape[direct-1],128,1152,1184)
        tall = next((f for f in range(7111,7115) if wide.footing(tape[f],64,1248,1280)),None)
        physical_source = wide.footing(tape[7151],128,1344,1376)
        plant = next((f for f,r in tape.items() if source.source_plant(r)),None)
        r = tape[7151]
        same = (facing.brake.movement(r),carry.x16(r),carry.camera(r))==(
                facing.brake.movement(left_floor),carry.x16(left_floor),carry.camera(left_floor))
        evidence[label] = dict(grounded_near=grounded_near,tall=tall,source=physical_source,first_plant=plant,
            same_source_motion=same,
            points={f:carry.pose(f,tape[f]) for f in (7052,direct-1,direct,7113,7114,7151)})
    receipt.pop("candidates")
    return samples,dict(receipt=receipt,observed=evidence)


def pin_shore(paths, observed):
    useful=[(p["shore"],n) for n,p in observed.items() if p["cap_kept"] and p["vine"] and p["shore"] and p["shore"]<=7052]
    if not useful:
        return None
    _,n = min(useful)
    movie,tape = paths[n]
    source.OUT = OUT
    rows,proof = source.pin(movie,"earlier-wide-shore",LIFT,SHORE,True)
    assert rows==tape
    target = HERE/"candidates/earlier-wide-shore.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie,target)
    return dict(name=n,movie=target.relative_to(HERE).as_posix(),matched=len(rows),**proof)


def run():
    movie,control,left_floor,comparators = authenticated()
    paths,results = lift(movie,control)
    _, continued = graft(movie,control,left_floor,paths,results["observed"])
    witness = pin_shore(paths,results["observed"])
    return dict(authenticated=comparators,lift=results,continued=continued,pin=witness)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
