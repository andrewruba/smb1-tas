#!/usr/bin/env python3
"""Shape the fast final descent by departing the tall column with a fresh jump."""
import argparse,hashlib,json
from pathlib import Path
from generate import BASE,SHA,TARGET,compress


def generate():
    assert hashlib.sha256(BASE.read_bytes()).hexdigest()==SHA
    trials=[dict(id='noop',edits=[])]
    for first in [6,8,10,12]:
        for start in range(12308,12317):
            for hold in range(1,13):
                m={f:'R.....B.' for f in range(12287,12531)}
                for f in range(12288,12288+first):m[f]='R.....BA'
                for f in range(start,start+hold):m[f]='R.....BA'
                trials.append(dict(id=f'top-first{first}-j{start}-h{hold}',edits=compress(m)))
    assert len(trials)==433
    return dict(branch_frame=12286,end_frame=13400,target=TARGET,trials=trials)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
    print(len(generate()['trials']),'entries')
