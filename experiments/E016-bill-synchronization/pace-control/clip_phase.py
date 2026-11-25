#!/usr/bin/env python3
"""Finite late air-phase refinement of six near-base descent trajectories."""
import argparse,hashlib,json
from pathlib import Path
from generate import BASE,SHA,TARGET,ROOT,compress
FAST=ROOT/'experiments/E015-bill-route-rebuild/speed/candidates/fast-cannon-approach.fm2'
FAST_SHA='d6a4fc5e22d8dca8dce9c9eb9447b2316a3a0f499031b0a6b0945af1292bba37'
SHAPES=[(12308,4),(12308,5),(12309,3),(12309,4),(12310,3),(12310,4)]


def generate(part):
    assert part in [0,1]
    assert hashlib.sha256(BASE.read_bytes()).hexdigest()==SHA
    assert hashlib.sha256(FAST.read_bytes()).hexdigest()==FAST_SHA
    seed=BASE if part==0 else FAST
    pads=[r.split('|')[2] for r in seed.read_text().splitlines() if r.startswith('|')]
    trials=[dict(id='noop',edits=[])]
    for jump,hold in SHAPES:
        m={f:pads[f-1] for f in range(12031,12531)}
        for f in range(12287,12531):m[f]='R.....B.'
        for f in range(12288,12294):m[f]='R.....BA'
        for f in range(jump,jump+hold):m[f]='R.....BA'
        trials.append(dict(id=f'phase-p{part}-j{jump}-h{hold}-straight',edits=compress(m)))
        for start in range(12325,12356,5):
            for length in range(1,5):
                for name,mask in [('l','.L......'),('lr','RL......')]:
                    x=dict(m)
                    for f in range(start,start+length):x[f]=mask
                    trials.append(dict(id=f'phase-p{part}-j{jump}-h{hold}-s{start}-n{length}-{name}',edits=compress(x)))
    assert len(trials)==343
    return dict(branch_frame=12030,end_frame=13400,target=TARGET,trials=trials)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(a.part),indent=2)+'\n')
    print(len(generate(a.part)['trials']),'entries')
