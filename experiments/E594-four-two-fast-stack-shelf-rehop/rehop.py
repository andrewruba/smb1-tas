#!/usr/bin/env python3
"""Compare fresh stock NES A inputs on the fast second brick in 4-2."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPS = HERE.parent
OUT = ROOT/"local/experiments/E594"
spec = spec_from_file_location("local_strip",EXPS/"E590-four-two-late-wide-strip/strip.py")
previous = module_from_spec(spec)
spec.loader.exec_module(previous)
carry, foot, older, window = previous.carry, previous.foot, previous.older, previous.window
FLOOR, LAST, SOURCE = 6961, 7055, 7163
RB, A = "R.....B.", "R.....BA"


def authenticated(experiment, glob, archive, field):
    directory = next(EXPS.glob(experiment))
    movie = next((directory/"candidates").glob(glob))
    observations, sha = carry.pin_samples(movie,OUT.parent/archive)
    evidence = carry.load(directory/"evidence.json")
    reference = evidence[field]
    if isinstance(reference,list):
        reference = next(row for row in reference if row["movie_sha256"]==carry.digest(movie))
    assert carry.digest(movie)==reference["movie_sha256"] and sha==reference["trace_sha256"]
    return movie,observations,dict(movie_sha256=carry.digest(movie),trace_sha256=sha)


def routes(movie,control):
    plans = {"no-a":(RB,)*(LAST-FLOOR)}
    for date,length in product((6962,6964,6966,6974,6976,6978),(1,3,5,7,10)):
        assert (control[date-1][0x1d],control[date-1][0xce],control[date-1][0x57]) == (0,112,40)
        plans[f"a{length}-on-{date}"] = tuple(A if date<=f<date+length else RB for f in range(FLOOR+1,LAST+1))
    foot.OUT = OUT
    return foot.replay("second-brick",movie,control,FLOOR,LAST,plans,10_500)


def dry(row):
    return carry.live(row) and row[0x1d]==0 and row[0xce] in (176,192) and carry.x16(row)>=996*16


def measure(tape):
    first = min(tape)
    lift_floor = None
    dry_floor = None
    for f in range(first,max(tape)+1):
        row = tape[f]
        if lift_floor is None and previous.supported_on_lift(row,f):
            lift_floor = f
        if dry_floor is None and dry(row):
            dry_floor = f
    dates = {6980,6982,7044,7050,LAST,lift_floor,dry_floor}
    points = {f:carry.pose(f,tape[f]) for f in sorted(f for f in dates if f in tape)}
    first_bump = next((f for f in range(first,max(tape)+1) if tape[f][0x785]==16),None)
    no_cap_loss = all(carry.x16(tape[f])-carry.x16(tape[f-1])==40 for f in range(first+1,max(tape)+1))
    return dict(lift=lift_floor,shore=dry_floor,first_stop=first_bump,cap_kept=no_cap_loss,checkpoints=points)


def ranking(observed, base):
    leaders = []
    for n,p in observed.items():
        final = p["checkpoints"][LAST]
        if not p["shore"] or (final["separation"]<131 or final["speed"]!=40):
            continue
        if final["x"]<base["checkpoints"][LAST]["x"]:
            continue
        if not (final["x"]>base["checkpoints"][LAST]["x"] or final["separation"]>131 or p["shore"]<base["shore"]
                or (p["lift"] and p["lift"]<base["lift"])):
            continue
        leaders.append((final["x"],final["separation"],-p["shore"],-(p["lift"] or LAST+1),n))
    return max(leaders)[-1] if leaders else None


def vine(reference, control, movie, tape):
    can_jump = [f for f in (7005,7006,7004) if previous.supported_on_lift(tape[f-1],f-1)]
    if not can_jump:
        return None
    stock, source, auth = authenticated("E481-*","stacked-shore-cap.fm2","E481/pin-v7005-n7058a30-f7098a20","pin")
    inherited = older.p1(movie)
    donor = older.p1(stock)
    assert carry.fm2.read_movie(reference)[3][:FLOOR]==carry.fm2.read_movie(stock)[3][:FLOOR]
    assert all(a[0]==b[0] and a[2]==b[2] for a,b in zip(carry.fm2.read_movie(movie)[3][FLOOR:SOURCE],
                                                     carry.fm2.read_movie(stock)[3][FLOOR:SOURCE]))
    prefix = {f:control[f] for f in range(FLOOR,7005)}|source
    plans = {}
    for f in can_jump[:2]:
        plans[f"vine-{f}"] = inherited[FLOOR:f-1]+(A,)*24+tuple(RB if i<7030 else donor[i-1]
                                                               for i in range(f+24,SOURCE+1))
    trials, receipt = foot.replay("source",stock,prefix,FLOOR,SOURCE,plans,8_200)
    plans_report = {}
    for label, (_,row) in trials.items():
        jump = int(label.split("-")[-1])
        assert all(row[f]==tape[f] for f in range(FLOOR,jump))
        milestones = (jump-1,7027,7050,7146,7148,7155,7160,SOURCE)
        first_plant = next((f for f,sample in row.items() if source_plant(sample)),None)
        vinestart = next((f for f,sample in row.items() if sample[0x398] and sample[0x14] and sample[0x1b]==47),None)
        plans_report[label] = dict(first_plant=first_plant,vine=vinestart,points={f:carry.pose(f,row[f]) for f in milestones})
    return dict(authenticated=auth,receipt=receipt,results=plans_report,ordered=check_mouth(trials,plans_report))


def source_plant(row):
    return any(row[0x0f+i] and row[0x16+i]==13 and row[0x6e+i]*256+row[0x87+i]==1352 for i in range(6))


def check_mouth(trials, notes):
    name = "vine-7005"
    if name not in trials or not notes[name]["vine"] or notes[name]["first_plant"]:
        return None
    # Older experiment modules use shared short module names. Start the
    # terminal movement check separately so their imports stay independent.
    output = subprocess.check_output([sys.executable,"-B",str(HERE/"ordered.py")],text=True)
    return json.loads(output)


def pin(name,movie,tape):
    window.OUT, window.FIRST, window.LAST = OUT,FLOOR,LAST
    final,sha = window.pin(movie,"fast-stack-rehop")
    assert final==tape
    selected = HERE/"candidates/second-brick-rehop.fm2"
    selected.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie,selected)
    return dict(name=name,movie=selected.relative_to(HERE).as_posix(),movie_sha256=carry.digest(movie),
                trace_sha256=sha,matches=len(final))


def run():
    movie,control,auth = authenticated("E480-*","stacked-running-launch.fm2","E480/fceux-a1-6941-prep2","pin")
    _,reference,fast = authenticated("E441-*","lift-fast-shore.fm2","E441/fceux-earlier-thin-strip-a6-on-6970-left-prep","pinned")
    assert (carry.x16(control[FLOOR]),control[FLOOR][0xce],carry.camera(control[FLOOR]),control[FLOOR][0x57]) == (13841,112,734,40)
    paths,receipt = routes(movie,control)
    baseline = measure({f:control[f] for f in range(FLOOR,LAST+1)})
    observed = {n:measure(tape) for n,(_,tape) in paths.items()}
    selected = ranking(observed,baseline)
    earlier_lifts = [(p["lift"],n) for n,p in observed.items()
                     if p["cap_kept"] and p["lift"] and p["lift"]<baseline["lift"]]
    source_pick = min(earlier_lifts)[1] if earlier_lifts else selected
    source = vine(movie,control,*paths[source_pick]) if source_pick else None
    witness = pin(selected,*paths[selected]) if selected else None
    return dict(authenticated=dict(e480=auth,e441=fast),receipt=receipt,baseline=baseline,
                fast=measure({f:reference[f] for f in range(6968,LAST+1)}),observed=observed,
                selected=selected,source_pick=source_pick,source=source,pin=witness)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
