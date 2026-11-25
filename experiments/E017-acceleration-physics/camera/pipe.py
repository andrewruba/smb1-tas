#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from generate import compress,TARGET
HERE=Path(__file__).resolve().parent
SEEDS={k:HERE/'candidates'/f'middle-repaired-{k}.fm2'for k in ['top','fast']}
def generate():
 trials=[dict(id='noop',edits=[])]
 for brake in range(7148,7155):
  for lr in range(7155,7160):
   for down in range(7160,7167):
    for neutral in [0,1]:
     m={f:('........'if neutral else'......B.')for f in range(7146,7177)}
     for f in range(brake,lr):m[f]='.L....B.'
     m[lr]='RL....B.'
     for f in range(down,down+2):m[f]='..D...B.'
     trials.append(dict(id=f'b{brake}-lr{lr}-d{down}-n{neutral}',edits=compress(m)))
 assert len(trials)==491
 return dict(branch_frame=7145,end_frame=8000,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(generate(),indent=2)+'\n')
