#!/usr/bin/env python3
"""Compare exact NES 4-2 source footing and the last two brake updates."""

from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent
OUT = ROOT/"local/experiments/E557"
E435 = EXP/"E435-four-two-wider-source-latch"
E289 = EXP/"E289-four-two-wide-source-brake"
E311 = EXP/"E311-four-two-native-remake-start"
VERIFY = EXP/"E105-eight-four-nearer-fish/verify.py"
START, EARLY, LAST, END = 7151, 7160, 7161, 7240
MOUTH, LIMIT = 1348*16, 1216

sys.path.insert(0,str(E289))
import brake

spec = spec_from_file_location("e557_geometry", EXP/"E351-four-two-fast-source-recovery/recovery.py")
recovery = module_from_spec(spec)
# The older collision and brake helpers resolve different modules named model.
brake_model = sys.modules.pop("model")
try:
    spec.loader.exec_module(recovery)
finally:
    sys.modules["model"] = brake_model
carry = recovery.carry


def controls():
    wider = carry.load(E435/"evidence.json")["observations"]["wider"]
    wide = carry.load(E289/"evidence.json")["pinned_replays"][0]
    remake = carry.load(E311/"evidence.json")
    names = (("E435",E435/"candidates/wider-latch.fm2","E435/fceux-wider",wider["movie_sha256"],wider["trace_sha256"]),
             ("E289",E289/"candidates/wide-camera-entry.fm2","E289/wide-0",wide["movie_sha256"],wide["trace_sha256"]),
             ("E311",E311/"candidates/remake-from-r000.fm2","E311/fceux-transfer-001",remake["transferred_sha256"],
              remake["transferred_trace_sha256"]))
    refs, proof = {}, {}
    for label,movie,archive,movie_sha,trace_sha in names:
        rows,sha = carry.pin_samples(movie,OUT.parent/archive)
        assert (carry.digest(movie),sha)==(movie_sha,trace_sha)
        tiles = recovery.terrain(rows[START])
        for position in range(1332,MOUTH//16+8):
            expected_pipe = 1348 <= position <= 1356
            shove,vertical,pipe,mask = recovery.collision_model(tiles)(
                16*position,40,1,recovery.vstate(rows[START]))
            assert (shove,vertical[0],vertical[-1],pipe,mask)==(0,128,0,expected_pipe,255)
        sample_gap = carry.x16(rows[START])//16-carry.camera(rows[START])
        for f in range(START,LAST+1):
            r = rows[f]
            assert (r[0xce],r[0x1d],r[0x9f],r[0x490],r[0x785],r[0x3a1],r[0x723]) == (128,0,0,255,0,0,0)
            assert (r[0x75f],r[0x75c],r[0x0e],list(r[0x750:0x752]))==(3,1,3 if f==LAST else 8,[47,0])
            assert recovery.terrain(r) == tiles
            assert carry.x16(r)//16-carry.camera(r)==sample_gap
            assert not any(r[0xf+i] and r[0x16+i]==13 and r[0x6e+i]*256+r[0x87+i]==1352 for i in range(6))
            if f > START:
                prev = rows[f-1]
                after = brake.step(brake.movement(prev),*brake.input_class(r[0x6fc],True,True))
                assert after==brake.movement(r) and carry.x16(prev)+after[0]==carry.x16(r)
                whole = carry.x16(r)//16-carry.x16(prev)//16
                assert (r[0x6ff],carry.camera(r))==(whole,carry.camera(prev)+whole)
        assert rows[LAST][0x6ff]==0
        assert next(f for f in range(LAST+1,END+1) if carry.live(rows[f]) and carry.camera(rows[f])==0)==7236
        refs[label] = movie,rows
        proof[label] = dict(movie_sha256=movie_sha,trace_sha256=sha,gap=sample_gap,matched=LAST-START,
                            poses={f:carry.pose(f,rows[f]) for f in (START,7158,7159,EARLY,LAST,7236)})
    return refs,proof


def path_score(trace, date):
    ready, x_before, raw_before, x_brake, raw_brake = trace
    return (-date,-ready,x_before,-raw_before,x_brake,-raw_brake)


def scan(rows, camera_limit=LIMIT):
    raw = rows[START]
    gap = carry.x16(raw)//16-carry.camera(raw)
    active = {(brake.movement(raw),carry.x16(raw)):((),(LAST+1,0,40,0,40))}
    layers, work, winners = {},0,{}
    brake.MAX_EXTRA = 0
    brake.pace_possible.cache_clear()
    for date in range(START+1,LAST+1):
        grown = {}
        hits = 0
        for (motion,x),(history,marks) in active.items():
            if date >= EARLY:
                latches = brake.choices(motion,latch=True)
                work += len(latches)
                for after,pad in latches:
                    moved = x+after[0]
                    if not (x>=MOUTH and moved//16==x//16 and moved//16-gap<=camera_limit):
                        continue
                    hits += 1
                    rank = path_score(marks,date)+(moved,-after[0])
                    if date not in winners or rank > winners[date][0]:
                        winners[date] = rank,history+(pad,),after
            if date==LAST:
                continue
            moves = brake.choices(motion)
            work += len(moves)
            for after,pad in moves:
                moved = x+after[0]
                if moved//16-gap>camera_limit or not brake.pace_possible(after[0],moved,LAST-date):
                    continue
                ready, x_before, raw_before, x_brake, raw_brake = marks
                if moved>=MOUTH:
                    ready = min(ready,date)
                if date==7159:
                    x_before,raw_before = moved,after[0]
                if date==EARLY:
                    x_brake,raw_brake = moved,after[0]
                updated = ready,x_before,raw_before,x_brake,raw_brake
                key = after,moved
                if key not in grown or path_score(updated,date)>path_score(grown[key][1],date):
                    grown[key] = history+(pad,),updated
        assert work<=1_500_000 and len(grown)<=150_000
        layers[date] = dict(following=len(grown),latches=hits)
        active = grown
    return winners,dict(moves=work,layers=layers)


def reference_score(rows):
    first = next(f for f in range(START,LAST+1) if carry.x16(rows[f])>=MOUTH)
    marks = first,carry.x16(rows[7159]),rows[7159][0x57],carry.x16(rows[EARLY]),rows[EARLY][0x57]
    return path_score(marks,LAST)+(carry.x16(rows[LAST]),-rows[LAST][0x57])


def projection(result):
    rank,pads,motion = result
    return dict(date=-rank[0],first_mouth=-rank[1],x7159=rank[2]/16,raw7159=-rank[3],
                x7160=rank[4]/16,raw7160=-rank[5],latch_x=rank[6]/16,latch_raw=-rank[7],
                latch_force=motion[1],inputs=[brake.fm2(mask) for mask in pads])


def replay(label, control, rows, result, camera_limit):
    target = OUT/f"{label}-maturity.fm2"
    _,lines,indices,before = carry.fm2.read_movie(control)
    edits = [dict(frame=f,length=1,buttons=brake.fm2(pad)) for f,pad in enumerate(result[1],START+1)]
    if len(edits)+START==EARLY:
        edits.append(dict(frame=LAST,length=1,buttons="........"))
    target.write_bytes(carry.fm2.edited_movie(lines,indices,{"edits":edits}))
    after = carry.fm2.read_movie(target)[3]
    assert len(before)==len(after) and all((a[0],a[2])==(b[0],b[2]) for a,b in zip(before,after))
    folder = OUT/f"fceux-{label}-maturity"
    if not folder.exists():
        subprocess.run([sys.executable,"-B",str(VERIFY),"--movie",str(target),"--out",str(folder),
                        "--start",str(START),"--end",str(END)],cwd=ROOT,check=True,
                       env=dict(os.environ,QT_QPA_PLATFORM="offscreen",SDL_VIDEODRIVER="dummy"),stdout=sys.stderr)
    observed,sha = carry.pin_samples(target,folder)
    assert observed[START]==rows[START]
    date = -result[0][0]
    r = observed[date]
    assert (r[0x0e],r[0x6ff],carry.x16(r),r[0x57])==(3,0,result[0][6],-result[0][7])
    assert carry.camera(r)<=camera_limit and all(observed[f][0x750:0x752]==bytes((47,0)) for f in range(date,END+1))
    assert all(carry.camera(observed[f])==carry.camera(r) for f in range(date,date+49))
    room = next(f for f in range(date+1,END+1) if carry.live(observed[f]) and carry.camera(observed[f])==0)
    start = next(f for f in range(START,date+1) if carry.x16(observed[f])>=MOUTH)
    assert (start,carry.x16(observed[7159]),observed[7159][0x57])==(-result[0][1],result[0][2],-result[0][3])
    return target,dict(floor=carry.pose(START,observed[START]),room=room,
                       points={f:carry.pose(f,observed[f]) for f in (7158,7159,EARLY,LAST)},
                       movie_sha256=carry.digest(target),trace_sha256=sha)


def run():
    refs,proof = controls()
    baseline = reference_score(refs["E435"][1])
    reports, leaders, pinned = {}, [], None
    for label,(movie,rows) in refs.items():
        winners,detail = scan(rows)
        assert LAST in winners and winners[LAST][0] >= reference_score(rows)
        for date,result in winners.items():
            if result[0] > baseline:
                leaders.append((result[0],f"{label}-full",label,result,LIMIT))
        reports[label] = dict(detail,leaders={f:projection(r) for f,r in winners.items()})
    other = carry.load(E289/"evidence.json")["pinned_replays"][1]
    other_movie = OUT.parent/"E289/wide-1.fm2"
    alternate,sha = carry.pin_samples(other_movie,OUT.parent/"E289/wide-1")
    assert (carry.digest(other_movie),sha)==(other["movie_sha256"],other["trace_sha256"])
    assert alternate[START]==refs["E289"][1][START] and carry.camera(alternate[LAST])==1215
    reserve = max(reference_score(refs["E289"][1]),reference_score(alternate))
    proof["E289-second"] = dict(movie_sha256=other["movie_sha256"],trace_sha256=sha,
                               poses={f:carry.pose(f,alternate[f]) for f in (7159,EARLY,LAST,7236)})
    for label in ("E435","E289"):
        winners,detail = scan(refs[label][1],1215)
        reports[f"{label}-reserve"] = dict(detail,leaders={f:projection(r) for f,r in winners.items()})
        for result in winners.values():
            if result[0] > reserve:
                leaders.append((result[0],f"{label}-reserve",label,result,1215))
    if leaders:
        _,stage,label,result,ceiling = max(leaders)
        target,pinned = replay(stage,*refs[label],result,ceiling)
        retained = HERE/"candidates/earlier-source-prep.fm2"
        retained.parent.mkdir(exist_ok=True)
        shutil.copyfile(target,retained)
        pinned.update(origin=label,camera_ceiling=ceiling,movie=retained.relative_to(HERE).as_posix())
    return dict(controls=proof,reference_score=baseline,reserve_score=reserve,models=reports,pinned=pinned)


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
