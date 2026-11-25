#!/usr/bin/env python3
"""E013 post-load jump/steering families; shared input harness unchanged."""
import argparse, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SHA='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'

def compress(masks):
    out=[]
    for frame,buttons in sorted(masks.items()):
        if out and out[-1]['buttons']==buttons and out[-1]['frame']+out[-1]['length']==frame:
            out[-1]['length']+=1
        else:
            out.append(dict(frame=frame,length=1,buttons=buttons))
    return out

def generate(family):
    raw=(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
    trials=[dict(id='noop',edits=[])]
    def hops(changes):
        masks={}
        for original,oldhold,start,hold in changes:
            for frame in range(min(original,start),max(original+oldhold,start+hold)):
                masks.setdefault(frame,pads[frame-1])
            for frame in range(original,original+oldhold):
                masks[frame]=masks[frame][:7]+'.'
            for frame in range(start,start+hold):
                masks[frame]=masks[frame][:7]+'A'
        return compress(masks)
    if family=='jumps':
        for original,oldhold,maxhold in [(12145,4,12),(12168,7,20)]:
            for shift in range(-3,4):
                for hold in range(1,maxhold+1):
                    trials.append(dict(id=f'j{original}-s{shift+3}-h{hold}',edits=hops([(original,oldhold,original+shift,hold)])))
        for firsthold in range(2,8):
            for shift in range(-2,3):
                for secondhold in range(3,12):
                    trials.append(dict(id=f'joint-a{firsthold}-s{shift+2}-b{secondhold}',edits=hops([(12145,4,12145,firsthold),(12168,7,12168+shift,secondhold)])))
        assert len(trials)==495
    elif family=='steering':
        modes={'r':'R.......','rb':'R.....B.','l':'.L......','lb':'.L....B.','lr':'RL......','lrb':'RL....B.','b':'......B.','n':'........'}
        for start in range(12132,12213,4):
            for name,mask in modes.items():
                for length in [1,2,4]:
                    changes={f:mask[:2]+pads[f-1][2:6]+mask[6]+pads[f-1][7] for f in range(start,start+length)}
                    trials.append(dict(id=f'p{start}-{name}-n{length}',edits=compress(changes)))
        assert len(trials)==505
    else:raise ValueError(family)
    return dict(branch_frame=12120,end_frame=12280,trials=trials)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--family',choices=['jumps','steering'],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(a.family),indent=2)+'\n')
    print(a.family,len(generate(a.family)['trials']),'explicit entries')
