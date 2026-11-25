#!/usr/bin/env python3
"""Repair the fresh landing after an earlier Buzzy skip."""
import argparse,json,hashlib
from pathlib import Path
from generate import MOVIE,compress
from buzzy import SEEDS

def generate():
 base=[s.split('|')[2] for s in MOVIE.read_text().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for name,path,digest in SEEDS:
  raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==digest;pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
  for first,fh in [(11728,2),(11728,3),(11729,2)]:
   for second in range(11750,11754):
    for sh in range(1,17):
     m={f:pads[f-1] for f in range(11541,12281)}
     for lo,hi in [(11727,11731),(11763,11768)]:
      for f in range(lo,hi+1):m[f]=m[f][:7]+'.'
     for lo,h in [(first,fh),(second,sh)]:
      for f in range(lo,lo+h):m[f]=m[f][:7]+'A'
     trials.append(dict(id=f'{name}-j{first}-h{fh}-s{second}-n{sh}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==385
 return dict(branch_frame=11540,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
