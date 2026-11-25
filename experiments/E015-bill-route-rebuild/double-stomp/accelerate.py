#!/usr/bin/env python3
"""Recover the new double-stomp path with a backward-facing hop, before later repair."""
import argparse,json
from pathlib import Path
from generate import ROOT,SHA,compress
import hashlib

def generate(part):
 raw=(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')];trials=[]
 for first,hold in [(12102,17),(12102,18),(12103,16)]:
  for second in range(12158,12165):
   for secondhold in range(1,7):
    for name,pre in [('l','.L......'),('lr','RL......'),('lrb','RL....B.'),('n','........')]:
     m={f:'R.....B.' for f in range(12101,12191)}
     for f in range(first,first+hold):m[f]='R.....BA'
     m[second-1]=pre
     for f in range(second,second+secondhold):m[f]='R.....BA'
     trials.append(dict(id=f'first{first}-h{hold}-s{second}-n{secondhold}-{name}',edits=compress(m)))
 assert len(trials)==504 and part==0
 return dict(branch_frame=12090,end_frame=12190,trials=[dict(id='noop',edits=[])]+trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(0);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
