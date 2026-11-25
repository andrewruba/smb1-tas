#!/usr/bin/env python3
"""Delay the column-top departure independently to meet the50-frame-later Bill."""
import argparse,json
from pathlib import Path
from slot0_continue import ROOT,REF,TARGET,pads
from generate import compress

def generate():
 ref=pads(REF);p=pads(ROOT/'experiments/E015-bill-route-rebuild/double-stomp/candidates/slot0-column-top.fm2');trials=[dict(id='noop',edits=[]),dict(id='r000',edits=compress({f:ref[f-1]for f in range(12031,13401)}))]
 for pause in range(18,37):
  for label,mask,length in [('n','........',0),('l2','.L......',2),('l4','.L......',4),('l6','.L......',6),('lr1','RL......',1)]:
   for hold in [1,3,5,7]:
    shift=25+pause;m={f:p[f-1]for f in range(12031,12422)}
    m.update({f:'........'for f in range(12422,12422+pause)})
    for f in range(12422,12422+length):m[f]=mask
    for f in range(12422+pause,13401):m[f]=ref[f-shift-1]
    for f in range(12417+shift,12417+shift+7):m[f]=m[f][:7]+('A'if f<12417+shift+hold else'.')
    trials.append(dict(id=f'wait{pause}-{label}-h{hold}',edits=compress(m)))
 assert len(trials)==382
 return dict(branch_frame=12030,end_frame=13400,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
