#!/usr/bin/env python3
"""Lower launch-speed tier to change downward force, then retain states for repair."""
import argparse,json
from pathlib import Path
from generate import ROOT,compress

def generate(part):
 pads=[s.split('|')[2] for s in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if s.startswith('|')];trials=[]
 for brake in range(12091,12099):
  for duration in range(5,13):
   for jump in range(12102,12106):
    for hold in [1,8,16,24]:
     m={f:'R.....B.' for f in range(12091,12281)}
     for f in range(brake,brake+duration):m[f]='.L......'
     for f in range(jump,jump+hold):m[f]=m[f][:7]+'A'
     trials.append(dict(id=f'b{brake}-n{duration}-j{jump}-h{hold}',edits=compress(m)))
 assert len(trials)==1024 and part in [0,1]
 return dict(branch_frame=12080,end_frame=12280,trials=[dict(id='noop',edits=[])]+trials[part*512:(part+1)*512])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
