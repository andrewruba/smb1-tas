#!/usr/bin/env python3
"""Rebuild the paratroopa jump after four actual delayed-shot setups."""
import argparse,json
from pathlib import Path
from ledge_wait import ROOT,REF,compress,pads
SOURCES=['ledge-s12230-b10-w8','ledge-s12230-b10-w12','ledge-s12230-b12-w8','ledge-s12230-b10-w20']
def generate():
 ref=pads(REF);trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:ref[f-1]for f in range(12031,12441)}))]
 for i,name in enumerate(SOURCES):
  p=pads(ROOT/'local/experiments/E016/sync-ledge-001/candidates'/f'{name}.fm2')
  for jump in range(12290,12315):
   for hold in [8,12,16,20,24,28,32,36]:
    m={f:p[f-1]for f in range(12031,12290)}
    m.update({f:'R.....B.'for f in range(12290,12441)})
    for f in range(jump,jump+hold):m[f]='R.....BA'
    trials.append(dict(id=f'contact-s{i}-j{jump}-h{hold}',edits=compress(m)))
 assert len(trials)==802
 return dict(branch_frame=12030,end_frame=12440,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
