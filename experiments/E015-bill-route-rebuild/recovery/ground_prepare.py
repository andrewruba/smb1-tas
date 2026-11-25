#!/usr/bin/env python3
"""Couple the two grounded-preparation inputs with a fresh ledge jump."""
import argparse,json,hashlib
from pathlib import Path
from generate import SEED,SEED_SHA,compress
MODES={'n':'........','b':'......B.','r':'R.......','rb':'R.....B.','l':'.L......','lb':'.L....B.','lr':'RL......','lrb':'RL....B.'}
def generate():
 assert hashlib.sha256(SEED.read_bytes()).hexdigest()==SEED_SHA
 trials=[dict(id='noop',edits=[])]
 for jump in range(12205,12209):
  for hold in [1,2,4]:
   for n1,b1 in MODES.items():
    for n2,b2 in MODES.items():
     m={f:'R.....B.' for f in range(12200,12281)}
     m[jump-2]=b1;m[jump-1]=b2
     for f in range(jump,jump+hold):m[f]=m[f][:7]+'A'
     trials.append(dict(id=f'ground-j{jump}-h{hold}-{n1}-{n2}',edits=compress(m)))
 assert len(trials)==769
 return dict(branch_frame=12199,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
 print(len(generate()['trials']),'entries')
