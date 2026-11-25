#!/usr/bin/env python3
"""Replay the E011-derived wrong warp and repaired route through the unchanged harness."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def generate(destination):
 baseline=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2';raw=baseline.read_bytes();assert hashlib.sha256(raw).hexdigest()=='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
 def pads(raw):return [s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
 bp=pads(raw);trials=[dict(id='noop',edits=[])]
 for name in ['minus-world','repaired-selector-tie']:
  cp=pads((Path(__file__).parent/'candidates'/(name+'.fm2')).read_bytes());assert cp[:3500]==bp[:3500] and cp[4100:]==bp[4100:]
  trials.append(dict(id=name,edits=compress({f:cp[f-1] for f in range(3501,4101) if cp[f-1]!=bp[f-1]})))
 target={'0x075f':35 if destination=='minus' else 3,'0x075c':0,'0x0770':1,'0x0772':3,'0x000e':8}
 return dict(branch_frame=3500,end_frame=4100,target=target,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--destination',choices=['minus','correct'],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 with a.out.open('x') as f:f.write(json.dumps(generate(a.destination),indent=2)+'\n')
