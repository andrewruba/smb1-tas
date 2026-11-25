#!/usr/bin/env python3
"""Follow the created slot3 shell and rebuild the next obstacle jump."""
import argparse,hashlib,json
from pathlib import Path
from generate import compress
SEED=Path(__file__).resolve().parent/'candidates/slot3-right-shell.fm2'
SEED_SHA='6754ad7b15d6f29c063662dd0ecb93947243931afaccf4dd47964ade56aa9833'
def generate():
 assert hashlib.sha256(SEED.read_bytes()).hexdigest()==SEED_SHA
 trials=[dict(id='noop',edits=[]),dict(id='run',edits=[dict(frame=12121,length=200,buttons='R.....B.')])]
 for jump in range(12135,12156):
  for hold in [4,8,12,16,20,24]:
   m={f:'R.....B.' for f in range(12121,12321)}
   for f in range(jump,jump+hold):m[f]=m[f][:7]+'A'
   trials.append(dict(id=f'follow-j{jump}-h{hold}',edits=compress(m)))
 assert len(trials)==128
 return dict(branch_frame=12120,end_frame=12320,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
 print(len(generate()['trials']),'entries')
