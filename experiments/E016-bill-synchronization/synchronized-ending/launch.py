#!/usr/bin/env python3
"""Synchronize a fresh final launch with the actual12290 Bill and clock335."""
import argparse,json
from pathlib import Path
from ledge_wait import ROOT,REF,compress,pads
TARGET={'0x075f':7,'0x075c':2,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':33,'0x0751':8}
def generate():
 ref=pads(REF);trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:ref[f-1]for f in range(12031,13431)}))]
 for label in ['parked-fast','parked-low']:
  p=pads(ROOT/f'experiments/E016-bill-synchronization/synchronized-ending/candidates/{label}.fm2')
  for start in range(12445,12457):
   for run in range(28,37):
    for brake in range(4):
     jump=start+run;shift=jump-12417;m={f:p[f-1]for f in range(12031,12445)}
     m.update({f:'........'for f in range(12445,start)})
     m.update({f:'R.....B.'for f in range(start,jump)})
     m.update({f:'.L......'for f in range(jump-brake,jump)})
     for f in range(jump,13431):m[f]=ref[f-shift-1]
     trials.append(dict(id=f'launch-{label}-s{start}-r{run}-b{brake}',edits=compress(m)))
 assert len(trials)==866
 return dict(branch_frame=12030,end_frame=13430,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
