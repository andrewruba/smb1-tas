#!/usr/bin/env python3
"""Compose the two-frame-earlier chain landing with rebuilt Goomba jumps."""
import argparse,hashlib,json
from pathlib import Path
from generate import ROOT,compress
SEED=ROOT/'experiments/E015-bill-route-rebuild/speed/candidates/early-chain-landing.fm2'
SEED_SHA='11bde5b614140adc3698080485466323f65dc3cfef50a3b4c5680bbacd6d6605'
def generate(part):
 raw=SEED.read_bytes();assert hashlib.sha256(raw).hexdigest()==SEED_SHA
 pads=[s.split('|')[2]for s in raw.decode().splitlines()if s.startswith('|')];trials=[]
 for first in [12100,12101]:
  for hold in range(14,23):
   for mode in ['original','rb']:
    for second in range(12143,12163):
     for secondhold in [1,4,8,16]:
      m={f:pads[f-1]for f in range(12099,12248)}
      for start,length in [(12102,13),(12145,4),(12168,7)]:
       for f in range(start,start+length):m[f]=m[f][:7]+'.'
      if mode=='rb':
       for f in m:m[f]='R.....B'+m[f][7]
      for start,length in [(first,hold),(second,secondhold)]:
       for f in range(start,start+length):m[f]=m[f][:7]+'A'
      trials.append(dict(id=f'f{first}-h{hold}-{mode}-s{second}-h{secondhold}',edits=compress(m)))
 assert len(trials)==2880 and part in [0,1,2]
 controls=[dict(id='noop',edits=[]),dict(id='r000',edits=[dict(frame=12038,length=1,buttons='.L......'),dict(frame=12039,length=1,buttons='.......A')])]
 return dict(branch_frame=12030,end_frame=12280,trials=controls+trials[part*960:(part+1)*960])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
