#!/usr/bin/env python3
"""Repair the third walljump from the two prefixes that already climb to Y112."""
import argparse,json
from pathlib import Path
from slot0_continue import ROOT,REF,TARGET,pads
from generate import compress

def generate():
 ref=pads(REF);trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:ref[f-1]for f in range(12031,13401)}))]
 for previous_length in [1,2]:
  p=pads(ROOT/f'local/experiments/E015/double-slot0-wall-001/candidates/wall-l12298-h6-p12357-n{previous_length}-n.fm2')
  for hold in [5,6,7]:
   for start in range(12387,12406):
    for length in [1,2]:
     for label,mask in [('n','........'),('l','.L......'),('lr','RL......')]:
      m={f:p[f-1]for f in range(12031,13401)}
      for f in range(12387,12409):m[f]=m[f][:7]+('A'if f<12387+hold else'.')
      for f in range(start,start+length):m[f]=mask[:7]+m[f][7]
      trials.append(dict(id=f'wall3-s{previous_length}-h{hold}-p{start}-n{length}-{label}',edits=compress(m)))
 assert len(trials)==686
 return dict(branch_frame=12030,end_frame=13400,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
