#!/usr/bin/env python3
"""Finite earlier-hop/top-clip setup grid; use exported full movies for continuation."""
import argparse,json
from generate import ROOT,pads,compress
p=argparse.ArgumentParser();p.add_argument('--out',type=__import__('pathlib').Path,required=True);p.add_argument('--withhold-resume-right',action='store_true');a=p.parse_args()
base=pads(ROOT/'local/experiments/E008/pipe-001/candidates/b7154-lr7159-d7165-n0.fm2')
trials=[]
for jump in range(6772,6777):
 for hold in [9,11,13]:
  for backward in [6,8,10]:
   for tap in range(6788,6793):
    for exit in range(6798,6803):
     m={f:'R.....B.' for f in range(6771,6806)}
     m[jump-1]='.L....B.'
     for f in range(jump,jump+hold):m[f]='R.....BA' if f>=jump+2+backward and not a.withhold_resume_right else '......BA'
     for f in range(jump+2,jump+2+backward):m[f]='.L....B'+('A' if jump<=f<jump+hold else '.')
     for f in range(tap,tap+2):m[f]='.L....B'+('A' if jump<=f<jump+hold else '.')
     for f in range(tap+2,exit):m[f]='......B.'
     m[exit]='R.....BA'
     if not a.withhold_resume_right and (jump,hold,backward,tap,exit)==(6774,11,8,6790,6800):assert all(v==base[f-1] for f,v in m.items())
     trials.append(dict(id=f'j{jump}-h{hold}-b{backward}-t{tap}-e{exit}',edits=compress(m)))
a.out.mkdir(parents=True,exist_ok=False)
for n,start in enumerate(range(0,len(trials),750),1):
 c=dict(branch_frame=6768,end_frame=6843,trials=[dict(id='noop',edits=[])]+trials[start:start+750])
 (a.out/f'clip-{n}.json').write_text(json.dumps(c,indent=2)+'\n')
print('total',len(trials))
