#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from generate import ROOT,compress,TARGET
HERE=Path(__file__).resolve().parent
SEED=HERE/'candidates/coast-eight-frame-local.fm2'
def generate():
 pads=[s.split('|')[2]for s in(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines()if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for offset in range(1,11):trials.append(dict(id=f'earlier{offset}',edits=compress({f:pads[f+offset-1]for f in range(max(7239,7248-offset),8001)})))
 return dict(branch_frame=7238,end_frame=8000,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(generate(),indent=2)+'\n')
