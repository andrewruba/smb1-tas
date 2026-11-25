#!/usr/bin/env python3
"""Compose recovered column-top states with a direct jump past the old walljump climb."""
import argparse,json
from pathlib import Path
from ledge_wait import ROOT,REF,compress,pads

def generate():
 ref=pads(REF);trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:ref[f-1]for f in range(12031,12561)}))]
 for first in [1,4,8,11,12]:
  p=pads(ROOT/f'local/experiments/E016/sync-wall-001/candidates/wall-h{first}.fm2')
  for jump in range(12365,12381):
   for hold in [8,16,24,32,40]:
    m={f:p[f-1]for f in range(12031,12378)}
    m.update({f:'R.....B.'for f in range(12378,12561)})
    for f in range(jump,jump+hold):m[f]='R.....BA'
    trials.append(dict(id=f'direct-f{first}-j{jump}-h{hold}',edits=compress(m)))
 assert len(trials)==402
 return dict(branch_frame=12030,end_frame=12560,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
