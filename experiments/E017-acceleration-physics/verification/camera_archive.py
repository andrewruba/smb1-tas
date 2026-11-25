#!/usr/bin/env python3
"""Archive independent FCEUX evidence for the completed acceleration route."""
import csv,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).parent
LOCAL=ROOT/'local/experiments/E017'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return [{k:int(v) for k,v in r.items()} for r in csv.DictReader(p.open())]
def matches(r,want):return all(r[k]==v for k,v in want.items())
def write(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
    controls=read(LOCAL/'physics-baseline-001/trace.csv');old=read(ROOT/'local/experiments/E001/calibration-001/baseline-a/trace.csv');common=set(controls[0])&set(old[0]);assert all(all(a[k]==b[k] for k in common) for a,b in zip(controls,old))
    sections=[];selected=[]
    frames={6816,6817,6818,6819,6826,6827,6833,6843,7141,7153,7157,7162,7163,7164,7165,7211,7212,7237,7238,7239,7240,7723,7932,7933}
    for name in ['physics-camera-recovery-001','physics-camera-complete-001','physics-camera-coast-001','physics-camera-nine-001']:
        p=LOCAL/name;meta=json.loads((p/'validation.json').read_text());rows=read(p/'trace.csv');assert meta['status']=='complete' and sha(p/'trace.csv')==meta['trace_sha256'] and sha(p/'hooks.csv')==meta['hooks_sha256'];assert sha(Path(meta['movie']))==meta['hashes']['movie']
        warp=next((r['frame'] for r in rows if matches(r,dict(world=3,level=1,mode=1,task=3,engine=8,area_type=1,area_pointer=47,entrance_page=0))),None)
        ready=next((r['frame'] for r in rows if matches(r,dict(world=7,level=0,mode=1,task=3,engine=8,area_type=1,area_pointer=48,entrance_page=0))),None)
        first40=next(r['frame'] for r in rows if r['frame']>=6817 and r['x_speed']==40)
        x=next(r for r in rows if r['frame']==6843);position=x['x_page']*256+x['x']+x['x_sub']/256
        assert not any(r['engine']==11 for r in rows)
        if name=='physics-camera-nine-001':assert warp==7238 and ready==7933
        if name=='physics-camera-recovery-001':assert first40==6827 and position==557.25
        sections.append(dict(local_run=str(p.relative_to(ROOT)),validation=meta,measured=dict(warp_ready=warp,world8_1_ready=ready,first_speed40_after6817=first40,x_at6843=position)))
        selected.extend(dict(run=name,**r) for r in rows if r['frame'] in frames)
    full=LOCAL/'fceux-camera-full-001';m=json.loads((full/'measurement.json').read_text());assert m['full_completion'] and m['published_convention_frame']==17868 and m['events']['axe_handler']==17867 and m['events']['late_ending']==18757;assert sha(full/'trace.csv')==m['trace_sha256'];assert m['hashes']['movie']==sections[-1]['validation']['hashes']['movie']
    report=dict(note='Original-start FCEUX confirms faster4-2 recovery and nine-frame earlier wrong-warp readiness, but8-1/full finish remain tied. No record promotion.',baseline_control=dict(local_run='local/experiments/E017/physics-baseline-001',validation=json.loads((LOCAL/'physics-baseline-001/validation.json').read_text()),compared_frames=len(controls),compared_fields=sorted(common),differences=0),sections=sections,full_run=dict(local_run=str(full.relative_to(ROOT)),measurement=m,screenshots_sha256={p.name:sha(p)for p in sorted(full.glob('frame-*.png'))},visual_check='Viewed17867/17868/17869: sprites disappear17868 and return17869, matching E001 timing convention.'))
    (HERE/'camera-validation.json').write_text(json.dumps(report,indent=2)+'\n');write(HERE/'camera-checkpoints.csv',selected)
    write(HERE/'baseline-physics-checkpoints.csv',[r for r in controls if r['frame'] in {3508,3517,3548,3571,3572,3586,3590,3611,3612,3613,16162,16163,16164,16165,16166,17466,17468,17589,17610,17611,17612,17613,17614,17621}])
    hooks=list(csv.DictReader((LOCAL/'physics-baseline-001/hooks.csv').open()));write(HERE/'baseline-instruction-checkpoints.csv',[r for r in hooks if int(r['frame']) in {3571,3572,16163,16164,17611,17612,17613}])
    print('FCEUX:7238 warp,7933 next level,17868 full finish; baseline observer matches20 shared fields over17868frames')
if __name__=='__main__':main()
