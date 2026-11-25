#!/usr/bin/env python3
"""Coupled double-Goomba contact grid, defined before execution."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SHA='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def generate(part):
 raw=(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
 trials=[]
 for first in [12102,12103]:
  for hold in range(16,25):
   for mode in ['original','rb']:
    for second in range(12144,12173,2):
     for secondhold in [4,8,12,20]:
      m={f:pads[f-1] for f in range(12101,12248)}
      for start,length in [(12102,13),(12145,4),(12168,7)]:
       for f in range(start,start+length):m[f]=m[f][:7]+'.'
      for start,length in [(first,hold),(second,secondhold)]:
       for f in range(start,start+length):m[f]=m[f][:7]+'A'
      if mode=='rb':
       for f in range(12101,12248):m[f]='R.....B'+m[f][7]
      trials.append(dict(id=f'f{first}-h{hold}-{mode}-s{second}-h{secondhold}',edits=compress(m)))
 assert len(trials)==2160 and 0<=part<3
 return dict(branch_frame=12090,end_frame=12280,trials=[dict(id='noop',edits=[])]+trials[part*720:(part+1)*720])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
