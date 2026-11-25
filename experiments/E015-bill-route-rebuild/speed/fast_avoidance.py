#!/usr/bin/env python3
"""Use the independently verified two-frame-earlier landing to preserve speed."""
import argparse,json,hashlib
from pathlib import Path
from generate import ROOT,compress
HERE=Path(__file__).resolve().parent
SEED=HERE/'candidates/early-chain-landing.fm2'
SHA='11bde5b614140adc3698080485466323f65dc3cfef50a3b4c5680bbacd6d6605'
def generate(part):
 base=[s.split('|')[2] for s in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if s.startswith('|')]
 raw=SEED.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')];trials=[]
 for first in [12100,12101]:
  for hold in range(6,14):
   for button,mask in [('a','.......A'),('ra','R......A'),('rba','R.....BA')]:
    for second in range(12140,12148):
     for secondhold in [4,8,9,12]:
      m={f:pads[f-1] for f in range(12031,12165)}
      for f in range(12102,12115):m[f]=m[f][:7]+'.'
      for f in range(12145,12149):m[f]=m[f][:7]+'.'
      for f in range(first,first+hold):m[f]=mask
      for f in range(second,second+secondhold):m[f]=m[f][:7]+'A'
      trials.append(dict(id=f'j{first}-h{hold}-{button}-s{second}-n{secondhold}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==1536 and part in [0,1]
 return dict(branch_frame=12030,end_frame=12280,trials=[dict(id='noop',edits=[])]+trials[part*768:(part+1)*768])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
