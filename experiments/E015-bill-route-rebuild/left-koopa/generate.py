#!/usr/bin/env python3
"""Retain later first-Koopa demotion while rebuilding the staircase jumps."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SEED=Path(__file__).parent/'candidates/later-koopa-demotion.fm2'
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def generate(part):
 raw=SEED.read_bytes();assert hashlib.sha256(raw).hexdigest()=='35ac542aa56dfd1160d2a0dc9435d5927bde06f15cca65d72ab9038ce1ee1173';pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')];trials=[]
 for start in [12105,12106,12107]:
  for hold in range(7,20,2):
   for second in range(12142,12161,2):
    for h2 in [4,8,12,16]:
     for mode in ['old','rb']:
      m={f:pads[f-1] for f in range(12101,12248)}
      for f in list(range(12102,12115))+list(range(12145,12149)):m[f]=m[f][:7]+'.'
      for a,h in [(start,hold),(second,h2)]:
       for f in range(a,a+h):m[f]=m[f][:7]+'A'
      if mode=='rb':
       for f in m:m[f]='R.....B'+m[f][7]
      trials.append(dict(id=f'f{start}-h{hold}-s{second}-h{h2}-{mode}',edits=compress(m)))
 assert len(trials)==1680 and part in [0,1,2]
 return dict(branch_frame=12100,end_frame=12280,trials=[dict(id='noop',edits=[])]+trials[part*560:(part+1)*560])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
