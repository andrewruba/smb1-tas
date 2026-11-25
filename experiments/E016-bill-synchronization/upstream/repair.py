#!/usr/bin/env python3
"""Repair a newly shifted earlier Bill collision without abandoning its prefix."""
import argparse,json,hashlib
from pathlib import Path
from generate import ROOT,MOVIE,compress
HERE=Path(__file__).resolve().parent
SEEDS=[('skip','skip-first-bill.fm2','c56dee07a44abe30cce16f303969b06e6624a02644ae071d7ef1738eb3812440'),('late','skip-first-bill-late-koopa.fm2','208f37f264485727f1fb85ad9749b7973b2ccfc6a81749a5c05c0d6698ca6f05')]
def generate(part):
 base=[s.split('|')[2] for s in MOVIE.read_text().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])];name,file,digest=SEEDS[part];raw=(HERE/'candidates'/file).read_bytes();assert hashlib.sha256(raw).hexdigest()==digest;pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
 for jump in [11612,11615,11618,11621]:
  for hold in [1,2,4,6,8]:
   for second in range(11633,11642):
    for h2 in [1,2,4,8]:
     m={f:pads[f-1] for f in range(11541,11691)}
     for f in list(range(11612,11616))+list(range(11635,11637)):m[f]=m[f][:7]+'.'
     for f in range(11609,11691):m[f]='R.....B'+m[f][7]
     for f in range(jump,jump+hold):m[f]=m[f][:7]+'A'
     for f in range(second,second+h2):m[f]=m[f][:7]+'A'
     trials.append(dict(id=f'{name}-j{jump}-h{hold}-s{second}-n{h2}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==721
 return dict(branch_frame=11540,end_frame=12030,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True,choices=[0,1]);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.part);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
