#!/usr/bin/env python3
"""Archive original-start FCEUX checks of transferred and collision effects."""
import csv, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).parent
LOCAL=ROOT/'local/experiments/E017'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return {int(r['frame']):{k:int(v) for k,v in r.items()} for r in csv.DictReader(p.open())}
def pos(r): return r['x_page']*256+r['x']+r['x_sub']/256
def match(r,p): return all(r[k]==v for k,v in p.items())
def main():
    baseline=read(LOCAL/'physics-baseline-001/trace.csv')
    reports=[];selected=[]
    for name in ['physics-wall-tie-001','physics-wall-ejection-001','physics-transfer-complete-001']:
        directory=LOCAL/name;m=json.loads((directory/'validation.json').read_text());rows=read(directory/'trace.csv')
        assert m['status']=='complete' and sha(directory/'trace.csv')==m['trace_sha256'] and sha(directory/'hooks.csv')==m['hooks_sha256']
        assert sha(Path(m['movie']))==m['hashes']['movie']
        if name=='physics-wall-tie-001':
            assert pos(rows[16183])==2436.0625 and pos(rows[16183])-pos(baseline[16183])==1
            pipe=next(f for f,r in rows.items() if r['engine']==3);assert pipe==16184
            ready=next(f for f,r in rows.items() if f>pipe and match(r,dict(world=7,level=3,mode=1,task=3,engine=8,area_type=3,area_pointer=101,entrance_page=12,x_page=12)))
            assert ready==16354
            measured=dict(x_after16183=2436.0625,local_x_lead=1,pipe_entry=pipe,next_room_ready=ready,next_room_gain=0)
            frames={16163,16164,16174,16179,16180,16181,16182,16183,16184,16353,16354}
        elif name=='physics-wall-ejection-001':
            assert pos(rows[16164])-pos(baseline[16164])==0.9375
            assert rows[16164]['x_speed']==255 and rows[16164]['moving']==2
            assert pos(rows[16174])<pos(baseline[16174])
            measured=dict(x_lead_after16164=0.9375,raw_signed_speed_after16164=-1,moving_after16164=2,x_delta_after16174=pos(rows[16174])-pos(baseline[16174]),completed_section=False)
            frames=set(range(16162,16176))
        else:
            assert pos(rows[3609])-pos(baseline[3609])==1.9375
            pipe=next(f for f,r in rows.items() if f>3700 and r['engine']==3);assert pipe==3772
            ready=next(f for f,r in rows.items() if match(r,dict(world=3,level=0,mode=1,task=3,engine=8,area_type=1,area_pointer=194,entrance_page=6)));assert ready==3981
            assert not any(r['engine']==11 for r in rows.values())
            measured=dict(x_lead_after3609=1.9375,pipe_entry=pipe,baseline_pipe_entry=3766,world4_1_ready=ready,next_level_gain=0)
            frames={3517,3548,3571,3572,3590,3609,3661,3662,3663,3664,3701,3716,3737,3738,3739,3740,3741,3771,3772,3980,3981}
        reports.append(dict(local_run=str(directory.relative_to(ROOT)),validation=m,measured=measured))
        selected.extend(dict(run=name,**rows[f]) for f in sorted(frames))
    full=LOCAL/'fceux-transfer-full-001';m=json.loads((full/'measurement.json').read_text())
    assert m['status']=='complete' and m['full_completion'] and m['published_convention_frame']==17868 and m['events']['axe_handler']==17867 and m['events']['late_ending']==18757
    assert sha(full/'trace.csv')==m['trace_sha256'] and m['hashes']['movie']==reports[-1]['validation']['hashes']['movie']
    report=dict(note='Read-only independent FCEUX observations. The repaired 1-2 movie completes with a calibrated full-run tie. Wall candidates demonstrate bounded local effects, not a new room gain.',sections=reports,full_run=dict(local_run=str(full.relative_to(ROOT)),measurement=m,screenshots_sha256={p.name:sha(p) for p in sorted(full.glob('frame-*.png'))},visual_check='Viewed frames 17867, 17868 and 17869: sprites disappear at 17868 and return at 17869, matching the calibrated displayed finish.'))
    (HERE/'continuation-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    with (HERE/'continuation-checkpoints.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(selected[0]),lineterminator='\n');w.writeheader();w.writerows(selected)
    print('FCEUX: repaired 1-2 ready3981/full17868; raised-pipe ready16354; skipped-ejection lead erased by16174')
if __name__=='__main__': main()
