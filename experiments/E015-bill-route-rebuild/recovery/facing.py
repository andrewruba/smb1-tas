#!/usr/bin/env python3
"""Prepare facing before the cannon-approach jump, then rebuild late running."""
import argparse,hashlib,json
from pathlib import Path
from generate import SEED,SEED_SHA,compress
MODES={'n':'........','b':'......B.','r':'R.......','rb':'R.....B.','l':'.L......','lb':'.L....B.','lr':'RL......','lrb':'RL....B.'}
def generate(part):
 raw=SEED.read_bytes();assert hashlib.sha256(raw).hexdigest()==SEED_SHA
 pads=[r.split('|')[2] for r in raw.decode().splitlines() if r.startswith('|')]
 trials=[]
 shapes=[(12168,h,late) for h in [6,7,8] for late in ['rb12200','rb12204','r12203']]+[(s,h,late) for s in [12167,12169] for h in [6,7] for late in ['rb12200','r12203']]
 for start,hold,late in shapes:
  for n1,b1 in MODES.items():
   for n2,b2 in MODES.items():
    m={f:pads[f-1][:7]+'.' for f in range(12161,12281)}
    m[12166]=b1;m[12167]=b2
    for f in range(12204 if late=='rb12204' else 12200,12281):m[f]='R.....B.'
    if late=='r12203':m[12203]='R.......'
    for f in range(start,start+hold):m[f]=m[f][:7]+'A'
    trials.append(dict(id=f'face-j{start}-h{hold}-{n1}-{n2}-{late}',edits=compress(m)))
 assert len(trials)==1088 and part in [0,1]
 return dict(branch_frame=12160,end_frame=12280,trials=[dict(id='noop',edits=[])]+trials[part*544:(part+1)*544])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(generate(a.part),indent=2)+'\n')
 print(len(generate(a.part)['trials']),'entries')
