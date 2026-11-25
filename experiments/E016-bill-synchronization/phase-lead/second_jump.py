#!/usr/bin/env python3
"""Provide a genuinely fresh A after the repaired second-floor contact."""
import argparse,hashlib,json
from pathlib import Path
from generate import ROOT,TARGET,compress
SEED=Path(__file__).resolve().parent/'candidates/second-floor-repaired.fm2'
SHA='de70a2f9898da1df92591b0d3d2a6ddbc0265def920478bf13654635473c5dd4'


def generate():
    assert hashlib.sha256(SEED.read_bytes()).hexdigest()==SHA
    pads=[r.split('|')[2] for r in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if r.startswith('|')]
    trials=[dict(id='noop',edits=[])]
    for start in range(12342,12345):
        for hold in range(8,13):
            for shift in [2,3,4]:
                m={f:pads[f-shift-1] for f in range(12342,12505)};m[12341]='.L......'
                for f in range(12342,12358):m[f]=m[f][:7]+'.'
                for f in range(start,start+hold):m[f]=m[f][:7]+'A'
                trials.append(dict(id=f'second-j{start}-h{hold}-s{shift}',edits=compress(m)))
    assert len(trials)==46
    return dict(branch_frame=12340,end_frame=13400,target=TARGET,trials=trials)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
    print(len(generate()['trials']),'entries')
