#!/usr/bin/env python3
"""Rebuild the Koopa chain with full jump masks and explicit Left-pulse handling."""
import argparse,json,hashlib
from pathlib import Path
from generate import ROOT,SHA,compress
HERE=Path(__file__).resolve().parent
SEEDS=[('base',ROOT/'movies/reference/happylee-smb-warps-1715M.fm2',SHA),('fixed1',HERE/'candidates/repaired-earlier-prefix.fm2','eca3d5cebb2c2cbf979304536cdccbc229da5222f93857aefcf15461e01f93c1'),('fixed2',HERE/'candidates/repaired-longer-prefix.fm2','bd39018c7cb5bb3ae3d8ff2f5db318aafc75f113b41928fd724d670173329af7')]
def generate(part):
 base=[s.split('|')[2] for s in SEEDS[0][1].read_text().splitlines() if s.startswith('|')];trials=[]
 for name,path,digest in SEEDS:
  raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==digest;pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
  for jump in range(12035,12041):
   for hold in range(9):
    for button,mask in [('a','.......A'),('ra','R......A'),('rba','R.....BA'),('lra','RL.....A')]:
     for left in [0,1]:
      m={f:pads[f-1] for f in range(11911,12051)}
      m[12039]=m[12039][:7]+'.';m[12038]='..'+m[12038][2:]
      if left:m[jump-1]='.L......'
      for f in range(jump,jump+hold):m[f]=mask
      trials.append(dict(id=f'{name}-j{jump}-h{hold}-{button}-l{left}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==1296 and part in [0,1]
 return dict(branch_frame=11910,end_frame=12105,trials=[dict(id='noop',edits=[])]+trials[part*648:(part+1)*648])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
