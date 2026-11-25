#!/usr/bin/env python3
"""Coupled pre-cannon pipe hops: shorten landing, remove brake, jump again earlier."""
import argparse, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SHA='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
def compress(masks):
 out=[]
 for f,b in sorted(masks.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out

def generate(part):
 raw=(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
 trials=[]
 for h1 in [8,10,12,14,16,18]:
  for j2 in range(11950,11963,2):
   for h2 in [2,6,10,14]:
    for j3 in range(11973,11982,2):
     for mode in ['n','rb']:
      m={f:pads[f-1] for f in range(11917,12004)}
      for start,length in [(11917,18),(11962,12),(11981,22)]:
       for f in range(start,start+length):m[f]=m[f][:7]+'.'
      for start,length in [(11917,h1),(j2,h2),(j3,22)]:
       for f in range(start,start+length):m[f]=m[f][:7]+'A'
      for f in range(11959,11981):m[f]=('R.....B' if mode=='rb' else '.......')+m[f][7]
      trials.append(dict(id=f'h{h1}-j{j2}-h{h2}-k{j3}-{mode}',edits=compress(m)))
 assert len(trials)==1680 and part in [0,1]
 return dict(branch_frame=11910,end_frame=12030,trials=[dict(id='noop',edits=[])]+trials[part*840:(part+1)*840])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
