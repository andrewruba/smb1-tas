#!/usr/bin/env python3
"""Rebuild the paratroopa jump and delayed baseline tail after real slot0 allocation."""
import argparse,hashlib,json
from pathlib import Path
from generate import ROOT,compress
SEED=ROOT/'experiments/E015-bill-route-rebuild/double-stomp/candidates/early-chain-paratroopa-slot0.fm2'
REF=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2'
TARGET={'0x075f':7,'0x075c':2,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':33,'0x0751':8}
def pads(p):return [s.split('|')[2]for s in p.read_text().splitlines()if s.startswith('|')]
def generate():
 assert hashlib.sha256(SEED.read_bytes()).hexdigest()=='b84eeb69558684ba6458592afd97a6f677076a259c183b383396881bef2a66f9'
 ref=pads(REF);trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:ref[f-1]for f in range(12031,13401)}))]
 for jump in range(12258,12276):
  for hold in [8,12,16,20,24,28,32]:
   for shift in [21,25,29,50]:
    m={f:'R.....B.'for f in range(12254,12288+shift)}
    for f in range(jump,jump+hold):m[f]='R.....BA'
    for f in range(12288+shift,13401):m[f]=ref[f-shift-1]
    trials.append(dict(id=f'contact-j{jump}-h{hold}-tail{shift}',edits=compress(m)))
 assert len(trials)==506
 return dict(branch_frame=12030,end_frame=13400,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
