#!/usr/bin/env python3
"""Finite E019 vine family definitions; no emulator launches."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('family',choices=['observe','approach']);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
if a.family=='observe':c={'branch_frame':6980,'end_frame':7140,'trials':[{'id':'noop','edits':[]}]}
if a.family=='approach':
 trials=[{'id':'noop','edits':[]}]
 def packed(m):
  result=[];start=min(m);last=m[start]
  for frame in range(start+1,max(m)+2):
   value=m.get(frame)
   if value!=last:result.append({'frame':start,'length':frame-start,'buttons':last});start=frame;last=value
  return result
 for brake in [20,28,36,44,52]:
  for jump in range(7072,7145,4):
   for hold in [8,24]:
    for direction in ['L','R']:
     masks={f:('.L......' if f<7040+brake else '........') for f in range(7040,7191)}
     for f in range(jump,jump+hold):masks[f]=('.L.....A' if direction=='L' else 'R......A')
     trials.append({'id':f'approach-b{brake}-j{jump}-h{hold}-{direction}','edits':packed(masks)})
 c={'branch_frame':7039,'end_frame':7190,'trials':trials}
a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(c,indent=2)+'\n');print(len(c['trials']))
