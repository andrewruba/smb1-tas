#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from generate import TARGET,compress

def generate():
    trials=[dict(id='noop',edits=[])]
    for dt in range(6):
        for dj in range(7):
            for hold in [4,6]:
                for dd in range(-2,7):
                    m={f:'........' for f in range(3701,3791)};turn=3706+dt;hop=3738+dj
                    m[turn-3]='R.....B.';m[turn-2]='R.......';m[turn-1]='R.......';m[turn]='RL......'
                    for f in range(turn+1,turn+6):m[f]='.L.....A'
                    for f in range(turn+6,hop-2):m[f]='.L......'
                    m[hop-2]='.L....B.';m[hop-1]='R.......'
                    for f in range(hop,hop+hold):m[f]='.L.....A'
                    for f in range(hop+hold,hop+9):m[f]='.L......'
                    m[3766+dd]='..D.....'
                    trials.append(dict(id=f't{dt}-j{dj}-h{hold}-d{dd+2}',edits=compress(m)))
    assert len(trials)==757
    return dict(branch_frame=3700,end_frame=4100,target=TARGET,trials=trials)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
