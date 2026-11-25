#!/usr/bin/env python3
"""Jump from the earlier grounded frame11913, then rebuild the tall-pipe approach."""
import argparse,hashlib,json
from pathlib import Path
from generate import ROOT,SHA,compress

def generate(part):
 raw=(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')];trials=[]
 for j1 in [11914,11917]:
  for h1 in [16,18,20,22]:
   for j2 in range(11955,11963):
    for h2 in [10,12,14]:
     for j3 in range(11974,11983,2):
      for remove in [0,1]:
       m={f:pads[f-1] for f in range(11914,12005)}
       for start,hold in [(11917,18),(11962,12),(11981,22)]:
        for f in range(start,start+hold):m[f]=m[f][:7]+'.'
       for start,hold in [(j1,h1),(j2,h2),(j3,22)]:
        for f in range(start,start+hold):m[f]=m[f][:7]+'A'
       if remove:
        for f in range(11959,11964):m[f]='..'+m[f][2:]
       trials.append(dict(id=f'a{j1}-h{h1}-b{j2}-h{h2}-c{j3}-r{remove}',edits=compress(m)))
 assert len(trials)==1920 and part in [0,1,2]
 return dict(branch_frame=11910,end_frame=12030,trials=[dict(id='noop',edits=[])]+trials[part*640:(part+1)*640])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
