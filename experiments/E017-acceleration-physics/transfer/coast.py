#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from generate import ROOT,TARGET,compress

def generate(end=4100):
    pads=[line.split('|')[2] for line in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if line.startswith('|')]
    trials=[dict(id='noop',edits=[])]
    for count in range(40):
        m={f:'R'+pads[f-1][1:] for f in range(3509,3509+count)}
        trials.append(dict(id=f'coast-{count}',edits=compress(m)))
    return dict(branch_frame=3508,end_frame=end,target=TARGET,trials=trials)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--end',type=int,default=4100);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(a.end),indent=2)+'\n')
