#!/usr/bin/env python3
"""Compose seven full-speed low-floor enemy histories with the stair approach."""
import argparse,json
from pathlib import Path
from generate import ROOT,compress
SEEDS=[(12038,4),(12038,5),(12038,6),(12038,7),(12039,4),(12039,5),(12039,6)]
def generate(part):
 base=[s.split('|')[2] for s in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if s.startswith('|')];trials=[]
 for start,hold in SEEDS:
  path=ROOT/f'local/experiments/E015/speed-low-history-002/candidates/p{start}-h{hold}-j12091-n16.fm2'
  pads=[s.split('|')[2] for s in path.read_text().splitlines() if s.startswith('|')]
  for jump in range(12133,12145):
   for next_hold in range(8,23):
    m={f:pads[f-1] for f in range(12031,12248)}
    for f in range(12136,12248):m[f]='R.....B'+m[f][7]
    for f in range(12145,12149):m[f]=m[f][:7]+'.'
    for f in range(jump,jump+next_hold):m[f]=m[f][:7]+'A'
    trials.append(dict(id=f'p{start}-h{hold}-j{jump}-n{next_hold}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==1260 and part in [0,1]
 return dict(branch_frame=12030,end_frame=12280,trials=[dict(id='noop',edits=[])]+trials[part*630:(part+1)*630])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
