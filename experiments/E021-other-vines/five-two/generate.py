#!/usr/bin/env python3
"""Bounded controller families for the 5-2 vine."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('family',choices=['step']);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
if a.family=='step':
 branch,end=35410,35610
 trials=[{'id':'noop','edits':[]}]
 for delay in range(0,37,4):
  for hold in [12,24,40]:
   start=branch+1+delay
   edits=[]
   if delay:edits.append({'frame':branch+1,'length':delay,'buttons':'.L....B.'})
   edits.extend([{'frame':start,'length':hold,'buttons':'.L....BA'},
                 {'frame':start+hold,'length':end-start-hold+1,'buttons':'.L....B.'}])
   trials.append({'id':f'step-d{delay:02d}-h{hold}','edits':edits})
 c={'branch_frame':branch,'end_frame':end,'trials':trials}
a.out.parent.mkdir(parents=True,exist_ok=True)
with a.out.open('x') as f:json.dump(c,f,indent=2);f.write('\n')
print(len(trials))
