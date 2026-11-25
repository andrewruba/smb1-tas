#!/usr/bin/env python3
"""Use the observed temporary wall-ground state to regain the column top."""
import argparse,json
from pathlib import Path
from ledge_wait import ROOT,REF,compress,pads

def generate():
 ref=pads(REF);p=pads(ROOT/'experiments/E016-bill-synchronization/synchronized-ending/candidates/delayed-shot-wall-foot.fm2');trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:ref[f-1]for f in range(12031,12481)}))]
 for hold in range(1,33):
  m={f:p[f-1]for f in range(12031,12345)};m.update({f:'R.....B.'for f in range(12345,12481)})
  for f in range(12345,12345+hold):m[f]='R.....BA'
  trials.append(dict(id=f'wall-h{hold}',edits=compress(m)))
 return dict(branch_frame=12030,end_frame=12480,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
