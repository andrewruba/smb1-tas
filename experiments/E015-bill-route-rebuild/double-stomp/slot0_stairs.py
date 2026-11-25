#!/usr/bin/env python3
"""Repair the first staircase hop after the real slot0 route reaches its tiny base."""
import argparse,json
from pathlib import Path
from slot0_continue import ROOT,REF,SEED,TARGET,pads
from generate import compress

def generate():
 ref=pads(REF);trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:ref[f-1]for f in range(12031,13401)}))]
 for tap in [12297,12298]:
  source=ROOT/f'local/experiments/E015/double-slot0-landing-001/candidates/land-j12258-h32-t25-l{tap}-n.fm2';p=pads(source)
  for hold in range(4,11):
   for shift in range(24,31):
    for mode in ['original','r','rb']:
     m={f:p[f-1]for f in range(12031,12343)}
     for f in range(12343,12340+shift):
      mask=p[f-1]if mode=='original'else('R.......'if mode=='r'else'R.....B.')
      m[f]=mask[:7]+('A'if f<12343+hold else'.')
     for f in range(12340+shift,13401):m[f]=ref[f-shift-1]
     trials.append(dict(id=f'stair-l{tap}-h{hold}-t{shift}-{mode}',edits=compress(m)))
 assert len(trials)==296
 return dict(branch_frame=12030,end_frame=13400,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
