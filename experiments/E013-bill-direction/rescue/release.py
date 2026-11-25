#!/usr/bin/env python3
"""Change the seed's earlier release together with continued steering, before slot clearance."""
import argparse,hashlib,json
from pathlib import Path
from generate import compress,SEED,SEED_SHA

def generate():
 raw=SEED.read_bytes();assert hashlib.sha256(raw).hexdigest()==SEED_SHA
 pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
 trials=[dict(id='noop',edits=[])]
 def variation(hold,steer,mode,jump=None,jhold=None):
  m={f:pads[f-1] for f in range(12109,12248)}
  for f in range(12109,12123):m[f]=m[f][:7]+'.'
  for f in range(12109,12103+hold):m[f]=m[f][:7]+'A'
  for f in range(steer,12248):m[f]=mode[:7]+m[f][7]
  if jump is not None:
   for f in range(12145,12149):m[f]=m[f][:7]+'.'
   for f in range(jump,jump+jhold):m[f]=m[f][:7]+'A'
  return compress(m)
 for hold in range(12,27):
  for steer in [12110,12122,12130,12140,12150,12160]:
   for name,mask in [('r','R.......'),('rb','R.....B.')]:
    trials.append(dict(id=f'h{hold}-s{steer}-{name}',edits=variation(hold,steer,mask)))
 for hold in [14,18,20,22]:
  for jump in [12142,12144,12146,12148]:
   for jhold in [2,6,10]:trials.append(dict(id=f'h{hold}-j{jump}-n{jhold}',edits=variation(hold,12122,'R.....B.',jump,jhold)))
 return dict(branch_frame=12108,end_frame=12400,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
