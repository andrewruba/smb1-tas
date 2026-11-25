#!/usr/bin/env python3
import argparse,itertools,json
from pathlib import Path
from generate import compress,TARGET
from run_top import generate as top
MASKS=['........','R.......','RL......','......B.','R.....B.','RL....B.']
def generate(part):
 trials=[]
 for codes in itertools.product(range(len(MASKS)),repeat=4):
  m={16179+i:MASKS[c]for i,c in enumerate(codes)};m[16183]='..D.....';m.update({f:'........'for f in range(16184,16189)})
  trials.append(dict(id='last-'+ '-'.join(map(str,codes)),edits=compress(m)))
 anchor=next(t for t in top()['trials']if t['id']=='top-f0-c0-s16180-d16183')
 trials=[dict(id='noop',edits=[]),dict(id='near-miss',edits=anchor['edits'])]+trials[part*648:(part+1)*648];assert len(trials)==650
 return dict(branch_frame=16140,end_frame=16420,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--part',type=int,choices=[0,1],required=True);a=p.parse_args();a.out.write_text(json.dumps(generate(a.part),indent=2)+'\n')
