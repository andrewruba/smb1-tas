#!/usr/bin/env python3
"""Target the second paratroopa with altered first-hop geometry and braking."""
import argparse,hashlib,json
from pathlib import Path
from generate import BASE,SHA,compress

def generate(part):
 raw=BASE.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pads=[l.split('|')[2] for l in raw.decode().splitlines() if l.startswith('|')]
 trials=[]
 for jump in range(12035,12044,2):
  for hold in [1,4,8,12]:
   for brake in [12050,12054,12058,12062,12066]:
    for release in range(12080,12113,4):
     for after in ['rb','n']:
      m={f:pads[f-1][:7]+'.' for f in range(12030,12151)}
      for f in range(brake,release):m[f]='.L....B.'
      for f in range(release,12151):m[f]='R.....B.' if after=='rb' else '........'
      for f in range(jump,jump+hold):m[f]=m[f][:7]+'A'
      trials.append(dict(id=f'second-j{jump}-h{hold}-b{brake}-r{release}-{after}',edits=compress(m)))
 assert len(trials)==1800 and part in [0,1,2]
 return dict(branch_frame=12029,end_frame=12150,trials=[dict(id='noop',edits=[])]+trials[part*600:(part+1)*600])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(generate(a.part),indent=2)+'\n')
 print(len(generate(a.part)['trials']),'entries')
