#!/usr/bin/env python3
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
branch,end=18500,18850;trials=[{'id':'noop','edits':[]}]
for delay in range(0,33,2):
 for hold in [32,48]:
  for turn in [0,8,16,24]:
   start=branch+1+delay;edits=[]
   if delay:edits.append({'frame':branch+1,'length':delay,'buttons':'.L....B.'})
   if turn:edits.append({'frame':start,'length':turn,'buttons':'.L....BA'})
   edits.extend([{'frame':start+turn,'length':hold-turn,'buttons':'R.....BA'},{'frame':start+hold,'length':end-start-hold+1,'buttons':'........'}])
   trials.append({'id':f'ground-d{delay:02d}-h{hold}-t{turn:02d}','edits':edits})
with a.out.open('x') as f:json.dump(dict(branch_frame=branch,end_frame=end,trials=trials),f,indent=2);f.write('\n')
print(len(trials))
