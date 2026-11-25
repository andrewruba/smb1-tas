#!/usr/bin/env python3
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
TARGET={'0x075f':3,'0x075c':0,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':194,'0x0751':6}
def compress(m):
    rows=[]
    for frame,buttons in sorted(m.items()):
        if rows and rows[-1]['buttons']==buttons and rows[-1]['frame']+rows[-1]['length']==frame:rows[-1]['length']+=1
        else:rows.append(dict(frame=frame,length=1,buttons=buttons))
    return rows
def generate(end=4100):
    trials=[dict(id='noop',edits=[])]
    for prep in range(3610,3622):
        for mode,mask in [('left','.L......'),('lr','RL......'),('right','R.....B.')]:
            for hold in [1,2,4,8]:
                m={f:'R.....B.' for f in range(prep,3644)};m[prep]=mask
                for f in range(prep+1,prep+1+hold):m[f]='R.....BA'
                trials.append(dict(id=f'p{prep}-{mode}-h{hold}',edits=compress(m)))
    assert len(trials)==145
    return dict(branch_frame=3609,end_frame=end,target=TARGET,trials=trials)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--end',type=int,default=4100);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(a.end),indent=2)+'\n')
