#!/usr/bin/env python3
"""Finite E014 contact grids; preserve steering unless explicitly varied."""
import argparse, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SHA='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def generate(family,part=0):
 raw=(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
 trials=[dict(id='noop',edits=[])]
 def variation(hops,steer=None):
  m={}
  for original,oldhold,start,hold in hops:
   for f in range(min(original,start),max(original+oldhold,start+hold)):m.setdefault(f,pads[f-1])
   for f in range(original,original+oldhold):m[f]=m[f][:7]+'.'
   for f in range(start,start+hold):m[f]=m[f][:7]+'A'
  if steer:
   start,hold,mask=steer
   for f in range(start,start+hold):
    old=m.get(f,pads[f-1]);m[f]=mask[:2]+old[2:6]+mask[6]+old[7]
  return compress(m)
 if family=='contact':
  for start in range(12133,12155):
   for hold in range(25):trials.append(dict(id=f'first-{start}-h{hold}',edits=variation([(12145,4,start,hold)])))
  for start in range(12160,12181,2):
   for hold in range(0,25,2):trials.append(dict(id=f'second-{start}-h{hold}',edits=variation([(12168,7,start,hold)])))
  for first in [12142,12145,12148]:
   for h1 in [0,6,9,12,16,20,26]:
    for second in range(12160,12181,4):
     for h2 in [0,3,7,13,20]:trials.append(dict(id=f'joint-{first}-h{h1}-{second}-h{h2}',edits=variation([(12145,4,first,h1),(12168,7,second,h2)])))
  assert len(trials)==1324
 elif family=='steering':
  for hold in [8,9,10,12]:
   for start in range(12140,12213,3):
    for name,mask in [('r','R.......'),('rb','R.....B.'),('lr','RL......'),('lrb','RL....B.'),('l','.L......'),('lb','.L....B.'),('b','......B.'),('n','........')]:
     for duration in [1,2,3,6]:trials.append(dict(id=f'h{hold}-p{start}-{name}-n{duration}',edits=variation([(12145,4,12145,hold)],(start,duration,mask))))
  assert len(trials)==3201
 elif family=='parser':
  for hold in [6,7,8]:
   for start in range(12200,12217):
    for name,mask in [('r','R.......'),('rb','R.....B.'),('l','.L......'),('lb','.L....B.'),('lr','RL......'),('lrb','RL....B.'),('b','......B.'),('n','........'),('d','..D.....'),('dlr','RLD.....')]:
     for duration in [1,2,3]:
      edits=variation([(12168,7,12168,hold)],(start,duration,mask))
      if name in ['d','dlr']:
       masks={f:e['buttons'] for e in edits for f in range(e['frame'],e['frame']+e['length'])}
       for f in range(start,start+duration):masks[f]=masks[f][:2]+'D'+masks[f][3:]
       edits=compress(masks)
      trials.append(dict(id=f'parser-h{hold}-p{start}-{name}-n{duration}',edits=edits))
  assert len(trials)==1531
 else:raise ValueError(family)
 width=750 if family=='contact' else 800
 chunks=(len(trials)-2)//width+1
 assert 0<=part<chunks
 trials=[trials[0]]+trials[1+part*width:1+(part+1)*width]
 return dict(branch_frame=12120,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--family',choices=['contact','steering','parser'],required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--part',type=int,default=0);a=p.parse_args();c=generate(a.family,a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
