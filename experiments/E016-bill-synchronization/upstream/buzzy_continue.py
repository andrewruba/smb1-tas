#!/usr/bin/env python3
"""Retake a fresh jump after the double Buzzy skip."""
import argparse,json,hashlib
from pathlib import Path
from generate import MOVIE,compress
HERE=Path(__file__).resolve().parent
SEEDS=[('base','buzzy-skip-base.fm2'),('upstream','buzzy-skip-upstream.fm2')]
def generate():
 base=[s.split('|')[2] for s in MOVIE.read_text().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for name,file in SEEDS:
  pads=[s.split('|')[2] for s in (HERE/'candidates'/file).read_text().splitlines() if s.startswith('|')]
  for jump in range(11780,11786):
   for hold in range(12,27,2):
    m={f:pads[f-1] for f in range(11541,12281)}
    for f in range(11777,11799):m[f]=m[f][:7]+'.'
    for f in range(11752,11843):m[f]='R.....B'+m[f][7]
    for f in range(jump,jump+hold):m[f]=m[f][:7]+'A'
    trials.append(dict(id=f'{name}-j{jump}-h{hold}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==97
 return dict(branch_frame=11540,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
