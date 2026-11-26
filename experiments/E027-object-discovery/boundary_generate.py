#!/usr/bin/env python3
"""Define42 additional object-boundary probes; no emulator calls."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def build():
 ts=[dict(id='inherited-noop',edits=[])]
 for hold in (12,16,20,24,28):
  for label,mask in [('l','.L......'),('lb','.L....B.'),('lr','RL......'),('ld','.LD.....')]:
   ts.append(dict(id=f'lift-brake{hold:02}-{label}',edits=[dict(frame=3492,length=hold,buttons=mask),dict(frame=3492+hold,length=3740-(3492+hold)+1,buttons='........')]))
 lift=dict(branch_frame=3491,end_frame=3740,trials=ts)
 ts=[dict(id='inherited-noop',edits=[])]
 for start in (15643,15647,15651,15655):
  for hold in (4,8,12,16,20):
   es=[]
   if start>15643:es.append(dict(frame=15643,length=start-15643,buttons='........'))
   es.extend([dict(frame=start,length=hold,buttons='.L......'),dict(frame=start+hold,length=15860-(start+hold)+1,buttons='........')])
   ts.append(dict(id=f'carry-brake{start}-h{hold:02}',edits=es))
 carry=dict(branch_frame=15642,end_frame=15860,trials=ts)
 return {'lift-boundary':lift,'carry-boundary':carry}
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
 spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
 movie=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2';assert hashlib.sha256(movie.read_bytes()).hexdigest()=='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
 _,lines,indices,inputs=h.read_movie(movie)
 for name,c in build().items():
  h.validate_config(c,inputs);data=(json.dumps(c,indent=2)+'\n').encode();f=HERE/(name+'.json')
  if a.write:
   with f.open('xb') as stream:stream.write(data)
  else:assert f.read_bytes()==data
  hashes=[hashlib.sha256(h.edited_movie(lines,indices,t)).digest() for t in c['trials']]
  assert len(hashes)==len(set(hashes))==21
  print(name,'21distinct',hashlib.sha256(data).hexdigest())
if __name__=='__main__':main()
