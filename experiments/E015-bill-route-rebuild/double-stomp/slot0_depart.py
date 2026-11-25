#!/usr/bin/env python3
"""Restart from the stationary column top instead of inheriting speed-specific braking."""
import argparse,json
from pathlib import Path
from slot0_continue import ROOT,REF,TARGET,pads
from generate import compress

def generate():
 ref=pads(REF);p=pads(ROOT/'experiments/E015-bill-route-rebuild/double-stomp/candidates/slot0-column-top.fm2');trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:ref[f-1]for f in range(12031,13401)}))]
 for pause in range(8,33,2):
  for run in range(16,29,2):
   for brake in [0,2,4,6]:
    jump=12422+pause+run;shift=jump-12417;m={f:p[f-1]for f in range(12031,12422)}
    m.update({f:'........'for f in range(12422,12422+pause)})
    m.update({f:'R.....B.'for f in range(12422+pause,jump)})
    m.update({f:'.L......'for f in range(jump-brake,jump)})
    for f in range(jump,13401):m[f]=ref[f-shift-1]
    trials.append(dict(id=f'depart-p{pause}-r{run}-b{brake}',edits=compress(m)))
 assert len(trials)==366
 return dict(branch_frame=12030,end_frame=13400,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
