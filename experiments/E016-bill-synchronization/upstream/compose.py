#!/usr/bin/env python3
"""Compose all viable earlier histories with the repaired route and Goomba1 holds."""
import argparse,csv,json,hashlib
from pathlib import Path
from generate import ROOT,MOVIE,compress
HERE=Path(__file__).resolve().parent;SEED=HERE/'candidates/repaired-upstream-route.fm2';SHA='56aa11ee2231c196afb22fb7cb754134f7e43c257082444b5ec7247c14ff3f01'
def generate():
 raw=SEED.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;fixed=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')];base=[s.split('|')[2] for s in MOVIE.read_text().splitlines() if s.startswith('|')]
 with (ROOT/'local/experiments/E016/upstream-bill-observed-001/checkpoints.csv').open() as f:ids=[r['trial_id'] for r in csv.DictReader(f) if r['frame']=='11599' and r['engine']=='8' and float(r['mario_x'])==1548.0625 and r['trial_id'] not in ['baseline','noop']]
 assert len(ids)==66;trials=[dict(id='noop',edits=[])]
 for id in ids:
  path=ROOT/'local/experiments/E016/upstream-bill-001/candidates'/f'{id}.fm2';pads=[s.split('|')[2] for s in path.read_text().splitlines() if s.startswith('|')]
  for pulse in [11889,11890]:
   for hold in [4,8,9,12]:
    m={f:fixed[f-1] for f in range(11541,12248)}
    for f in range(11541,11581):m[f]=pads[f-1]
    for f in range(pulse,11914):m[f]='R.....B'+m[f][7]
    for f in range(pulse,pulse+3):m[f]='.L.....'+m[f][7]
    for f in range(12145,12157):m[f]=m[f][:7]+('A' if f<12145+hold else '.')
    trials.append(dict(id=f'{id}-p{pulse}-g{hold}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==529
 return dict(branch_frame=11540,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
