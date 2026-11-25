#!/usr/bin/env python3
"""Finite rescue grid for E010's early-left seed; no shared harness changes."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SEED=ROOT/'experiments/E010-cannon-history/candidates/early-bill-left.fm2'
SEED_SHA='fa53280f240339c0a4e6663d490bf10a0707ea7837374089ee58ba89244c658c'
def compress(masks):
 out=[]
 for frame,buttons in sorted(masks.items()):
  if out and out[-1]['buttons']==buttons and out[-1]['frame']+out[-1]['length']==frame:out[-1]['length']+=1
  else:out.append(dict(frame=frame,length=1,buttons=buttons))
 return out
def generate():
 raw=SEED.read_bytes();assert hashlib.sha256(raw).hexdigest()==SEED_SHA
 pads=[line.split('|')[2] for line in raw.decode().splitlines() if line.startswith('|')]
 trials=[dict(id='noop',edits=[])]
 for steer in [12121,12135,12149,12153,12160,12165]:
  for mask in ['R.......','R.....B.']:
   for jump in range(12166,12179):
    for hold in [8,16,24]:
     m={f:pads[f-1] for f in range(12121,12248)}
     for f in list(range(12145,12149))+list(range(12168,12175)):m[f]=m[f][:7]+'.'
     for f in range(steer,12248):m[f]=mask[:7]+m[f][7]
     for f in range(jump,jump+hold):m[f]=m[f][:7]+'A'
     trials.append(dict(id=f's{steer}-{("rb" if mask[6]=="B" else "r")}-j{jump}-h{hold}',edits=compress(m)))
 return dict(branch_frame=12120,end_frame=12400,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit trials')
