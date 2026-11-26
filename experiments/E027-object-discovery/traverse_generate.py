#!/usr/bin/env python3
"""Define97 lift-supported roof traversal followups; no emulator calls."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PARENT=HERE/'candidates/lift-brake28-lb.fm2';SHA='0e8f567b0827da2d1a2ab563576c5eff4cf018c96da1c1fd03781e806ae0da2d'
def build():
 ts=[dict(id='inherited-noop',edits=[])]
 for start in (3520,3540,3598,3615,3632,3649,3667,3683):
  for lead in (0,12,24,28):
   for hold in (8,24,40):
    jump=start+lead;es=[]
    if start>3520:es.append(dict(frame=3520,length=start-3520,buttons='........'))
    if lead:es.append(dict(frame=start,length=lead,buttons='R.....B.'))
    es.extend([dict(frame=jump,length=hold,buttons='R.....BA'),dict(frame=jump+hold,length=3820-(jump+hold)+1,buttons='R.....B.')])
    ts.append(dict(id=f'roof-f{start}-l{lead:02}-a{hold:02}',edits=es))
 return dict(branch_frame=3519,end_frame=3820,trials=ts)
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
 assert hashlib.sha256(PARENT.read_bytes()).hexdigest()==SHA
 spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
 _,lines,indices,inputs=h.read_movie(PARENT);c=build();h.validate_config(c,inputs)
 hashes=[hashlib.sha256(h.edited_movie(lines,indices,t)).digest() for t in c['trials']];assert len(hashes)==len(set(hashes))==97
 data=(json.dumps(c,indent=2)+'\n').encode();p=HERE/'roof-traverse.json'
 if a.write:
  with p.open('xb') as f:f.write(data)
 else:assert p.read_bytes()==data
 print('97distinct; branch3519/end3820',hashlib.sha256(data).hexdigest())
if __name__=='__main__':main()
