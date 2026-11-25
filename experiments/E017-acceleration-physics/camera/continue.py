#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from generate import compress,TARGET
HERE=Path(__file__).resolve().parent
SEEDS={'top':HERE/'candidates/recovery-hop-top.fm2','fast':HERE/'candidates/recovery-hop-fast.fm2'}
def generate(seed):
 pads=[s.split('|')[2]for s in SEEDS[seed].read_text().splitlines()if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for shift in range(5):trials.append(dict(id=f'shift{shift}',edits=compress({f:pads[f-1+shift]for f in range(6844,7181)})))
 return dict(branch_frame=6843,end_frame=8000,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--seed',choices=SEEDS,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(generate(a.seed),indent=2)+'\n')
