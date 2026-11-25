#!/usr/bin/env python3
"""Retain the lower-gravity launch and extend its jump to recover the gap."""
import argparse,json
from pathlib import Path
from generate import compress
CASES=[(12096,9,12105),(12094,9,12103),(12093,10,12103),(12095,9,12104)]
def generate():
 trials=[dict(id='noop',edits=[])]
 for brake,duration,jump in CASES:
  for hold in list(range(25,46,2))+[64]:
   m={f:'R.....B.' for f in range(12091,12281)}
   for f in range(brake,brake+duration):m[f]='.L......'
   for f in range(jump,jump+hold):m[f]=m[f][:7]+'A'
   trials.append(dict(id=f'b{brake}-n{duration}-j{jump}-h{hold}',edits=compress(m)))
 assert len(trials)==49
 return dict(branch_frame=12080,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
