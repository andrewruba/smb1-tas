#!/usr/bin/env python3
"""Generate committed bounded controller families for the 3-1 vine."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('family',choices=['approach']);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
branch,end=18104,18500
trials=[dict(id='noop',edits=[])]
for delay in [0,8,16,24]:
 for hold in [16,24,32,40,48]:
  start=branch+1+delay;edits=[]
  if delay:edits.append(dict(frame=branch+1,length=delay,buttons='R.....B.'))
  edits.append(dict(frame=start,length=hold,buttons='.L....B.'))
  edits.append(dict(frame=start+hold,length=end-start-hold+1,buttons='........'))
  trials.append(dict(id=f'approach-d{delay:02d}-h{hold:02d}',edits=edits))
a.out.parent.mkdir(parents=True,exist_ok=True)
with a.out.open('x') as f:json.dump(dict(branch_frame=branch,end_frame=end,trials=trials),f,indent=2);f.write('\n')
print(len(trials),'explicit entries')
