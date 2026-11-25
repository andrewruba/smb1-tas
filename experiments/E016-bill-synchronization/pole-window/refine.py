#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from generate import ROOT,TARGET,compress,generate as first

def generate():
 pads=[s.split('|')[2]for s in(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines()if s.startswith('|')]
 trials=[dict(id='noop',edits=[])];seeds={x['id']:x for x in first()['trials']}
 for sid in ['j12412-h5-old','j12411-h7-old']:
  base={f:pads[f-1]for f in range(12396,12481)}
  for ed in seeds[sid]['edits']:
   for f in range(ed['frame'],ed['frame']+ed['length']):base[f]=ed['buttons']
  trials.append(dict(id='seed-'+sid,edits=compress(base)))
  for start in range(12413,12448,2):
   for hold in [1,2,3]:
    for mode,mask in [('r','R......'),('rb','R.....B')]:
     m=base.copy()
     for f in range(start,start+hold):m[f]=mask+m[f][7]
     trials.append(dict(id=f'{sid}-p{start}-n{hold}-{mode}',edits=compress(m)))
 assert len(trials)==219
 return dict(branch_frame=12395,end_frame=13250,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(generate(),indent=2)+'\n')
