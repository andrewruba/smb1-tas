#!/usr/bin/env python3
"""Avoid fourth-jump stair-side collision before the final acceleration."""
import argparse,hashlib,json
from pathlib import Path
from generate import ROOT,TARGET,compress
HERE=Path(__file__).resolve().parent
SEED=HERE/'candidates/top-floor-repaired.fm2'
SHA='273f6a15b3de1ae56719b1ee1efd9e8e3249219bee22d45050143c1902bacda9'
def generate():
    assert hashlib.sha256(SEED.read_bytes()).hexdigest()==SHA
    pads=[r.split('|')[2] for r in SEED.read_text().splitlines() if r.startswith('|')]
    trials=[dict(id='noop',edits=[])]
    for hold in range(1,5):
      for start in range(12388,12396):
       for n in [1,2]:
        for mask in ['R.......','.L......','........','R.....B.']:
            m={f:pads[f-1][:7]+('A' if f<12386+hold else '.') for f in range(12386,12398)}
            for f in range(start,start+n):m[f]=mask[:7]+m[f][7]
            trials.append(dict(id=f'top-h{hold}-p{start}-n{n}-{mask.replace(".","") or "N"}',edits=compress(m)))
    assert len(trials)==257
    return dict(branch_frame=12385,end_frame=13400,target=TARGET,trials=trials)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
    print(len(generate()['trials']),'entries')
