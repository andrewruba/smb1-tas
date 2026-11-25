#!/usr/bin/env python3
"""Fix original Left12038 being applied in a changed airborne state."""
import argparse,json
from pathlib import Path
from generate import ROOT,compress
SEEDS=['early-h23-j12037-h2','early-h24-j12038-h1','early-h24-j12039-h1','early-h25-j12039-h1']

def generate():
 base=[s.split('|')[2] for s in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for i,seed in enumerate(SEEDS):
  path=ROOT/'local/experiments/E015/speed-landing-001/candidates'/f'{seed}.fm2';pads=[s.split('|')[2] for s in path.read_text().splitlines() if s.startswith('|')]
  for mode in ['keep','neutral','r','rb','L12034','L12035','L12036','L12037','L12039','L12040']:
   for latehold in [4,8,9]:
    m={f:pads[f-1] for f in range(11911,12155)}
    if mode!='keep':m[12038]='..'+m[12038][2:]
    if mode in ['r','rb']:m[12038]=('R.....B' if mode=='rb' else 'R......')+m[12038][7]
    if mode.startswith('L'):
     f=int(mode[1:]);m[f]='.L'+m[f][2:]
    for f in range(12145,12154):m[f]=m[f][:7]+('A' if f<12145+latehold else '.')
    trials.append(dict(id=f's{i}-{mode}-g{latehold}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==121
 return dict(branch_frame=11910,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
