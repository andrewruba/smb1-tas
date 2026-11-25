#!/usr/bin/env python3
"""Finite early-jump changes before the final cannon load; shared harness unchanged."""
import argparse, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SHA='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
def compress(masks):
 out=[]
 for f,b in sorted(masks.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def generate(horizon, family="late-jumps"):
 movie=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2';raw=movie.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
 trials=[dict(id='noop',edits=[])]
 events = ([(11981,22,(1,4,8,13,22,30)),(12039,1,(1,2,4,8,16,24)),(12102,13,(1,4,8,13,20,28))] if family=='late-jumps' else [(11777,22,range(1,31)),(11852,21,range(1,31)),(11885,1,range(1,31)),(11917,18,range(1,31))])
 for original,oldhold,holds in events:
  for offset in (range(-8,9) if family=='late-jumps' else range(-2,3)):
   for hold in holds:
    start=original+offset
    masks={f:pads[f-1] for f in range(min(original,start),max(original+oldhold,start+hold))}
    for f in range(original,original+oldhold):masks[f]=masks[f][:7]+'.'
    for f in range(start,start+hold):masks[f]=masks[f][:7]+'A'
    trials.append(dict(id=f'j{original}-d{offset:+d}-h{hold}'.replace('+','p').replace('-d-','-dm'),edits=compress(masks)))
 if horizon=='bill':
  target={'0x075f':7,'0x075c':1,'0x000f':1,'0x0016':51,'0x001e':0,'0x006e':11,'0x0087':240,'0x00cf':184};end=12260
 else:
  target={'0x075f':7,'0x075c':2,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':33,'0x0751':8};end=13250
 return dict(branch_frame=11950 if family=="late-jumps" else 11750,end_frame=end,target=target,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--family',choices=['late-jumps','earlier-history'],default='late-jumps');p.add_argument('--horizon',choices=['bill','level'],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();config=generate(a.horizon,a.family);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(config,indent=2)+'\n')
 print(len(config['trials']),'trials')
