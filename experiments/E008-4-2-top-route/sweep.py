#!/usr/bin/env python3
"""Bounded final-pipe controls on the reconstructed top route, shared harness untouched."""
import argparse,json
from pathlib import Path
from generate import ROOT,pads,compress
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--arm',choices=['pipe','retime'],required=True);a=p.parse_args()
trials=[dict(id='noop',edits=[])]
if a.arm=='pipe':
 for brake in range(7148,7155):
  for lr in range(7156,7163):
   for down in range(7162,7170):
    if lr>=down:continue
    for neutral in ['......B.','........']:
     m={f:neutral for f in range(7147,7177)}
     for f in range(brake,lr):m[f]='.L....B.'
     m[lr]='RL....B.'
     for f in range(down,down+2):m[f]='..D...B.'
     trials.append(dict(id=f'b{brake}-lr{lr}-d{down}-n{int(neutral=="........")}',edits=compress(m)))
 target={'0x075f':3,'0x075c':1,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':47,'0x0751':0}
 branch,end=7140,7300
else:
 original=pads(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2')
 for offset in range(1,9):
  m={f:original[f+offset-1] for f in range(7248-offset,8001)}
  trials.append(dict(id=f'warp-suffix-earlier{offset}',edits=compress(m)))
 target={'0x075f':7,'0x075c':0,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':48,'0x0751':0}
 branch,end=7238,8000
config=dict(branch_frame=branch,end_frame=end,target=target,trials=trials)
a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(config,indent=2)+'\n');print('trials',len(trials))
