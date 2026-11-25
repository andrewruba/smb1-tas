#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from generate import compress,TARGET
HERE=Path(__file__).resolve().parent
SEED=HERE/'candidates/coast-eight-frame-local.fm2'
def generate():
 pads=[s.split('|')[2]for s in SEED.read_text().splitlines()if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for hold in range(15,26):
  m={f:pads[f-1][:7]+'.'for f in range(7105,7136)}
  for f in range(7105,7105+hold):m[f]=m[f][:7]+'A'
  trials.append(dict(id=f'hold{hold}',edits=compress(m)))
 return dict(branch_frame=7104,end_frame=8000,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(generate(),indent=2)+'\n')
