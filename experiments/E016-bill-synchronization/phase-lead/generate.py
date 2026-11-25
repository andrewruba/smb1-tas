#!/usr/bin/env python3
"""Repair the shifted grounding/braking phase of the existing half-pixel Bill lead."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SEED=ROOT/'experiments/E013-bill-direction/candidates/lower-phase-lead.fm2'
SHA='c2717ef15042b06cb8110b8d3f49e70f16cb250a7ac0f8057bdad803e68fd364'
TARGET={'0x075f':7,'0x075c':2,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':33,'0x0751':8}


def compress(m):
    out=[]
    for f,b in sorted(m.items()):
        if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
        else:out.append(dict(frame=f,length=1,buttons=b))
    return out


def generate():
    assert hashlib.sha256(SEED.read_bytes()).hexdigest()==SHA
    trials=[dict(id='noop',edits=[])]
    for correct in [0,1]:
        for lr in [12288,12289,12290]:
            for length in [1,2]:
                for left in range(12289,12294):
                    for jump in range(12317,12321):
                        m={f:'........' for f in range(12288,12304)}
                        for f in range(left,12304):m[f]='.L......'
                        for f in range(lr,lr+length):m[f]='RL......'
                        if correct:m[12274]='R.......'
                        for f in range(12317,12333):
                            m[f]='.L......' if f<jump else ('R......A' if f<jump+6 else 'R.......')
                        trials.append(dict(id=f'ground-c{correct}-lr{lr}-n{length}-l{left}-j{jump}',edits=compress(m)))
    assert len(trials)==241
    return dict(branch_frame=12269,end_frame=13400,target=TARGET,trials=trials)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
    print(len(generate()['trials']),'entries')
