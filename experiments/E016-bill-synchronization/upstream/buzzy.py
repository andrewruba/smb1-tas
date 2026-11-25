#!/usr/bin/env python3
"""Alter an earlier Buzzy stomp to change slot lifetime and inherited cannon clocks."""
import argparse,json,hashlib
from pathlib import Path
from generate import ROOT,MOVIE,SHA,compress
HERE=Path(__file__).resolve().parent
SEEDS=[('base',MOVIE,SHA),('upstream',HERE/'candidates/repaired-upstream-route.fm2','56aa11ee2231c196afb22fb7cb754134f7e43c257082444b5ec7247c14ff3f01')]
def generate():
 base=[s.split('|')[2] for s in MOVIE.read_text().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for name,path,digest in SEEDS:
  raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==digest;pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
  for start in range(11722,11732):
   for hold in range(1,25):
    m={f:pads[f-1] for f in range(11541,11931)}
    for f in range(11727,11732):m[f]=m[f][:7]+'.'
    for f in range(start,start+hold):m[f]=m[f][:7]+'A'
    trials.append(dict(id=f'{name}-j{start}-h{hold}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==481
 return dict(branch_frame=11540,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
