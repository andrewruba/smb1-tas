#!/usr/bin/env python3
"""Add airborne Right at a known neutral to reach the fourth floor."""
import argparse,hashlib,json
from pathlib import Path
from generate import ROOT,SEED,SHA,TARGET,compress
HERE=Path(__file__).resolve().parent
PARENTS=[('a',12364,'c567acd91cc0a6d5653308003b5830ac1bc3e897cb6c4f32a7f59a35f5aaca93'),('b',12365,'bab66a742dbe52d52e8a9911f45eed6a7e3073309f60185a71743af96d9e1684')]
def read(p):return [r.split('|')[2] for r in p.read_text().splitlines() if r.startswith('|')]
def generate():
    assert hashlib.sha256(SEED.read_bytes()).hexdigest()==SHA
    pads=read(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2')
    trials=[dict(id='noop',edits=[])]
    for label,start,sha in PARENTS:
        path=HERE/f'candidates/third-floor-{label}.fm2';assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
        parent=read(path);base={f:parent[f-1] for f in range(12270,12505)}

        for hold in range(5,9):
            for shift in [2,3,4]:
                m=base.copy();m.update({f:pads[f-shift-1] for f in range(start,12505)})
                for f in range(start,12378):m[f]=m[f][:7]+'.'
                for f in range(start,start+hold):m[f]='R......A'
                for pulse in ['early','late0','late1','late2','late3','continuous']:
                    n=m.copy()
                    fs=range(start,12386) if pulse=='continuous' else [12372+shift if pulse=='early' else 12379+shift+int(pulse[-1])]
                    for f in fs:n[f]='R'+n[f][1:]
                    trials.append(dict(id=f'fourth-{label}-h{hold}-s{shift}-{pulse}',edits=compress(n)))
    assert len(trials)==145
    return dict(branch_frame=12269,end_frame=13400,target=TARGET,trials=trials)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
    print(len(generate()['trials']),'entries')
