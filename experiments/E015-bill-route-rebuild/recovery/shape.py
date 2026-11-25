#!/usr/bin/env python3
"""Reshape the pre-cannon jump with A release/repress and rebuilt run input."""
import argparse,json
from pathlib import Path
from generate import ROOT,SEED,SEED_SHA,compress
import hashlib

def generate(part):
 raw=SEED.read_bytes();assert hashlib.sha256(raw).hexdigest()==SEED_SHA
 pads=[r.split('|')[2] for r in raw.decode().splitlines() if r.startswith('|')]
 trials=[]
 for start in [12166,12167,12168,12169,12170]:
  for hold in [4,5,6,7,8,9]:
   for gap in [0,1,2,3,4]:
    for hold2 in ([0] if gap==0 else [1,3,6,12]):
     for mode in ['late_rb','all_rb','rb_after12204','r12203','lr12201']:
      m={f:pads[f-1][:7]+'.' for f in range(12161,12281)}
      run_start=12161 if mode=='all_rb' else 12204 if mode=='rb_after12204' else 12200
      for f in range(run_start,12281):m[f]='R.....B.'
      if mode=='r12203':m[12203]='R.......'
      if mode=='lr12201':m[12201]='RL....B.'
      for f in range(start,start+hold):m[f]=m[f][:7]+'A'
      if gap:
       for f in range(start+hold+gap,start+hold+gap+hold2):m[f]=m[f][:7]+'A'
      trials.append(dict(id=f'shape-j{start}-h{hold}-g{gap}-h{hold2}-{mode}',edits=compress(m)))
 assert len(trials)==2550 and part in [0,1,2,3]
 return dict(branch_frame=12160,end_frame=12280,trials=[dict(id='noop',edits=[])]+trials[part*640:(part+1)*640])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(generate(a.part),indent=2)+'\n')
 print(len(generate(a.part)['trials']),'entries')
