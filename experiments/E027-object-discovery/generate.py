#!/usr/bin/env python3
"""Define E027's finite controller-only object discovery families; no emulation."""
import argparse,csv,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PARENT=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2'
SHA='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
def compress(masks):
 out=[]
 for f,m in sorted(masks.items()):
  if out and out[-1]['buttons']==m and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=m))
 return out
def build():
 assert hashlib.sha256(PARENT.read_bytes()).hexdigest()==SHA
 families={}
 for name,branch,end,editend,holds in [('lift',3491,3540,3535,(1,8)),('carry',15666,15810,15725,(1,22))]:
  ts=[dict(id='inherited-noop',edits=[])]
  for wait in (0,2,4,8,16,32):
   for hold in holds:
    for label,mask in [('rb','R.....B.'),('n','........'),('lb','.L....B.'),('lrb','RL....B.')]:
     jump=branch+1+wait
     masks={f:mask if f<jump else mask[:-1]+'A' if f==jump else '.......A' if f<jump+hold else '........' for f in range(branch+1,editend+1)}
     assert jump+hold-1<=editend
     ts.append(dict(id=f'{name}-w{wait:02}-a{hold:02}-{label}',edits=compress(masks)))
  families[name]=dict(branch_frame=branch,end_frame=end,trials=ts)
 masks=['R.......','R.....B.','.L......','RL......','R.D....A','RLD....A','R......A','RL.....A']
 ts=[dict(id='inherited-noop',edits=[])]
 for f in range(8193,8199):
  for i,mask in enumerate(masks):ts.append(dict(id=f'stomp-f{f}-m{i}',edits=[dict(frame=f,length=4,buttons=mask)]))
 families['stomp']=dict(branch_frame=8190,end_frame=8250,trials=ts)
 assert sum(len(c['trials']) for c in families.values())==147
 return families

def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
 spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
 _,lines,indices,inputs=h.read_movie(PARENT)
 counts={}
 for name,c in build().items():
  h.validate_config(c,inputs)
  data=(json.dumps(c,indent=2)+'\n').encode();path=HERE/(name+'.json')
  if a.write:
   with path.open('xb') as f:f.write(data)
  else:assert path.read_bytes()==data
  hashes=[hashlib.sha256(h.edited_movie(lines,indices,t)).hexdigest() for t in c['trials']]
  counts[name]={'entries':len(hashes),'distinct_movies':len(set(hashes)),'config_sha256':hashlib.sha256(data).hexdigest()}
 print(json.dumps(counts,indent=2))
if __name__=='__main__':main()
