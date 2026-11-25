#!/usr/bin/env python3
"""Repair second-piranha collision by preserving altitude before the next pipe landing."""
import argparse,json,hashlib
from pathlib import Path
from compose import SEEDS,HERE
from generate import ROOT,compress

def generate():
 base=[s.split('|')[2] for s in SEEDS[0][1].read_text().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for name,path,digest in SEEDS[1:]:
  raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==digest;pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
  start=11980 if name=='early' else 11981
  original={f:pads[f-1] for f in range(11911,12061) if pads[f-1]!=base[f-1]}
  trials.append(dict(id=f'{name}-control',edits=compress(original)))
  for hold in range(21,27):
   for jump in range(12036,12043):
    for h2 in [1,2,3,4,8,12]:
     m={f:pads[f-1] for f in range(11911,12061)}
     for s,n in [(start,22),(12039,1)]:
      for f in range(s,s+n):m[f]=m[f][:7]+'.'
     for s,n in [(start,hold),(jump,h2)]:
      for f in range(s,s+n):m[f]=m[f][:7]+'A'
     trials.append(dict(id=f'{name}-h{hold}-j{jump}-h{h2}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==760
 return dict(branch_frame=11910,end_frame=12120,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
