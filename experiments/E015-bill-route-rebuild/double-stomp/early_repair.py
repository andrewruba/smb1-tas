#!/usr/bin/env python3
"""Repair the newly retained early-chain double-stomp and top-stair states."""
import argparse,json,hashlib
from pathlib import Path
from early_chain import ROOT,SEED,SEED_SHA
from generate import compress

def generate(family):
 assert hashlib.sha256(SEED.read_bytes()).hexdigest()==SEED_SHA
 trials=[]
 if family=='accelerate':
  for first,hold in [(12100,19),(12100,20),(12101,18)]:
   for second in range(12157,12164):
    for secondhold in range(1,7):
     for name,pre in [('l','.L......'),('lr','RL......'),('lrb','RL....B.'),('n','........')]:
      m={f:'R.....B.'for f in range(12099,12191)}
      for f in range(first,first+hold):m[f]='R.....BA'
      m[second-1]=pre
      for f in range(second,second+secondhold):m[f]='R.....BA'
      trials.append(dict(id=f'f{first}-h{hold}-s{second}-n{secondhold}-{name}',edits=compress(m)))
  assert len(trials)==504;end=12190
 elif family=='top':
  source=ROOT/'local/experiments/E015/double-early-001/candidates/f12100-h15-rb-s12145-h16.fm2'
  pads=[s.split('|')[2]for s in source.read_text().splitlines()if s.startswith('|')]
  for jump in range(12171,12180):
   for hold in range(1,21):
    for name,pre in [('l','.L......'),('lr','RL......'),('rb','R.....B.'),('n','........')]:
     m={f:pads[f-1]for f in range(12099,12170)}
     for f in range(12170,12281):m[f]='R.....B.'
     m[jump-1]=pre
     for f in range(jump,jump+hold):m[f]='R.....BA'
     trials.append(dict(id=f'top-j{jump}-h{hold}-{name}',edits=compress(m)))
  assert len(trials)==720;end=12280
 else:raise ValueError(family)
 controls=[dict(id='noop',edits=[]),dict(id='r000',edits=[dict(frame=12038,length=1,buttons='.L......'),dict(frame=12039,length=1,buttons='.......A')])]
 return dict(branch_frame=12030,end_frame=end,trials=controls+trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--family',choices=['accelerate','top'],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.family);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
