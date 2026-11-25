#!/usr/bin/env python3
"""Park explicitly on the taller column before matching the delayed Bill."""
import argparse,json
from pathlib import Path
from ledge_wait import ROOT,REF,compress,pads
SOURCES=[('fast-direct',12393),('low-speed-top',12395)]
def generate():
 ref=pads(REF);trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:ref[f-1]for f in range(12031,12451)}))]
 for label,land in SOURCES:
  p=pads(ROOT/f'experiments/E016-bill-synchronization/synchronized-ending/candidates/{label}.fm2')
  for lr in [0,1]:
   for brake in [0,4,8,12,16,20,24,28,32]:
    m={f:p[f-1]for f in range(12031,land+1)}
    m.update({f:'........'for f in range(land+1,12451)})
    if lr:m[land+1]='RL......'
    for f in range(land+1+lr,land+1+lr+brake):m[f]='.L......'
    trials.append(dict(id=f'park-{label}-lr{lr}-b{brake}',edits=compress(m)))
 assert len(trials)==38
 return dict(branch_frame=12030,end_frame=12450,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
