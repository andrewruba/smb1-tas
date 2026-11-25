#!/usr/bin/env python3
"""Align the old walljump tail to the newly repaired first footing."""
import argparse,hashlib,json
from pathlib import Path
from generate import ROOT,TARGET,compress
SEED=Path(__file__).resolve().parent/'candidates/first-floor-repaired.fm2'
SHA='b6314aacce44dd7aee119d97a72db668b57ce7508a0164b3c6be248ba2097ac9'


def generate():
    assert hashlib.sha256(SEED.read_bytes()).hexdigest()==SHA
    pads=[r.split('|')[2] for r in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if r.startswith('|')]
    trials=[dict(id='noop',edits=[])]
    for hold in range(4,9):
        for shift in range(5):
            m={f:'R.......' if f<12326 else pads[f-shift-1] for f in range(12320,12505)}
            for f in range(12320,12332):m[f]=m[f][:7]+'.'
            for f in range(12320,12320+hold):m[f]=m[f][:7]+'A'
            trials.append(dict(id=f'tail-h{hold}-s{shift}',edits=compress(m)))
    assert len(trials)==26
    return dict(branch_frame=12319,end_frame=13400,target=TARGET,trials=trials)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
    print(len(generate()['trials']),'entries')
