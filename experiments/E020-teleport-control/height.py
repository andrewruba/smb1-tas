#!/usr/bin/env python3
"""Finite height/normal-side-switch comparison at the alternate vine."""
import argparse
import json
from pathlib import Path

p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
trials=[{'id':'noop','edits':[]}]
for hold in range(0,129,8):
    for mask,name in [('RL......','teleport'),('R.......','normal')]:
        edits=[]
        if hold:edits.append({'frame':7895,'length':hold,'buttons':'...U....'})
        edits.append({'frame':7895+hold,'length':1,'buttons':mask})
        edits.append({'frame':7896+hold,'length':8251-7896-hold,'buttons':'........'})
        trials.append({'id':f'{name}-u{hold:03d}','edits':edits})
a.out.parent.mkdir(parents=True,exist_ok=True)
with a.out.open('x') as f:json.dump({'branch_frame':7894,'end_frame':8250,'trials':trials},f,indent=2);f.write('\n')
print(len(trials))
