#!/usr/bin/env python3
"""Fine brake subsets with minimally changed jump/steering schedule."""
import argparse,hashlib,json
from pathlib import Path
from generate import ROOT,SHA,compress

def generate(part):
 raw=(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')];trials=[]
 for bits in range(32):
  for j2 in range(11961,11964):
   for h2 in range(10,15):
    for j3 in range(11979,11984):
     m={f:pads[f-1] for f in range(11959,12006)}
     for start,hold in [(11962,12),(11981,22)]:
      for f in range(start,start+hold):m[f]=m[f][:7]+'.'
     for start,hold in [(j2,h2),(j3,22)]:
      for f in range(start,start+hold):m[f]=m[f][:7]+'A'
     for n in range(5):
      f=11959+n
      if bits & (1<<n):m[f]='..'+m[f][2:]
     trials.append(dict(id=f'm{bits}-j{j2}-h{h2}-k{j3}',edits=compress(m)))
 assert len(trials)==2400 and part in [0,1,2]
 return dict(branch_frame=11950,end_frame=12030,trials=[dict(id='noop',edits=[])]+trials[part*800:(part+1)*800])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
