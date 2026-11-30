#!/usr/bin/env python3
"""Play earlier tall-pipe preparations on the original NES 4-2 route."""

from importlib.util import module_from_spec, spec_from_file_location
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
OUT = ROOT/"local/experiments/E563"
E311 = EXP/"E311-four-two-native-remake-start"
E559 = EXP/"E559-four-two-tall-rehop-source-phase"
START, TALL_END, SOURCE_END, EARLY, LATCH, END = 7100, 7115, 7155, 7160, 7161, 7240
CAP, RB, R = 40,"R.....B.","R......."

spec = spec_from_file_location("e559", E559/"rehop.py")
rehop = module_from_spec(spec)
spec.loader.exec_module(rehop)
carry, brake, maturity = rehop.carry, rehop.brake, rehop.maturity
trimmed, candidate = rehop.batch_receipt, rehop.candidate


def controls():
    transfer=carry.load(E311/"evidence.json")
    original=E311/"candidates/remake-from-r000.fm2"
    ledge,early_sha=carry.pin_samples(original,OUT.parent/"E311/fceux-transfer-001")
    assert (carry.digest(original),early_sha)==(transfer["transferred_sha256"],transfer["transferred_trace_sha256"])
    proof=carry.load(E559/"evidence.json")["pinned"]
    movie=E559/proof["movie"]
    source,sha=carry.pin_samples(movie,OUT.parent/"E559/fceux-tall-rehop-source")
    assert (carry.digest(movie),sha)==(proof["movie_sha256"],proof["trace_sha256"])
    assert carry.fm2.read_movie(movie)[3][:7114]==carry.fm2.read_movie(original)[3][:7114]
    assert source[7114]==ledge[7114] and carry.live(ledge[START])
    assert (carry.x16(ledge[START]),ledge[START][0xce],ledge[START][0x1d],ledge[START][0x57])==(1206*16,112,0,CAP)
    assert ledge[START-1][0x1d]!=0
    return movie,ledge|source,dict(e311_trace_sha256=early_sha,e559_trace_sha256=sha,
                                  ledge=carry.pose(START,ledge[START]),tall=carry.pose(7114,source[7114]))


def tall_support(tape):
    for date in range(7112,TALL_END+1):
        row=tape[date]
        x=carry.x16(row)
        if (carry.live(row) and row[0xce]==64 and row[0x1d]==0 and tape[date-1][0x1d]!=0
                and not row[0x6fc]&128 and row[0x57] in (39,40) and x//16-carry.camera(row)>=132):
            return date
    return None


def launch(movie, stock):
    patterns=[]
    for f,held,opening in product((7101,7102),range(4,10),("......B.",RB,".L....B.","RL....B.")):
        plan=list(carry.route(START,TALL_END,[(f,held)]))
        plan[f-START-1]=opening[:-1]+"A"
        index=("......B.",RB,".L....B.","RL....B.").index(opening)
        patterns.append((f"j{f}-a{held}-h{index}",tuple(plan)))
    job=carry.job_for(movie,START,TALL_END,patterns,((START,TALL_END),))
    assert job["limits"]["max_emulated_frames"]<=8_200
    rows,proof=carry.batch("first-tall",movie,job,True)
    assert rows.pop("baseline")=={f:stock[f] for f in range(START,TALL_END+1)}
    choices,report={},{}
    for name,tape in rows.items():
        date=tall_support(tape)
        if date is None:
            continue
        row=tape[date]
        x=carry.x16(row)
        key=date,x,brake.movement(row)
        report[name]=carry.pose(date,row)
        choices.setdefault(key,(name,tape))
    ranked=sorted(choices,key=lambda k:(k[0],-k[1],-k[2][0],k[2][1]))
    useful={}
    for key in ranked:
        useful.setdefault(key[0],key)
    selected=list(useful.values())
    for key in ranked:
        if len(selected)>=3:
            break
        if key not in selected and (key[1],key[2])!=(carry.x16(stock[7114]),brake.movement(stock[7114])):
            selected.append(key)
    roots=[]
    for k in selected[:3]:
        name,tape=choices[k]
        roots.append((name,candidate(name,proof),tape,k[0]))
    if not roots:
        roots.append(("control",movie,{f:stock[f] for f in range(START,TALL_END+1)},7114))
    return roots,dict(receipt=trimmed(proof),qualifying=report,distinct=len(choices),picked=[r[0] for r in roots])


def descent(roots):
    out,report,budget={}, {},0
    for i,(name,movie,control,date) in enumerate(roots):
        patterns=[]
        timed=((None,None),*((f,"coast") for f in (7123,7129,7135,7141)),
               *((f,"left") for f in (7125,7131,7137,7143)))
        for length,(f,kind) in product((7,9),timed):
            pads=list(carry.route(date,SOURCE_END,[(date+1,length)],[(7141,SOURCE_END,R),(7150,7150,".L......")]))
            if f:
                pad=pads[f-date-1]
                pads[f-date-1]=(".." if kind=="coast" else ".L")+pad[2:]
            patterns.append((f"a{length}-{kind or 'stock'}-{f or 0}",tuple(pads)))
        job=carry.job_for(movie,date,SOURCE_END,patterns,((date,SOURCE_END),))
        budget+=job["limits"]["max_emulated_frames"]
        assert budget<=25_000
        rows,proof=carry.batch(f"descent-{i}",movie,job,True)
        restored=rows.pop("baseline")
        assert all(restored[f]==control[f] for f in control.keys() & restored.keys())
        found,checked={},0
        for phase,tape in rows.items():
            key=verified_floor(tape)
            if key is None:
                continue
            checked+=2
            found[phase]=carry.pose(key[0],tape[key[0]])
            out.setdefault(key,(f"{name}/{phase}",candidate(phase,proof),{**control,**tape}))
        report[name]=dict(receipt=trimmed(proof),tall_date=date,support=found,matched_updates=checked)
    return out,report


def verified_floor(tape):
    floor=rehop.shallow(tape)
    if floor is None:
        return None
    for f in range(floor+1,floor+3):
        old,new=tape[f-1],tape[f]
        assert new[0x1d]==0 and new[0xce]==128 and not new[0x785]
        after=brake.step(brake.movement(old),*brake.input_class(new[0x6fc],True,True))
        assert (carry.x16(old)+after[0],after)==(carry.x16(new),brake.movement(new))
    row=tape[floor]
    return floor,carry.x16(row),carry.camera(row),brake.movement(row)


def paired_coasts(best):
    _,label,movie,control,_,_=best
    first,last=7136,7143
    raw=rehop.masks(movie)
    assert all(control[f][0x1d] and control[f][0x57]==CAP and raw[f-1].startswith("R") for f in range(first+1,last+1))
    patterns=[]
    for n in range(2,8):
        masks=tuple(("."+raw[f-1][1:] if f>last-n else raw[f-1]) for f in range(first+1,last+1))
        patterns.append((f"coast-{n}",masks))
    job=carry.job_for(movie,first,SOURCE_END,patterns,((first,SOURCE_END),))
    assert job["limits"]["max_emulated_frames"]<=8_000
    rows,proof=carry.batch("paired-coasts",movie,job,True)
    assert rows.pop("baseline")=={f:control[f] for f in range(first,SOURCE_END+1)}
    added,obs={},{}
    for case,tape in rows.items():
        for f in range(first,last+1):
            r=tape[f]
            assert (carry.x16(r),r[0xce],r[0x57],carry.camera(r)) == (
                carry.x16(control[f]),control[f][0xce],CAP,carry.camera(control[f]))
        key=verified_floor(tape)
        if key is not None:
            obs[case]=carry.pose(key[0],tape[key[0]])
            added.setdefault(key,(f"{label}/{case}",candidate(case,proof),{**control,**tape}))
    return added,dict(origin=label,receipt=trimmed(proof),floors=obs)


def brakes(roots,stock):
    old=maturity.reference_score(stock)
    work,options,report=0,[],{}
    for (date,x,camera,motion),(label,movie,tape) in roots.items():
        maturity.START=date
        hits,proof=maturity.scan(tape,1216)
        work+=proof["moves"]
        assert work<=2_000_000
        report[label]=dict(floor=carry.pose(date,tape[date]),air=carry.pose(date-1,tape[date-1]),
                           checks=proof["moves"],latches={f:maturity.projection(p) for f,p in hits.items()})
        for p in hits.values():
            options.append((p[0],label,movie,tape,date,p))
    winner=max(options,default=None,key=lambda c:(c[0],c[1]))
    return winner,dict(moves=work,phases=report,reference=old,improves=bool(winner and winner[0]>old))


def verify(best, improved, label_tag="actual-source"):
    rank,label,movie,history,start,projected=best
    date=-rank[0]
    pads=tuple(brake.fm2(p) for p in projected[1])
    if date<LATCH:
        pads+=("........",)
    job=carry.job_for(movie,start,END,[("source",pads)],((start,END),))
    assert job["limits"]["max_emulated_frames"]<=8_000
    native,proof=carry.batch(label_tag,movie,job,True)
    assert native["baseline"][start]==history[start]
    selected=candidate("source",proof)
    folder=OUT/("fceux-early-tall-source" if label_tag=="actual-source" else "fceux-paired-tall-source")
    if not folder.exists():
        subprocess.run([sys.executable,"-B",str(maturity.VERIFY),"--movie",str(selected),"--out",str(folder),
                        "--start",str(START),"--end",str(END)],cwd=ROOT,check=True,
                       env=dict(os.environ,QT_QPA_PLATFORM="offscreen",SDL_VIDEODRIVER="dummy"),stdout=sys.stderr)
    rows,sha=carry.pin_samples(selected,folder)
    joined={**{f:r for f,r in history.items() if f<=start},**native["source"]}
    assert all(rows[f]==r for f,r in joined.items())
    r=rows[date]
    assert (r[0xe],r[0x6ff],carry.x16(r),r[0x57])==(3,0,rank[6],-rank[7])
    assert all(rows[f][0x750:0x752]==bytes((47,0)) for f in range(date,END+1))
    assert all(carry.camera(rows[f])==carry.camera(r) for f in range(date,date+49))
    room=next(f for f in range(date+1,END+1) if carry.live(rows[f]) and carry.camera(rows[f])==0)
    target=selected
    if improved:
        target=HERE/"candidates/early-tall-source.fm2"
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(selected,target)
    return dict(phase=label,movie=target.relative_to(ROOT).as_posix(),movie_sha256=carry.digest(target),trace_sha256=sha,
                room=room,matched=len(joined),receipt=trimmed(proof),
                points={f:carry.pose(f,rows[f]) for f in (7100,7113,7114,7142,start,7159,7160,date)})


def run():
    carry.OUT=rehop.OUT=OUT
    movie,stock,control=controls()
    roots,first=launch(movie,stock)
    source,fall=descent(roots)
    maturity.START=7151
    best,model=brakes(source,stock)
    original_start=verify(best,model["improves"]) if best else None
    pair_proof,extended=None,None
    if best:
        added,pair_proof=paired_coasts(best)
        combined=source|{k:v for k,v in added.items() if k not in source}
        leader,extended=brakes(combined,stock)
        assert model["moves"]+extended["moves"]<=2_000_000
        if leader[0]>best[0]:
            original_start=verify(leader,extended["improves"],"paired-source")
    return dict(control=control,launch=first,descent=fall,model=model,paired_coasts=pair_proof,
                combined=extended,original_start=original_start)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
