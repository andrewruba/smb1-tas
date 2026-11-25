#!/usr/bin/env python3
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
TARGET={'0x075f':7,'0x075c':0,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':48,'0x0751':0}
SEEDS={name:ROOT/'experiments/E008-4-2-top-route/candidates'/filename for name,filename in [('top','top-route-seven-frame-local.fm2'),('fast','faster-contact-state.fm2')]}
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def generate():
 trials=[dict(id='noop',edits=[])]
 for start in range(6817,6826):
  for n in [1,2]:
   for mode,mask in [('L','.L....B.'),('LR','RL....B.'),('N','......B.')]:
    for hold in [1,2,4,8]:
     m={f:mask for f in range(start,start+n)}
     for f in range(start+n,start+n+hold):m[f]='R.....BA'
     trials.append(dict(id=f'p{start}-n{n}-{mode}-h{hold}',edits=compress(m)))
 assert len(trials)==217
 return dict(branch_frame=6814,end_frame=8000,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
