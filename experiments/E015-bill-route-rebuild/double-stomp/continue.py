#!/usr/bin/env python3
"""Third staircase hop after retained double-stomp and acceleration states."""
import argparse,json
from pathlib import Path
from generate import ROOT,compress
SEEDS=[('fast',ROOT/'local/experiments/E015/double-accelerate-001/candidates/first12102-h17-s12159-n4-l.fm2'),('lr',ROOT/'local/experiments/E015/double-accelerate-001/candidates/first12102-h17-s12160-n3-lr.fm2'),('plain',ROOT/'local/experiments/E015/double-001/candidates/f12102-h17-rb-s12160-h4.fm2')]
def generate():
 trials=[dict(id='noop',edits=[])]
 for name,path in SEEDS:
  pads=[s.split('|')[2] for s in path.read_text().splitlines() if s.startswith('|')]
  for jump in range(12190,12201):
   for hold in [1,3,6,10,14,20]:
    for prelabel,pre in [('l','.L......'),('lr','RL......'),('rb','R.....B.'),('n','........')]:
     m={f:pads[f-1] for f in range(12101,12190)}
     for f in range(12190,12281):m[f]='R.....B.'
     m[jump-1]=pre
     for f in range(jump,jump+hold):m[f]='R.....BA'
     trials.append(dict(id=f'{name}-j{jump}-h{hold}-{prelabel}',edits=compress(m)))
 assert len(trials)==793
 return dict(branch_frame=12090,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
