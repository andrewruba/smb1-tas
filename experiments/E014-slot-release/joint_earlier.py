#!/usr/bin/env python3
"""Joint earlier hops and Goomba-contact choice, bounded before execution."""
import argparse,hashlib,json
from pathlib import Path
from generate import compress,ROOT,SHA

def generate(part):
 raw=(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
 trials=[]
 for s1 in [-2,0,2]:
  for h1 in [0,1,2,4,8,16]:
   for s2 in range(-2,3):
    for h2 in [8,11,13,16,20]:
     for h3 in [4,9]:
      m={}
      for original,oldhold,start,hold in [(12039,1,12039+s1,h1),(12102,13,12102+s2,h2),(12145,4,12145,h3)]:
       for f in range(min(original,start),max(original+oldhold,start+hold)):m.setdefault(f,pads[f-1])
       for f in range(original,original+oldhold):m[f]=m[f][:7]+'.'
       for f in range(start,start+hold):m[f]=m[f][:7]+'A'
      trials.append(dict(id=f'joint-a{s1+2}-h{h1}-b{s2+2}-h{h2}-c{h3}',edits=compress(m)))
 assert len(trials)==900 and part in [0,1]
 return dict(branch_frame=12030,end_frame=12280,trials=[dict(id='noop',edits=[])]+trials[part*450:(part+1)*450])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
