#!/usr/bin/env python3
"""Direct jump from the first column instead of the original Bill wait/climb."""
import argparse, hashlib, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'movies/reference/happylee-smb-warps-1715M.fm2'
SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
TARGET = {'0x075f':7,'0x075c':2,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':33,'0x0751':8}


def compress(masks):
    result=[]
    for frame, buttons in sorted(masks.items()):
        if result and result[-1]['buttons']==buttons and result[-1]['frame']+result[-1]['length']==frame:
            result[-1]['length']+=1
        else:result.append(dict(frame=frame,length=1,buttons=buttons))
    return result


def generate():
    assert hashlib.sha256(BASE.read_bytes()).hexdigest()==SHA
    trials=[dict(id='noop',edits=[])]
    for hold in range(1,33):
        masks={f:'R.....B.' for f in range(12287,12531)}
        for f in range(12288,12288+hold):masks[f]='R.....BA'
        trials.append(dict(id=f'direct-h{hold}',edits=compress(masks)))
    return dict(branch_frame=12286,end_frame=13400,target=TARGET,trials=trials)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
    print(len(generate()['trials']),'entries')
