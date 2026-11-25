#!/usr/bin/env python3
import argparse,itertools,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
TARGET={'0x075f':3,'0x075c':0,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':194,'0x0751':6,'0x006d':0}
SEEDS={'coast':ROOT/'experiments/E017-acceleration-physics/transfer/candidates/coast-force-lead.fm2','ground':ROOT/'experiments/E017-acceleration-physics/wall/candidates/ground-recovery-lead.fm2'}
def compress(m):
    out=[]
    for f,b in sorted(m.items()):
        if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
        else:out.append(dict(frame=f,length=1,buttons=b))
    return out
def generate(seed):
    pads=[s.split('|')[2]for s in SEEDS[seed].read_text().splitlines()if s.startswith('|')];trials=[dict(id='noop',edits=[])]
    for jump,hold,start,length,mask in itertools.product([3663,3664],[1,2],range(3655,3663),range(1,4),['.L......','........']):
        if start+length>jump:continue
        m={f:pads[f-1]for f in range(3655,3671)}
        for f in range(3661,3671):m[f]=m[f][:7]+'.'
        for f in range(start,start+length):m[f]=mask
        for f in range(jump,jump+hold):m[f]=m[f][:7]+'A'
        trials.append(dict(id=f'{seed}-j{jump}-h{hold}-p{start}-n{length}-'+('L'if mask[1]=='L'else'N'),edits=compress(m)))
    assert len(trials)==177
    return dict(branch_frame=3654,end_frame=4100,target=TARGET,trials=trials)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',choices=SEEDS,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x')as f:json.dump(generate(a.seed),f,indent=2);f.write('\n')
