#!/usr/bin/env python3
"""Fifty bounded cannon-ledge waits, defined before the first E016 sync trials."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SEED=ROOT/'experiments/E015-bill-route-rebuild/double-stomp/candidates/early-chain-paratroopa-slot0.fm2'
REF=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2'
def pads(p):return [s.split('|')[2]for s in p.read_text().splitlines()if s.startswith('|')]
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out

def generate():
 assert hashlib.sha256(SEED.read_bytes()).hexdigest()=='b84eeb69558684ba6458592afd97a6f677076a259c183b383396881bef2a66f9'
 ref=pads(REF);trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:ref[f-1]for f in range(12031,12321)}))]
 for start in [12230,12231]:
  for brake in [6,8,10,12]:
   for wait in [0,4,8,12,16,20]:
    m={f:'R.....B.'for f in range(12230,12321)}
    for f in range(start,start+brake):m[f]='.L......'
    for f in range(start+brake,start+brake+wait):m[f]='........'
    trials.append(dict(id=f'ledge-s{start}-b{brake}-w{wait}',edits=compress(m)))
 assert len(trials)==50
 return dict(branch_frame=12030,end_frame=12320,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
