#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from generate import ROOT,TARGET,compress
SEED=Path(__file__).parent/'candidates/coast-force-lead.fm2'
def generate(end=4100):
    pads=[line.split('|')[2] for line in SEED.read_text().splitlines() if line.startswith('|')]
    trials=[dict(id='noop',edits=[])]
    for start in range(3661,3664):
        for hold in range(5,25):
            m={f:pads[f-1][:7]+'.' for f in range(3661,3691)}
            for f in range(start,start+hold):m[f]=m[f][:7]+'A'
            trials.append(dict(id=f'roof-{start}-h{hold}',edits=compress(m)))
    return dict(branch_frame=3660,end_frame=end,target=TARGET,trials=trials)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--end',type=int,default=4100);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(a.end),indent=2)+'\n')
