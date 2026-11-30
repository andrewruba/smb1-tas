#!/usr/bin/env python3
"""Measure later ceiling rebounds into the first stock NES 4-2 gap."""

from collections import Counter
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent
E378 = EXP/"E378-four-two-ceiling-rebound-gap"
OUT = ROOT/"local/experiments/E567"
FIRST, END, SHELF = 6764, 6796, 6843
TARGET = 9017

sys.path.insert(0,str(E378))
import rebound
from refine import Projection

carry,gap,shelf,model = rebound.carry,rebound.gap,rebound.shelf,rebound.model
upper = rebound.upper
RB, LB, BOTH = "R.....B.",".L....B.","RL....B."


def controls():
    original,sha = carry.pin_samples(rebound.MOVIE,rebound.ARCHIVE)
    assert carry.digest(rebound.MOVIE)==upper.MOVIE_SHA
    r=original[FIRST]
    assert (carry.x16(r),r[0xce],r[0x57],r[0x700],carry.camera(r),r[0x784],r[0x1d])==(6689,112,40,40,306,0,0)
    tiles=gap.terrain(r)
    assert [tiles[x,80] for x in (432,448)]==[0x52,0x52]
    assert [tiles[x,144] for x in (448,464,480)]==[0x5a,0,0x52]
    prior=carry.load(E378/"evidence.json")["pinned"]
    movie=E378/prior["path"]
    early,older_sha=carry.pin_samples(movie,OUT.parent/"E378/pinned-rebound")
    assert (carry.digest(movie),older_sha)==(prior["movie_sha256"],prior["trace_sha256"])
    assert rebound.inspect_bump(early,6771)["changed"]
    return original,dict(e128_trace_sha256=sha,e378_trace_sha256=older_sha,start=carry.pose(FIRST,r))


def schedules():
    brakes=((None,0),*((f,n) for f,n in product((6773,6775,6777),(6,10))))
    for f,a,prep,(date,width) in product(range(6766,6769),range(7,10),(RB,BOTH),brakes):
        changes=[(f-1,f-1,prep)]
        if date:
            changes.append((date,date+width-1,LB))
        label=f"j{f}-a{a}-p{int(prep==BOTH)}-b{date or 0}-{width}"
        yield label,carry.route(FIRST,END,[(f,a)],changes)


def head(tape):
    for f in range(FIRST+1,END+1):
        row=tape[f]
        if row[0x784]!=16:
            continue
        prior=tape[f-1]
        x,y=(carry.x16(row)//16+8)&~15,(row[0xce]+18)&~15
        tile=gap.terrain(prior).get((x,y))
        after=gap.terrain(row).get((x,y))
        slot=prior[0x3ee]&1
        values=tuple(row[a+slot] for a in (0x26,0x3e4,0x3e6,0x3e8))
        expected=(1,y-32,0xd0+x//16%16,0x52)
        changed=(tile,after,row[0x9f],row[0x3ee])==(0x52,0x23,0,slot^1) and values==expected
        return dict(frame=f,tile=(x,y),changed=changed,slot=values,pose=carry.pose(f,row))
    return None


def contacts(tape,start):
    shallow=next((f for f in range(start+1,END+1) if tape[f][0xce]>=112),None)
    stop,floor,kind=None,None,None
    for f in range(start+1,END+1):
        r=tape[f]
        if not carry.live(r):
            break
        found=upper.classify(shelf.observed(r),gap.terrain(r))
        if found and stop is None:
            stop,kind=carry.pose(f,r),found
        if stop and r[0xce]==128 and r[0x1d]==0:
            floor=carry.pose(f,r)
            break
    return dict(shallow=carry.pose(shallow,tape[shallow]) if shallow else None,stop=stop,kind=kind,floor=floor)


def digest_movie(name,proof):
    movie=OUT/proof["batch"]/"candidates"/f"{name}.fm2"
    assert carry.digest(movie)==proof["candidates"][movie.name]
    return movie


def receipt(proof):
    return {k:v for k,v in proof.items() if k!="candidates"}


def scout(stock):
    carry.OUT=OUT
    job=carry.job_for(rebound.MOVIE,FIRST,END,schedules(),((FIRST,END),))
    assert len(job["trials"])<=126 and job["limits"]["max_emulated_frames"]<=12_000
    tapes,proof=carry.batch("later-rebounds",rebound.MOVIE,job,True)
    assert tapes.pop("baseline")=={f:stock[f] for f in range(FIRST,END+1)}
    options,counts,dates,notes={},Counter(),Counter(),{}
    for n,t in tapes.items():
        h=head(t)
        if not h or not h["changed"]:
            counts["other head or no bump"]+=1
            continue
        counts[f"confirmed X{h['tile'][0]} head bump"]+=1
        if h["tile"]!=(448,80):
            continue
        dates[h["frame"]]+=1
        measured=contacts(t,h["frame"])
        notes[n]=dict(head=h,**measured)
        if measured["stop"]:
            stop=measured["stop"]
            counts[f"east bank {measured['kind']} on {stop['frame']}"]+=1
            if stop["frame"]<=6791:
                row=t[stop["frame"]]
                pose=shelf.observed(row)
                tiles=tuple(gap.terrain(row).values())
                options.setdefault((stop["frame"],pose,tiles),n)
    ordered=sorted(options,key=lambda k:(k[0],k[1].camera,-k[1].x,options[k]))
    useful=[(options[k],k[0],digest_movie(options[k],proof),tapes[options[k]],proof["trace_sha256"]) for k in ordered[:4]]
    sampled={n:s for n,s in notes.items() if s["stop"] or n=="j6766-a7-p0-b6773-10"}
    return useful,dict(receipt=receipt(proof),counts=counts,head_dates=dates,distinct_stops=len(options),diagnostics=sampled)


def delay(scouted):
    base="j6766-a7-p0-b6773-10"
    folder=OUT/"later-rebounds"
    old=carry.load(folder/"run.json")
    movie=folder/"candidates"/f"{base}.fm2"
    assert carry.digest(movie)==old["candidate_sha256"][movie.name]
    history={f:r for n,f,r in carry.observed(folder) if n==base}
    first=6782
    r=history[first]
    assert (carry.x16(r),r[0xce],r[0x57],r[0x1d])==(7361,100,31,1)
    plans=[]
    for length,turn in product(range(1,6),(False,True)):
        changes=[(6783,6782+length,LB)]
        if turn:
            changes.extend(((6788,6788,LB),(6789,6791,"......B.")))
        plans.append((f"l{length}-turn{int(turn)}",carry.route(first,END,changes=changes)))
    job=carry.job_for(movie,first,END,plans,((first,END),))
    assert job["limits"]["max_emulated_frames"]<=7_100
    rows,proof=carry.batch("delay-east-foot",movie,job,True)
    assert rows.pop("baseline")=={f:history[f] for f in range(first,END+1)}
    candidates,notes={},{}
    for n,suffix in rows.items():
        tape=history|suffix
        observed=contacts(tape,scouted["diagnostics"][base]["head"]["frame"])
        notes[n]=observed
        if observed["stop"] and observed["stop"]["frame"]<=6791:
            f=observed["stop"]["frame"]
            row=tape[f]
            key=f,shelf.observed(row),tuple(gap.terrain(row).values())
            candidates.setdefault(key,(n,tape))
    ordered=sorted(candidates,key=lambda k:(k[0],k[1].camera,-k[1].x))
    roots=[(candidates[k][0],k[0],digest_movie(candidates[k][0],proof),candidates[k][1],proof["trace_sha256"]) for k in ordered]
    return roots,dict(source=base,receipt=receipt(proof),distinct_stops=len(roots),diagnostics=notes)


def compare(roots):
    bounded,winning={},[]
    motion=Projection()
    shelf.TARGET,shelf.SEPARATION=TARGET,132
    default=model.camera_possible
    model.camera_possible=lambda state,remaining:motion.permits(state,remaining,default)
    model.WIDTH=300_000
    try:
        for label,date,movie,tape,trace in roots:
            start,checked=gap.measure(date,movie,trace,tape)
            model.BRANCH,state,tiles=start
            watched=model.compare(label,state,tiles,limit=1_000_000,joint=True)
            compact=gap.compact({}, {label:watched})["results"][label]
            bounded[label]=dict(control=checked,result=compact)
            for end in watched["qualifying"]:
                winning.append((end["x"],end["gap"],label,movie,tape,date,end["pads"]))
    finally:
        model.camera_possible=default
    return max(winning,default=None,key=lambda r:r[:3]),dict(roots=bounded,arithmetic=dict(
        states=motion.states,reset_checks=motion.reset_checks,limited=motion.limited,fallback=motion.fallback))


def pin(movie,tape,last,label):
    folder=OUT/f"fceux-{label}"
    if not folder.exists():
        subprocess.run([sys.executable,"-B",str(shelf.VERIFY),"--movie",str(movie),"--out",str(folder),
                        "--start",str(FIRST),"--end",str(last)],cwd=ROOT,check=True,
                       env=dict(os.environ,QT_QPA_PLATFORM="offscreen",SDL_VIDEODRIVER="dummy"),stdout=sys.stderr)
    rows,sha=carry.pin_samples(movie,folder)
    assert all(rows[f]==r for f,r in tape.items())
    return dict(movie_sha256=carry.digest(movie),trace_sha256=sha,matching=len(tape),
                points={f:carry.pose(f,rows[f]) for f in (6773,6785,6786,6787,6789,last) if f in rows})


def winning_route(donor):
    x,cam,label,movie,original,date,pads=donor
    path=tuple("".join(c if b&(1<<i) else "." for i,c in enumerate("RLDUTSBA")) for b in pads)
    job=carry.job_for(movie,date,SHELF,[("joint",path)],((date,SHELF),))
    assert job["limits"]["max_emulated_frames"]<=8_000
    native,proof=carry.batch("joint-carry",movie,job,True)
    assert native["baseline"][date]==original[date]
    route,n=digest_movie("joint",proof),native["joint"]
    checked={**{f:r for f,r in original.items() if f<=date},**n}
    last=n[SHELF]
    assert (carry.x16(last)/16,carry.x16(last)//16-carry.camera(last),last[0x57])==(x,cam,40)
    witness=pin(route,checked,SHELF,"joint")
    movie=HERE/"candidates/later-ceiling-carry.fm2"
    movie.parent.mkdir(exist_ok=True)
    shutil.copyfile(route,movie)
    return dict(witness,origin=label,movie=movie.relative_to(HERE).as_posix(),
                shelf=carry.pose(SHELF,last),receipt=receipt(proof))


def run():
    original,ref=controls()
    roots,scouted=scout(original)
    later,extension=delay(scouted)
    selected=sorted(roots+later,key=lambda r:(r[1],carry.camera(r[3][r[1]]),-carry.x16(r[3][r[1]])))[:5]
    best,modeled=compare(selected)
    verified=None
    if best:
        verified=winning_route(best)
    elif selected:
        name,_,movie,tape,_=selected[0]
        contact=(scouted["diagnostics"]|extension["diagnostics"])[name]
        verified=dict(pin(movie,tape,END,"new-stop"),origin=name,
                      movie=movie.relative_to(ROOT).as_posix(),contact=contact)
    return dict(control=ref,scout=scouted,delay=extension,carry=modeled,original_start=verified)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
