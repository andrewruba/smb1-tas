#!/usr/bin/env python3
"""Find safe high Goomba1 clearance from the earlier chain landing."""
import argparse,json,hashlib
from pathlib import Path
from generate import ROOT,compress
from fast_avoidance import SEED,SHA
def generate():
 base=[s.split('|')[2] for s in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if s.startswith('|')]
 raw=SEED.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for hold in range(6,11):
  for second in range(12140,12144):
   for secondhold in range(1,25):
    m={f:pads[f-1] for f in range(12031,12190)}
    for f in range(12102,12115):m[f]=m[f][:7]+'.'
    for f in range(12145,12149):m[f]=m[f][:7]+'.'
    for f in range(12100,12100+hold):m[f]='.......A'
    for f in range(second,second+secondhold):m[f]=m[f][:7]+'A'
    trials.append(dict(id=f'h{hold}-s{second}-n{secondhold}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==481
 return dict(branch_frame=12030,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
