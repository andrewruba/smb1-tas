#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from generate import compress,TARGET
HERE=Path(__file__).resolve().parent
SEED=HERE/'candidates/middle-repaired-fast.fm2'
def generate(part):
 pads=[s.split('|')[2]for s in SEED.read_text().splitlines()if s.startswith('|')];trials=[]
 for coast in range(32):
  for brake in range(7149,7154):
   for lr in range(7156,7160):
    for down in range(7161,7166):
     m={f:'..'+pads[f-1][2:] for f in range(7110,7110+coast)}
     m.update({f:'......B.'for f in range(7146,7177)})
     for f in range(brake,lr):m[f]='.L....B.'
     m[lr]='RL....B.'
     for f in range(down,down+2):m[f]='..D...B.'
     trials.append(dict(id=f'c{coast}-b{brake}-lr{lr}-d{down}',edits=compress(m)))
 assert len(trials)==3200
 return dict(branch_frame=7109,end_frame=8000,target=TARGET,trials=[dict(id='noop',edits=[])]+trials[part*800:(part+1)*800])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,choices=range(4),required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(generate(a.part),indent=2)+'\n')
