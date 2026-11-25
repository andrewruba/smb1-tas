#!/usr/bin/env python3
"""Brake/recontact the approach paratroopas to create a forward shell."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2'
SHA='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def generate(part):
 raw=BASE.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pads=[l.split('|')[2] for l in raw.decode().splitlines() if l.startswith('|')]
 trials=[]
 for brake in [12030,12034,12038]:
  for release in range(12050,12103,4):
   for jump in [12036,12039,12042]:
    for hold in [1,4,8,16]:
     for after in ['rb','n']:
      m={f:pads[f-1][:7]+'.' for f in range(12030,12131)}
      for f in range(brake,release):m[f]='.L....B.'
      for f in range(release,12131):m[f]='R.....B.' if after=='rb' else '........'
      for f in range(jump,jump+hold):m[f]=m[f][:7]+'A'
      trials.append(dict(id=f'shell-b{brake}-r{release}-j{jump}-h{hold}-{after}',edits=compress(m)))
 assert len(trials)==1008 and part in [0,1]
 return dict(branch_frame=12029,end_frame=12130,trials=[dict(id='noop',edits=[])]+trials[part*504:(part+1)*504])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--part',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(generate(a.part),indent=2)+'\n')
 print(len(generate(a.part)['trials']),'entries')
