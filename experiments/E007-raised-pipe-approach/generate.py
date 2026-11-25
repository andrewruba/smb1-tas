#!/usr/bin/env python3
"""E007: earlier-hop geometry, then contact-dependent continuation; shared harness unchanged."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
TARGET = {'0x075f':7,'0x075c':3,'0x0770':1,'0x0772':3,'0x000e':8,
          '0x074e':3,'0x0750':101,'0x0751':12,'0x006d':12}

def compress(masks):
    out=[]
    for frame,buttons in sorted(masks.items()):
        if out and out[-1]['buttons']==buttons and out[-1]['frame']+out[-1]['length']==frame:
            out[-1]['length']+=1
        else:out.append(dict(frame=frame,length=1,buttons=buttons))
    return out

def pads(movie):
    raw=movie.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==BASELINE
    return [r.split(b'|')[2].decode() for r in raw.splitlines() if r.startswith(b'|')]

def approach(p,j1,h1,j2,h2):
    # Only the A bit changes. All original directional/B inputs are preserved.
    masks={f:p[f-1][:7]+'.' for f in range(16071,16164)}
    for j,h in ((j1,h1),(j2,h2)):
        for f in range(j,j+h):masks[f]=masks[f][:7]+'A'
    return masks

def trial_tuples():
    tuples={(16077,32,j,h) for j in range(16127,16142) for h in (8,12,16,20,24,25,28,32)}
    tuples.update((j,h,16135,25) for j in range(16073,16082) for h in (24,28,32,36))
    tuples.update(itertools.product((16073,16075,16077,16079,16081),(24,28,32,36),
                                    (16129,16132,16135,16138,16141),(20,25,30)))
    tuples.add((16077,32,16135,25))
    return sorted(t for t in tuples if t[2]+t[3] <= 16163)

def generate(p,end):
    trials=[dict(id='noop',edits=[])]
    for j1,h1,j2,h2 in trial_tuples():
        masks=approach(p,j1,h1,j2,h2)
        if (j1,h1,j2,h2)==(16077,32,16135,25):
            assert all(v==p[f-1] for f,v in masks.items())
        trials.append(dict(id=f'a{j1}-h{h1}-b{j2}-n{h2}',edits=compress(masks)))
    return dict(branch_frame=16070,end_frame=end,target=TARGET if end>16163 else {},trials=trials)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--end',type=int,choices=(16163,16400),required=True)
    args=ap.parse_args()
    config=generate(pads(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2'),args.end)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('x') as f:json.dump(config,f,indent=2);f.write('\n')
    print(len(config['trials']), 'explicit entries', args.out)
