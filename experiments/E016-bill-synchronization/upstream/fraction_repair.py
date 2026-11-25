#!/usr/bin/env python3
"""Repair a measured +0.125px missed landing while retaining earlier cannon history."""
import argparse,json,hashlib
from pathlib import Path
from generate import ROOT,MOVIE,compress
HERE=Path(__file__).resolve().parent;SEED=HERE/'candidates/repaired-first-bill.fm2';SHA='8a54a7e5d4a7feb134d228c2ef483ec01d1d8047675fa1a4158a995ec45d6d1e'
def generate(family):
 raw=SEED.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')];base=[s.split('|')[2] for s in MOVIE.read_text().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 if family=='fraction':
  for start in range(11885,11911):
   for length in [1,2]:
    for name,mask in [('l','.L.....'),('lb','.L....B'),('lr','RL.....'),('rb','R.....B'),('n','.......')]:
     m={f:pads[f-1] for f in range(11541,11931)}
     for f in range(start,11931):m[f]='R.....B'+m[f][7]
     for f in range(start,start+length):m[f]=mask+m[f][7]
     trials.append(dict(id=f'p{start}-n{length}-{name}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
  assert len(trials)==261
 else:
  for hold in range(9):
   for jump in range(11913,11921):
    for h2 in [16,18,20,22]:
     m={f:pads[f-1] for f in range(11541,11943)}
     m[11885]=m[11885][:7]+'.'
     for f in range(11917,11935):m[f]=m[f][:7]+'.'
     for f in range(11885,11885+hold):m[f]=m[f][:7]+'A'
     for f in range(jump,jump+h2):m[f]=m[f][:7]+'A'
     trials.append(dict(id=f'h{hold}-j{jump}-n{h2}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
  assert len(trials)==289
 return dict(branch_frame=11540,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--family',choices=['fraction','hold'],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate(a.family);a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
