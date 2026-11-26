#!/usr/bin/env python3
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
branch,end=18564,18900;trials=[{'id':'noop','edits':[]}]
for delay in [0,4,8,12]:
 for hold in [8,16,24,40]:
  for name,jump in [('n','.......A'),('l','.L.....A'),('r','R......A'),('lr','RL.....A')]:
   start=branch+1+delay;edits=[]
   if delay:edits.append({'frame':branch+1,'length':delay,'buttons':'........'})
   edits.extend([{'frame':start,'length':hold,'buttons':jump},{'frame':start+hold,'length':end-start-hold+1,'buttons':'........'}])
   trials.append({'id':f'attach-d{delay:02d}-h{hold}-{name}','edits':edits})
with a.out.open('x') as f:json.dump(dict(branch_frame=branch,end_frame=end,trials=trials),f,indent=2);f.write('\n')
print(len(trials))
