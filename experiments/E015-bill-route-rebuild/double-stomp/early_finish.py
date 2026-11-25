#!/usr/bin/env python3
"""Repair retained early-chain slot0 reroutes and double-stomp prefixes."""
import argparse,hashlib,json
from pathlib import Path
from early_chain import ROOT,SEED,SEED_SHA
from generate import compress

def pads(path):return [s.split('|')[2]for s in path.read_text().splitlines()if s.startswith('|')]
def generate(family):
 assert hashlib.sha256(SEED.read_bytes()).hexdigest()==SEED_SHA
 trials=[]
 if family=='reroute':
  source=ROOT/'local/experiments/E015/double-early-001/candidates/f12100-h15-rb-s12145-h16.fm2';p=pads(source)
  assert hashlib.sha256(source.read_bytes()).hexdigest()=='2077dcce3d78b3d2abf0bd1ddf372306f0500f2959db6a2fcf297d5c17ecbd3e'
  for jump in range(12174,12181):
   for hold in [6,8,10,12,14,16,18,20]:
    for delay in range(4):
     m={f:p[f-1]for f in range(12099,12170)}
     m.update({f:'R.....B.'for f in range(12170,12281)})
     m[jump-delay-1]='RL......'
     for f in range(jump,jump+hold):m[f]='R.....BA'
     trials.append(dict(id=f'top-j{jump}-h{hold}-recover{delay}',edits=compress(m)))
  assert len(trials)==224
 elif family=='double':
  sources=[('fast',ROOT/'local/experiments/E015/double-early-accelerate-001/candidates/f12100-h19-s12161-n3-l.fm2'),('plain',ROOT/'local/experiments/E015/double-early-001/candidates/f12100-h19-rb-s12160-h4.fm2')]
  for label,source in sources:
   p=pads(source)
   for jump in range(12187,12200):
    for hold in [1,3,6,10,14,20]:
     for name,pre in [('l','.L......'),('lr','RL......'),('rb','R.....B.'),('n','........')]:
      m={f:p[f-1]for f in range(12099,12187)}
      m.update({f:'R.....B.'for f in range(12187,12281)})
      m[jump-1]=pre
      for f in range(jump,jump+hold):m[f]='R.....BA'
      trials.append(dict(id=f'{label}-j{jump}-h{hold}-{name}',edits=compress(m)))
  assert len(trials)==624
 else:raise ValueError(family)
 controls=[dict(id='noop',edits=[]),dict(id='r000',edits=[dict(frame=12038,length=1,buttons='.L......'),dict(frame=12039,length=1,buttons='.......A')])]
 return dict(branch_frame=12030,end_frame=12280,trials=controls+trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--family',choices=['reroute','double'],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.family);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
