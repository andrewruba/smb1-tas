#!/usr/bin/env python3
"""Repair tall-pipe contact with retimed hop edges and persistent forward acceleration."""
import argparse,json
from pathlib import Path
from generate import ROOT,SHA,compress
import hashlib

def generate(part):
 raw=(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
 trials=[]
 for brake in range(6):
  for j2 in range(11961,11966):
   for h2 in [8,10,12,14,16,18]:
    for j3 in range(11978,11991,2):
     m={f:'R.....B.' for f in range(11959,12031)}
     for f in range(11959,11959+brake):m[f]='.L....B.'
     for start,hold in [(j2,h2),(j3,22)]:
      for f in range(start,start+hold):m[f]=m[f][:7]+'A'
     trials.append(dict(id=f'b{brake}-j{j2}-h{h2}-k{j3}',edits=compress(m)))
 assert len(trials)==1260 and part in [0,1]
 return dict(branch_frame=11950,end_frame=12030,trials=[dict(id='noop',edits=[])]+trials[part*630:(part+1)*630])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
