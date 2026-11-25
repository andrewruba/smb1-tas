#!/usr/bin/env python3
"""Refine the pipe-top brake and stair-base landing after successful para0 stomps."""
import argparse,json
from pathlib import Path
from slot0_continue import ROOT,REF,SEED,TARGET,pads
from generate import compress

def generate():
 ref=pads(REF);trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:ref[f-1]for f in range(12031,13401)}))]
 for jump,hold in [(12258,32),(12261,28),(12265,24),(12270,20)]:
  for shift in range(20,32):
   for tap in [0,12296,12297,12298]:
    for label,coast in [('rb','R.....B.'),('n','........')]:
     m={f:'R.....B.'for f in range(12254,jump)}
     for f in range(jump,jump+hold):m[f]='R.....BA'
     for f in range(jump+hold,12288+shift):m[f]=coast
     if tap:m[tap]='.L......'
     for f in range(12288+shift,13401):m[f]=ref[f-shift-1]
     trials.append(dict(id=f'land-j{jump}-h{hold}-t{shift}-l{tap}-{label}',edits=compress(m)))
 assert len(trials)==386
 return dict(branch_frame=12030,end_frame=13400,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
