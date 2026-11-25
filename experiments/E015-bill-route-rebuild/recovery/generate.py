#!/usr/bin/env python3
"""Rebuild the stalled cannon-contact suffix with fresh jump and steering."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SEED=ROOT/'experiments/E014-slot-release/candidates/free-slot-stalled.fm2'
SEED_SHA='a2b8df2bb5275b52db28c65cef891007390c108ee258ced2ed26c6660d9ce7a0'
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def generate(part):
 raw=SEED.read_bytes();assert hashlib.sha256(raw).hexdigest()==SEED_SHA
 trials=[]
 for start in range(12200,12213):
  for hold in range(1,25):
   for mode in ['rb','r','prel1','prel2','prelr1','prelr2']:
    m={f:('R.......' if mode=='r' else 'R.....B.') for f in range(12200,12281)}
    if mode.startswith('pre'):
     duration=int(mode[-1]);mask='RL....B.' if mode.startswith('prelr') else '.L....B.'
     for f in range(max(12200,start-duration),start):m[f]=mask
    for f in range(start,start+hold):m[f]=m[f][:7]+'A'
    trials.append(dict(id=f'ledge-j{start}-h{hold}-{mode}',edits=compress(m)))
 assert len(trials)==1872 and part in [0,1,2]
 return dict(branch_frame=12199,end_frame=12280,trials=[dict(id='noop',edits=[])]+trials[part*624:(part+1)*624])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(generate(a.part),indent=2)+'\n')
 print(len(generate(a.part)['trials']),'entries')
