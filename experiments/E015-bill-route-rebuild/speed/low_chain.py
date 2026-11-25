#!/usr/bin/env python3
"""Repair a low-floor landing12088 instead of discarding its later death."""
import argparse,json
from pathlib import Path
from generate import ROOT,compress
def generate():
 base=[s.split('|')[2] for s in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for jump in range(12089,12093):
  for hold in range(1,25):
   for button,mask in [('a','.......A'),('ra','R......A'),('rba','R.....BA')]:
    m={f:base[f-1] for f in range(12031,12156)}
    for f in range(12038,12043):m[f]='.......A'
    for f in range(12102,12115):m[f]=m[f][:7]+'.'
    for f in range(jump,jump+hold):m[f]=mask
    trials.append(dict(id=f'j{jump}-h{hold}-{button}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==289
 return dict(branch_frame=12030,end_frame=12155,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
