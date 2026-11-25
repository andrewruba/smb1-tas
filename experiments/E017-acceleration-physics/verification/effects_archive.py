#!/usr/bin/env python3
"""Independently archive the two opposite fractional-force effects."""
import csv,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).parent;LOCAL=ROOT/'local/experiments/E017'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return {int(r['frame']):{k:int(v)for k,v in r.items()}for r in csv.DictReader(p.open())}
def pos(r):return r['x_page']*256+r['x']+r['x_sub']/256
def main():
    base=read(LOCAL/'physics-baseline-001/trace.csv');runs=[];selected=[]
    for name in ['physics-transfer-coast-001','physics-startup-force-001']:
        p=LOCAL/name;m=json.loads((p/'validation.json').read_text());assert m['status']=='complete' and sha(p/'trace.csv')==m['trace_sha256'] and sha(p/'hooks.csv')==m['hooks_sha256'];assert sha(Path(m['movie']))==m['hashes']['movie'];rows=read(p/'trace.csv')
        if 'transfer' in name:
            keys=['x_page','x','x_sub','y','y_high','camera_page','camera_x']
            assert all(all(rows[f][k]==base[f][k] for k in keys) for f in range(3508,3549))
            assert rows[3517]['x_force']==200 and base[3517]['x_force']==196
            assert pos(rows[3609])-pos(base[3609])==1.9375
            assert rows[3609]['camera_page']*256+rows[3609]['camera_x']-(base[3609]['camera_page']*256+base[3609]['camera_x'])==-2
            measured=dict(identical_position_and_camera_through=3548,force_after3517=200,baseline_force_after3517=196,x_lead_after3609=1.9375,camera_delta_after3609=-2,completed_section=False)
            frames={3508,3509,3517,3548,3549,3571,3572,3585,3586,3587,3590,3609,3635,3643}
        else:
            assert rows[17611]['x_force']==32 and base[17611]['x_force']==240
            assert rows[17612]['x_speed']==25 and base[17612]['x_speed']==26
            assert pos(rows[17626])-pos(base[17626])==-0.5
            first=next(f for f,r in rows.items() if f>=17610 and r['x_speed']==40);assert first==17622
            measured=dict(force_after17611=32,baseline_force_after17611=240,boost_speed_after17612=25,baseline_boost_speed=26,x_delta_after17626=-0.5,first_speed40=first,baseline_first_speed40=17621,completed_section=False)
            frames=set(range(17610,17623))|{17589,17626}
        for f in sorted(frames):selected.append(dict(run=name,**rows[f]))
        runs.append(dict(local_run=str(p.relative_to(ROOT)),validation=m,measured=measured))
    (HERE/'physics-effects-validation.json').write_text(json.dumps(dict(note='Original-start read-only FCEUX physics checks. These are local state/position effects, not completed route or record gains.',runs=runs),indent=2)+'\n')
    with (HERE/'physics-effects-checkpoints.csv').open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(selected[0]),lineterminator='\n');w.writeheader();w.writerows(selected)
    print('FCEUX confirms +1.9375px coast/clip lead and -0.5px cap-carry loss')
if __name__=='__main__':main()
