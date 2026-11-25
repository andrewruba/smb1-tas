#!/usr/bin/env python3
"""Probe 64 gameplay masks around two side-pipe entries; no RAM/ROM edits."""
import argparse,csv,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
def generate(window,part):
 movie=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2';assert hashlib.sha256(movie.read_bytes()).hexdigest()==BASE
 # FM2 order R,L,D,U,Start,Select,B,A. Enumerate six gameplay buttons;
 # Start/Select stay released so pause/menu behavior does not dominate novelty.
 masks=[''.join((c if bits & (1<<i) else '.') for i,c in enumerate('RLDU'))+'..'+('B' if bits&16 else '.')+('A' if bits&32 else '.') for bits in range(64)]
 starts=range(752,765,2) if window=='one' else range(17403,17416,2)
 trials=[]
 for start in starts:
  for length in [1,2,4,16]:
   for i,mask in enumerate(masks):trials.append(dict(id=f'p{start}-n{length}-m{i:02d}',edits=[dict(frame=start,length=length,buttons=mask)]))
 trials=[dict(id='noop',edits=[])]+trials[part*896:(part+1)*896]
 if window=='one':
  branch,end=750,1120;target={'0x075f':0,'0x075c':0,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x006d':10}
 else:
  branch,end=17400,17680;target={'0x075f':7,'0x075c':3,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':3,'0x006d':16}
 return dict(branch_frame=branch,end_frame=end,target=target,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--window',choices=['one','water'],required=True);p.add_argument('--part',type=int,choices=[0,1],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(generate(a.window,a.part),indent=2)+'\n')
