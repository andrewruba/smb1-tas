#!/usr/bin/env python3
"""Pair short early G0 jumps with later repairs in two distinct cannon histories."""
import argparse,json,hashlib
from pathlib import Path
from generate import ROOT,compress
HERE=Path(__file__).resolve().parent
SEEDS=[('low','low-chain-repaired.fm2','79785252e737ed1e02c07b2b8b5b3d110ff454a9668d95c175cf106ac2ece517'),('skip','skipped-koopa2-repaired.fm2','295e40370a62d0890600acf33098c917396cd44917aa07576470968a1fe02205')]
def generate(part):
 base=[s.split('|')[2] for s in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if s.startswith('|')];trials=[]
 for name,file,digest in SEEDS:
  raw=(HERE/'candidates'/file).read_bytes();assert hashlib.sha256(raw).hexdigest()==digest
  pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
  for first in range(12127,12142):
   for hold in range(1,8):
    for second in range(12160,12171):
     m={f:pads[f-1] for f in range(12031,12248)}
     for f in range(12136,12148):m[f]=m[f][:7]+'.'
     for f in range(12168,12175):m[f]=m[f][:7]+'.'
     for f in range(first,first+hold):m[f]=m[f][:7]+'A'
     for f in range(second,second+7):m[f]=m[f][:7]+'A'
     trials.append(dict(id=f'{name}-j{first}-h{hold}-s{second}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==2310 and part in [0,1,2]
 return dict(branch_frame=12030,end_frame=12280,trials=[dict(id='noop',edits=[])]+trials[part*770:(part+1)*770])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
