#!/usr/bin/env python3
"""Finite earlier-history perturbations composed with E013's slot-3 paratroopa seed."""
import argparse, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SEED=ROOT/'experiments/E013-bill-direction/candidates/upper-earlier.fm2'
SEED_SHA='986f292403d121f634aad1fa06b731cacccc55d60bf50bd4161039ba3c7d22db'

def compress(masks):
    out=[]
    for frame,buttons in sorted(masks.items()):
        if out and out[-1]['buttons']==buttons and out[-1]['frame']+out[-1]['length']==frame:out[-1]['length']+=1
        else:out.append(dict(frame=frame,length=1,buttons=buttons))
    return out

def generate(family,part=0):
    raw=SEED.read_bytes();assert hashlib.sha256(raw).hexdigest()==SEED_SHA
    pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
    trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:pads[f-1][:7]+'.' for f in range(12149,12154)}))]
    variants=[]
    if family=='hops':
        for original,oldhold in [(11777,22),(11852,21),(11885,1),(11917,18),(11981,22),(12039,1),(12102,13)]:
            for shift in range(-2,3):
                for hold in range(1,31):
                    start=original+shift
                    m={f:pads[f-1] for f in range(min(original,start),max(original+oldhold,start+hold))}
                    for f in range(original,original+oldhold):m[f]=m[f][:7]+'.'
                    for f in range(start,start+hold):m[f]=m[f][:7]+'A'
                    variants.append(dict(id=f'j{original}-s{shift+2}-h{hold}',edits=compress(m)))
        assert len(variants)==1050 and part in (0,1)
        trials.extend(variants[part*525:(part+1)*525])
    elif family=='steering':
        modes={'r':'R.......','rb':'R.....B.','l':'.L......','lb':'.L....B.','lr':'RL......','lrb':'RL....B.','b':'......B.','n':'........'}
        for start in range(11760,12121,12):
            for name,mask in modes.items():
                for length in [1,2,4]:
                    m={f:mask[:2]+pads[f-1][2:6]+mask[6]+pads[f-1][7] for f in range(start,start+length)}
                    trials.append(dict(id=f'p{start}-{name}-n{length}',edits=compress(m)))
        assert len(trials)==746
    else:raise ValueError(family)
    return dict(branch_frame=11750,end_frame=12280,trials=trials)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--family',choices=['hops','steering'],required=True);p.add_argument('--part',type=int,default=0);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.family,a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
    print(len(c['trials']),'explicit entries')
