#!/usr/bin/env python3
"""Change which early Koopa is demoted while rebuilding the low-floor route."""
import argparse,json
from pathlib import Path
from generate import ROOT,compress
def generate():
 base=[s.split('|')[2] for s in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for start in [12038,12039]:
  for hold in range(4,9):
   for jump in range(12089,12096):
    for next_hold in [12,16,20,24]:
     m={f:base[f-1] for f in range(12031,12136)};m[12038]='........';m[12039]='........'
     for f in range(start,start+hold):m[f]='.......A'
     for f in range(12102,12115):m[f]=m[f][:7]+'.'
     for f in range(12088,12136):m[f]='R.....B'+m[f][7]
     for f in range(jump,jump+next_hold):m[f]=m[f][:7]+'A'
     trials.append(dict(id=f'p{start}-h{hold}-j{jump}-n{next_hold}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==281
 return dict(branch_frame=12030,end_frame=12135,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
