#!/usr/bin/env python3
import argparse,itertools,json
from pathlib import Path
from edge import TARGET,compress

def generate():
    trials=[dict(id='noop',edits=[])]
    for hop,n,prep,hold in itertools.product(range(3739,3746),range(1,5),['R','LR','N'],[1,2,4,6]):
        start=hop-n-(prep!='N')
        if start<3738:continue
        m={f:'........'for f in range(3738,3791)}
        for f in range(3738,hop+9):m[f]='.L......'
        for f in range(start,start+n):m[f]='.L....B.'
        if prep!='N':m[hop-1]='R.......'if prep=='R'else'RL......'
        for f in range(hop,hop+hold):m[f]='.L.....A'
        for f in range(3760,3786):m[f]='..D.....'
        trials.append(dict(id=f'j{hop}-n{n}-p{prep}-h{hold}',edits=compress(m)))
    assert len(trials)==233
    return dict(branch_frame=3737,end_frame=4100,target=TARGET,trials=trials)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x')as f:json.dump(generate(),f,indent=2);f.write('\n')
