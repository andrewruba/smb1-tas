#!/usr/bin/env python3
"""Intercept the delayed Bill while rising from the pole base, then time flag entry."""
import argparse,json
from pathlib import Path
from slot0_continue import ROOT,REF,TARGET,pads
from generate import compress

def generate():
 ref=pads(REF);p=pads(ROOT/'experiments/E015-bill-route-rebuild/double-stomp/candidates/slot0-column-top.fm2');trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:ref[f-1]for f in range(12031,13401)}))]
 for jump in range(12520,12526):
  for hold in range(1,9):
   for release in range(12530,12546):
    m={f:p[f-1]for f in range(12031,12501)}
    for f in range(12501,13401):m[f]='R.....B.'if f>=release else'........'
    for f in range(jump,jump+hold):m[f]=m[f][:7]+'A'
    trials.append(dict(id=f'rising-j{jump}-h{hold}-r{release}',edits=compress(m)))
 assert len(trials)==770
 return dict(branch_frame=12030,end_frame=13400,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
