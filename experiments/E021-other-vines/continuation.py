#!/usr/bin/env python3
"""Finite controller suffix transfers; no game-state writes."""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('level',choices=['three-one','five-two']);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
ref=[line.split('|')[2] for line in (ROOT/'local/experiments/E021/reference/happylee-mars608-warpless-3728M.fm2').read_text().splitlines() if line.startswith('|')]
branch,anchor,end={'three-one':(18665,18199,20100),'five-two':(35672,35472,37500)}[a.level]
def pack(values):
 edits=[];start=branch+1;old=values[0]
 for i,value in enumerate(values[1:]+[None],start=branch+2):
  if value!=old:edits.append(dict(frame=start,length=i-start,buttons=old));start=i;old=value
 return edits
trials=[dict(id='noop',edits=[])]
for shift in (range(-4,5) if a.level=='three-one' else range(-8,9)):
 values=[ref[anchor+frame-branch+shift-1].replace(' ','.') for frame in range(branch+1,end+1)]
 sign='m' if shift<0 else 'p';tag=f'{sign}{abs(shift):02d}'
 trials.append(dict(id=f'suffix-{tag}',edits=pack(values)))
 if a.level=='three-one':
  for delay in [0,2,4]:
   for hold in [16,24,40]:
    changed=values.copy()
    for i in range(delay+hold):changed[i]='R.....B.' if i<delay else 'R.....BA'
    trials.append(dict(id=f'suffix-{tag}-j{delay}-h{hold}',edits=pack(changed)))
with a.out.open('x') as f:json.dump(dict(branch_frame=branch,end_frame=end,trials=trials),f,indent=2);f.write('\n')
print(len(trials))
