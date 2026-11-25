#!/usr/bin/env python3
"""Keep the recovered gap landing while restoring the original11914 ground turn."""
import argparse,json,hashlib
from pathlib import Path
from generate import MOVIE,compress
from fraction_repair import SEED,SHA
def generate():
 raw=SEED.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')];base=[s.split('|')[2] for s in MOVIE.read_text().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for start in range(11885,11895):
  for length in range(3,9):
   for name,mask in [('l','.L.....'),('lb','.L....B')]:
    m={f:pads[f-1] for f in range(11541,11931)}
    for f in range(start,11914):m[f]='R.....B'+m[f][7]
    for f in range(start,start+length):m[f]=mask+m[f][7]
    trials.append(dict(id=f'p{start}-n{length}-{name}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==121
 return dict(branch_frame=11540,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
