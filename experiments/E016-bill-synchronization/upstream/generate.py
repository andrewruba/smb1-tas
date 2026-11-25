#!/usr/bin/env python3
"""Change earlier Koopa/Bill contacts before previous cannon-history grids."""
import argparse,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
MOVIE=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2'
SHA='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def generate():
 raw=MOVIE.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;base=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for start in range(11542,11554):
  for hold in range(1,29):
   m={f:base[f-1] for f in range(11541,11582)}
   for f in range(11550,11574):m[f]=m[f][:7]+'.'
   for f in range(start,start+hold):m[f]=m[f][:7]+'A'
   trials.append(dict(id=f'bill-j{start}-h{hold}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==337
 return dict(branch_frame=11540,end_frame=11690,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
