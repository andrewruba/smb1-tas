#!/usr/bin/env python3
import argparse,itertools,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2'
TARGET={'0x075f':7,'0x075c':3,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':3,'0x0750':101,'0x0751':12,'0x006d':12}
DIRS=['........','R.......','.L......','RL......']
def pads(path=BASE):return [r.split('|')[2]for r in path.read_text().splitlines()if r.startswith('|')]
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def generate():
 assert hashlib.sha256(BASE.read_bytes()).hexdigest()=='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
 p=pads();trials=[dict(id='noop',edits=[])]
 for first,second,third,hold in itertools.product(range(8),range(4),range(4),[1,2]):
  m={16164:DIRS[first%4],16165:DIRS[second],16166:DIRS[third]}
  if first>=4:m[16164]=m[16164][:2]+'D'+m[16164][3:]
  for f in range(16164,16164+hold):m[f]=m[f][:7]+'A'
  trials.append(dict(id=f'contact-a{first}-b{second}-c{third}-h{hold}',edits=compress(m)))
 for f in range(16146,16157):trials.append(dict(id=f'force-r{f}',edits=[dict(frame=f,length=1,buttons='R'+p[f-1][1:])]))
 assert len(trials)==268
 return dict(branch_frame=16140,end_frame=16420,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(generate(),indent=2)+'\n')
