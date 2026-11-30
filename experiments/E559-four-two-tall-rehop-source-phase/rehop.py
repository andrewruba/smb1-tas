#!/usr/bin/env python3
"""Measure a new tall-pipe rehop and exact NES 4-2 source landing."""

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
OUT = ROOT/"local/experiments/E559"
E286 = EXP/"E286-four-two-airborne-clip-recovery"
E288 = EXP/"E288-four-two-wide-clip-transfer"
E557 = EXP/"E557-four-two-wide-preentry-maturity"
START, LAND_END, LAST, END = 7114, 7155, 7161, 7240
RB, R = "R.....B.","R......."

spec = spec_from_file_location("e557", E557/"maturity.py")
maturity = module_from_spec(spec)
spec.loader.exec_module(maturity)
carry, brake = maturity.carry,maturity.brake


def controls():
    refs,_ = maturity.controls()
    wide_movie = E286/"candidates/wider-shelf-force.fm2"
    early,sha = carry.pin_samples(wide_movie,OUT.parent/"E288/wide")
    reference = carry.load(E288/"evidence.json")
    if "wide" in reference and "trace_sha256" in reference["wide"]:
        assert sha == reference["wide"]["trace_sha256"]
    wide,late = refs["E289"]
    assert carry.fm2.read_movie(wide_movie)[3][:7151] == carry.fm2.read_movie(wide)[3][:7151]
    assert all(early[f] == late[f] for f in early.keys() & late.keys() if f<=7151)
    inherited = early|late
    transferred,carried,shift = transfer(wide,inherited,*refs["E311"])
    result = {"wide":(transferred,carried),"remake":refs["E311"]}
    for name,(_,rows) in result.items():
        r = rows[START]
        assert (r[0xce],r[0x1d],r[0x57],r[0x9f],r[0x6fc])==(64,0,40,0,65)
        assert rows[START-1][0x1d]!=0 and rows[START+1][0x1d]==1
    return result,dict(original_wide_trace_sha256=sha,wide_transfer=shift)


def transfer(movie, inherited, native_base, base_rows):
    start=6584
    target=OUT/"wide-native-start.fm2"
    _,lines,indices,stock=carry.fm2.read_movie(native_base)
    imported=carry.fm2.read_movie(movie)[3]
    text=masks(movie)
    assert carry.live(base_rows[start])
    assert all((a[0],a[2])==(b[0],b[2]) for a,b in zip(imported[start:7940],stock[start:7940]))
    edits=[dict(frame=f,length=1,buttons=text[f-1]) for f in range(start+1,7941)]
    target.write_bytes(carry.fm2.edited_movie(lines,indices,{"edits":edits}))
    assert carry.fm2.read_movie(target)[3][start:7940]==imported[start:7940]
    folder=OUT/"fceux-wide-native-start"
    if not folder.exists():
        subprocess.run([sys.executable,"-B",str(maturity.VERIFY),"--movie",str(target),"--out",str(folder),
                        "--start",str(START-1),"--end",str(LAND_END)],cwd=ROOT,check=True,
                       env=dict(os.environ,QT_QPA_PLATFORM="offscreen",SDL_VIDEODRIVER="dummy"),stdout=sys.stderr)
    rows,sha=carry.pin_samples(target,folder)
    fields=(0x1d,0x33,0x45,0x57,0x6d,0x86,0x9f,0xb5,0xce,0x400,0x416,0x433,0x490,
            0x6fc,0x6ff,0x700,0x705,0x709,0x70a,0x71a,0x71c,0x723,0x750,0x751,0x785)
    for f,r in rows.items():
        assert tuple(r[a] for a in fields)==tuple(inherited[f][a] for a in fields),f
        assert plant(r)==plant(inherited[f])
        assert maturity.recovery.terrain(r)==maturity.recovery.terrain(inherited[f])
    return target,rows,dict(movie_sha256=carry.digest(target),trace_sha256=sha,matched_physical=len(rows))


def plant(row):
    return any(row[0xf+i] and row[0x16+i]==13 and row[0x6e+i]*256+row[0x87+i]==1352 for i in range(6))


def shallow(rows):
    for f in range(7150,7153):
        r = rows[f]
        if (carry.live(r) and r[0xce]==128 and r[0x1d]==0 and rows[f-1][0x1d]!=0
                and r[0x57] in (39,40) and r[0x490]==255 and not r[0x785] and not plant(r)
                and r[0x750:0x752]==bytes((47,0)) and carry.x16(r)//16-carry.camera(r)>=132):
            return f
    return None


def vertical(row):
    return tuple(row[a] for a in maturity.recovery.VERTICAL)


def batch_receipt(proof):
    return {k:v for k,v in proof.items() if k!="candidates"}


def candidate(name,proof):
    path=OUT/proof["batch"]/"candidates"/f"{name}.fm2"
    assert carry.digest(path)==proof["candidates"][path.name]
    return path


def rehop(refs):
    carries, reports, advances = {}, {}, 0
    patterns = [(f"j{f}-a{a}",carry.route(START,LAND_END,[(f,a)],[(7141,LAND_END,R)]))
                for f,a in product(range(7115,7118),(*range(6,15),26))]
    assert carry.route(START,START+1)==(RB,)
    for label,(movie,ref) in refs.items():
        job=carry.job_for(movie,START,LAND_END,patterns,((START,LAND_END),))
        advances+=job["limits"]["max_emulated_frames"]
        assert advances<=19_000
        batch = "rehop-wide-transfer" if label=="wide" else "rehop-remake"
        rows,proof=carry.batch(batch,movie,job,True)
        assert rows.pop("baseline")=={f:ref[f] for f in range(START,LAND_END+1)}
        landmarks,physically_new = {}, []
        for name,tape in rows.items():
            landed=shallow(tape)
            if landed is None:
                landmarks[name]=dict(support=None,at7151=carry.pose(7151,tape[7151]))
                continue
            r=tape[landed]
            landmarks[name] = dict(support=carry.pose(landed,r),before=carry.pose(landed-1,tape[landed-1]))
            if landed != 7151 or vertical(tape[landed-1]) != vertical(ref[landed-1]):
                rank=(landed!=7151,carry.x16(r)-(landed-7151)*40,r[0x57],name)
                physically_new.append((rank,name,tape,landed))
        if physically_new:
            _,name,tape,landed=max(physically_new)
            carries[label]=(candidate(name,proof),tape,landed,name)
        reports[label]=dict(receipt=batch_receipt(proof),paths=landmarks,
                            new=len(physically_new),chosen=carries[label][-1] if label in carries else None)
    return carries,reports


def masks(movie):
    _,lines,indices,_=carry.fm2.read_movie(movie)
    return [lines[i].split(b"|")[2].decode("ascii").replace(" ",".") for i in indices]


def phases(carries):
    roots,reports,total={}, {},0
    ordinary=(0,1,2,3,64,65,66,67)
    for label,(movie,control,landed,name) in carries.items():
        first=landed-2
        raw=masks(movie)
        def changed(f,mask):
            base=raw[f-1]
            pad=brake.fm2(mask)
            return pad[:2]+base[2:6]+pad[6]+base[7]
        patterns=((f"p{a}-{b}",(changed(first+1,a),changed(landed,b))) for a,b in product(ordinary,repeat=2))
        job=carry.job_for(movie,first,LAND_END,patterns,((first,LAND_END),))
        total+=job["limits"]["max_emulated_frames"]
        assert total<=16_000
        rows,proof=carry.batch(f"phase-{label}",movie,job,True)
        assert rows.pop("baseline")=={f:control[f] for f in range(first,LAND_END+1)}
        matched=live=0
        for cut,tape in {"baseline":{f:control[f] for f in range(first,LAND_END+1)},**rows}.items():
            date=shallow({**control,**tape})
            if date is None:
                continue
            r=tape[date]
            x,gap=carry.x16(r),carry.x16(r)//16-carry.camera(r)
            assert all(tape[f][0x1d]==0 and not tape[f][0x785] for f in range(date,date+3))
            for f in range(date+1,date+3):
                before=tape[f-1]
                after=brake.step(brake.movement(before),*brake.input_class(tape[f][0x6fc],True,True))
                assert (carry.x16(before)+after[0],after)==(carry.x16(tape[f]),brake.movement(tape[f]))
                matched+=1
            live+=1
            key=label,date,x,gap,brake.movement(r)
            if key not in roots:
                roots[key]=(movie if cut=="baseline" else candidate(cut,proof),{**control,**tape},cut)
        reports[label]=dict(origin=name,receipt=batch_receipt(proof),matched=matched,live=live)
    return roots,reports


def compare(roots):
    previous=carry.load(E557/"evidence.json")
    baseline,reserve=tuple(previous["reference_score"]),tuple(previous["reserve_score"])
    # The verified E557 replay is the updated reserve comparator.
    observed=previous["pinned"]["points"]
    reserve_good=(observed["7159"],observed["7160"],observed["7161"])
    a,b,c=reserve_good
    reserve=max(reserve,(-7161,-7160,round(a["x"]*16),-a["speed"],round(b["x"]*16),-b["speed"],round(c["x"]*16),-c["speed"]))
    remake = previous["models"]["E311"]["leaders"]["7161"]
    narrower = (-7161,-remake["first_mouth"],round(remake["x7159"]*16),-remake["raw7159"],
                round(remake["x7160"]*16),-remake["raw7160"],round(remake["latch_x"]*16),-remake["latch_raw"])
    results,choices,work={},[],0
    for key,(movie,tape,case) in roots.items():
        label,date,x,gap,motion=key
        maturity.START=date
        tests=((1216,baseline),(1215,reserve)) if gap>=133 else ((1216,narrower),)
        result=results[f"{label}/{case}"]=dict(foot=carry.pose(date,tape[date]),tests={})
        for limit,bound in tests:
            winners,summary=maturity.scan(tape,limit)
            work+=summary["moves"]
            assert work<=2_000_000
            result["tests"][limit]={f:maturity.projection(p) for f,p in winners.items()}
            for _,p in winners.items():
                if p[0]>bound or (date==7152 and p[0]>=bound):
                    choices.append((p[0],label,case,movie,tape,date,p,limit))
    return max(choices,default=None,key=lambda q:q[:3]),dict(moves=work,phases=results)


def verify(option):
    rank,label,case,movie,tape,start,projection,limit=option
    date=-rank[0]
    pads=tuple(brake.fm2(p) for p in projection[1])
    if date<LAST:
        pads+=("........",)
    job=carry.job_for(movie,start,END,[("new-entry",pads)],((start,END),))
    assert job["limits"]["max_emulated_frames"]<=8_000
    native,proof=carry.batch("entry",movie,job,True)
    assert native["baseline"][start]==tape[start]
    checked=native["new-entry"]
    route=candidate("new-entry",proof)
    folder=OUT/"fceux-tall-rehop-source"
    if not folder.exists():
        subprocess.run([sys.executable,"-B",str(maturity.VERIFY),"--movie",str(route),"--out",str(folder),
                        "--start",str(START),"--end",str(END)],cwd=ROOT,check=True,
                       env=dict(os.environ,QT_QPA_PLATFORM="offscreen",SDL_VIDEODRIVER="dummy"),stdout=sys.stderr)
    pin,sha=carry.pin_samples(route,folder)
    assert all(pin[f]==r for f,r in checked.items())
    assert all(pin[f]==r for f,r in tape.items() if f<=start)
    r=pin[date]
    assert (r[0xe],r[0x6ff],carry.x16(r),r[0x57])==(3,0,rank[6],-rank[7])
    assert carry.camera(r)<=limit and all(pin[f][0x750:0x752]==bytes((47,0)) for f in range(date,END+1))
    assert all(carry.camera(pin[f])==carry.camera(r) for f in range(date,date+49))
    room=next(f for f in range(date+1,END+1) if carry.live(pin[f]) and carry.camera(pin[f])==0)
    target=HERE/"candidates/tall-rehop-source.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(route,target)
    return dict(movie=target.relative_to(HERE).as_posix(),movie_sha256=carry.digest(target),trace_sha256=sha,room=room,
                receipt=batch_receipt(proof),matched=len(checked),origin=label,case=case,
                points={f:carry.pose(f,pin[f]) for f in (START,start-1,start,7158,7159,7160,date)})


def early_down(verified):
    stock=HERE/verified["movie"]
    baseline,_=carry.pin_samples(stock,OUT/"fceux-tall-rehop-source")
    assert masks(stock)[7159:7161]==["........","..D....."]
    _,lines,indices,inputs=carry.fm2.read_movie(stock)
    changed=OUT/"matched-7160-down.fm2"
    edits=[dict(frame=7160,length=1,buttons="..D....."),dict(frame=7161,length=1,buttons="........")]
    changed.write_bytes(carry.fm2.edited_movie(lines,indices,{"edits":edits}))
    edited=carry.fm2.read_movie(changed)[3]
    assert all((a[0],a[2])==(b[0],b[2]) for a,b in zip(inputs,edited))
    folder=OUT/"fceux-matched-7160-down"
    if not folder.exists():
        subprocess.run([sys.executable,"-B",str(maturity.VERIFY),"--movie",str(changed),"--out",str(folder),
                        "--start","7158","--end","7172"],cwd=ROOT,check=True,
                       env=dict(os.environ,QT_QPA_PLATFORM="offscreen",SDL_VIDEODRIVER="dummy"),stdout=sys.stderr)
    sample,sha=carry.pin_samples(changed,folder)
    assert all(sample[f]==baseline[f] for f in (7158,7159))
    old,r=sample[7159],sample[7160]
    whole=carry.x16(r)//16-carry.x16(old)//16
    assert (r[0xe],r[0x6ff],r[0x57],carry.x16(r))==(3,whole,baseline[7160][0x57],carry.x16(baseline[7160]))
    crossing=next((f for f in sample if f>=7160 and carry.camera(sample[f])>=1217),None)
    redirect=next((f for f in sample if f>=7160 and sample[f][0x750:0x752]!=bytes((47,0))),None)
    points=sorted({7159,7160,*[f for f in (crossing,redirect) if f is not None]})
    return dict(movie_sha256=carry.digest(changed),trace_sha256=sha,whole_pixel=whole,first_camera_1217=crossing,
                first_redirect=redirect,points={f:carry.pose(f,sample[f]) for f in points})


def run():
    carry.OUT=OUT
    refs,receipt=controls()
    candidates,landing=rehop(refs)
    roots,steering=phases(candidates)
    best,model=compare(roots)
    desynced=carry.load(OUT/"rehop-wide/run.json")["counters"]["emulated_frames"]
    assert desynced+sum(r["receipt"]["advances"] for r in landing.values())<=28_000
    verified=verify(best) if best else None
    earlier=early_down(verified) if verified and verified["points"][LAST]["engine"]==3 else None
    return dict(controls=receipt,desynchronized_advances=desynced,landing=landing,steering=steering,
                model=model,pinned=verified,matched_earlier_down=earlier)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
