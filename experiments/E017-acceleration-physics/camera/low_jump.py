#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from generate import compress,TARGET
HERE=Path(__file__).resolve().parent
SEED=HERE/'candidates/coast-eight-frame-local.fm2'
PARENT=HERE/'candidates/middle-repaired-fast.fm2'
def generate(part):
 pads=[s.split('|')[2]for s in PARENT.read_text().splitlines()if s.startswith('|')];trials=[]
 for coast in range(32):
  for brake in range(7149,7154):
   for lr in range(7154,7158):
    for down in range(7160,7165):
     m={f:pads[f-1]for f in range(7105,7177)}
     for f in range(7105,7136):m[f]=m[f][:7]+('A'if f<7123 else'.')
     for f in range(7110,7110+coast):m[f]='..'+m[f][2:]
     for f in range(7146,7177):m[f]='......B.'
     for f in range(brake,lr):m[f]='.L....B.'
     m[lr]='RL....B.'
     for f in range(down,down+2):m[f]='..D...B.'
     trials.append(dict(id=f'h18-c{coast}-b{brake}-lr{lr}-d{down}',edits=compress(m)))
 assert len(trials)==3200
 return dict(branch_frame=7104,end_frame=8000,target=TARGET,trials=[dict(id='noop',edits=[])]+trials[part*800:(part+1)*800])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,choices=range(4),required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(generate(a.part),indent=2)+'\n')
