#!/usr/bin/env python3
"""Enumerate bounded final-room landing input states without altering the harness."""
import argparse, hashlib, itertools, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
MOVIE = ROOT / 'movies/reference/happylee-smb-warps-1715M.fm2'
SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
BUTTONS = 'RLDUTSBA'
def buttons(mask):
    return ''.join(c if mask & (1 << (7-i)) else '.' for i,c in enumerate(BUTTONS))
def generate(part, family='down'):
    assert hashlib.sha256(MOVIE.read_bytes()).hexdigest() == SHA
    assert family in ('down', 'jump') and part in range(5)
    bit = 32 if family == 'down' else 1
    masks = [r*128+l*64+b*2+v*bit for r,l,b,v in itertools.product(range(2), repeat=4)]
    tuples = list(itertools.product(masks, repeat=3))
    trials = [dict(id='noop', edits=[])]
    for index in range(part*900, min((part+1)*900, len(tuples))):
        trials.append(dict(id=f'{family}-{index:04d}', edits=[dict(frame=17611+i,length=1,buttons=buttons(mask)) for i,mask in enumerate(tuples[index])]))
    return dict(branch_frame=17610,end_frame=17626,trials=trials)
if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--family',choices=['down','jump'],default='down');p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:json.dump(generate(a.part,a.family),f,indent=2);f.write('\n')
