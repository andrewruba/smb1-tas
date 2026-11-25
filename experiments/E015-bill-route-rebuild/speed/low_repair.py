#!/usr/bin/env python3
"""Maintain speed on the low floor and launch again before the old12145 wait."""
import argparse,json
from pathlib import Path
from generate import ROOT,compress
def generate():
 base=[s.split('|')[2] for s in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for hold in range(10,27,2):
  for second in range(12127,12144):
   for secondhold in [8,12,16,20]:
    m={f:base[f-1] for f in range(12031,12248)}
    for f in range(12038,12043):m[f]='.......A'
    for f in range(12102,12115):m[f]=m[f][:7]+'.'
    for f in range(12145,12149):m[f]=m[f][:7]+'.'
    for f in range(12089,12248):m[f]='R.....B'+m[f][7]
    for f in range(12091,12091+hold):m[f]=m[f][:7]+'A'
    for f in range(second,second+secondhold):m[f]=m[f][:7]+'A'
    trials.append(dict(id=f'h{hold}-s{second}-n{secondhold}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==613
 return dict(branch_frame=12030,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
