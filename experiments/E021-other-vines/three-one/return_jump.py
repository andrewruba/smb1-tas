#!/usr/bin/env python3
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
branch,end=18144,18500
trials=[{'id':'noop','edits':[]}]
for delay in range(0,37,2):
 for hold in [12,24,40]:
  start=branch+1+delay;edits=[]
  if delay:edits.append({'frame':branch+1,'length':delay,'buttons':'.L....B.'})
  edits.extend([{'frame':start,'length':hold,'buttons':'.L....BA'},{'frame':start+hold,'length':end-start-hold+1,'buttons':'.L....B.'}])
  trials.append({'id':f'return-d{delay:02d}-h{hold}','edits':edits})
with a.out.open('x') as f:json.dump(dict(branch_frame=branch,end_frame=end,trials=trials),f,indent=2);f.write('\n')
print(len(trials))
