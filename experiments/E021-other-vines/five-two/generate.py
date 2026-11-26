#!/usr/bin/env python3
"""Bounded controller families for the 5-2 vine."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('family',choices=['step','vine','vine-fine','attach','corner']);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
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
if a.family in ('vine','vine-fine'):
 branch,end=35478,35900
 trials=[{'id':'noop','edits':[]}]
 for delay in (range(0,21,2) if a.family=='vine' else range(20,33)):
  for hold in ([8,16,24] if a.family=='vine' else [12,24,40]):
   for name,jump in ([('r','R.....BA'),('lr','RL....BA'),('n','......BA')] if a.family=='vine' else [('r','R.....BA')]):
    start=branch+1+delay;edits=[]
    if delay:edits.append({'frame':branch+1,'length':delay,'buttons':'R.....B.'})
    edits.extend([{'frame':start,'length':hold,'buttons':jump},
                  {'frame':start+hold,'length':end-start-hold+1,'buttons':'........'}])
    trials.append({'id':f'vine-d{delay:02d}-h{hold}-{name}','edits':edits})
 c={'branch_frame':branch,'end_frame':end,'trials':trials}
if a.family=='attach':
 branch,end=35600,36000
 trials=[{'id':'noop','edits':[]}]
 for delay in range(0,17,2):
  for hold in [8,16,24,40]:
   for name,jump in [('n','.......A'),('r','R......A'),('lr','RL.....A')]:
    start=branch+1+delay;edits=[]
    if delay:edits.append({'frame':branch+1,'length':delay,'buttons':'R.....B.'})
    edits.extend([{'frame':start,'length':hold,'buttons':jump},{'frame':start+hold,'length':end-start-hold+1,'buttons':'........'}])
    trials.append({'id':f'attach-d{delay:02d}-h{hold}-{name}','edits':edits})
 c={'branch_frame':branch,'end_frame':end,'trials':trials}
if a.family=='corner':
 branch,end=35600,36000;trials=[{'id':'noop','edits':[]}]
 for delay in [4,8,12,16,20]:
  for turn in [0,4,8,12,16]:
   for hold in [24,40]:
    start=branch+1+delay
    edits=[{'frame':branch+1,'length':delay,'buttons':'.L....B.'}]
    if turn:edits.append({'frame':start,'length':turn,'buttons':'.L.....A'})
    edits.extend([{'frame':start+turn,'length':hold-turn,'buttons':'R......A'},{'frame':start+hold,'length':end-start-hold+1,'buttons':'........'}])
    trials.append({'id':f'corner-d{delay:02d}-t{turn:02d}-h{hold}','edits':edits})
 c={'branch_frame':branch,'end_frame':end,'trials':trials}
a.out.parent.mkdir(parents=True,exist_ok=True)
with a.out.open('x') as f:json.dump(c,f,indent=2);f.write('\n')
print(len(trials))
