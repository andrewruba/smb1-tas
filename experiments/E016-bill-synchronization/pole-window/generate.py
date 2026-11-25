#!/usr/bin/env python3
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
TARGET={'0x075f':7,'0x075c':2,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':33,'0x0751':8}
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def generate():
 pads=[s.split('|')[2]for s in(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines()if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for start in range(12410,12423):
  for hold in range(1,13):
   for mode in ['old','r','rb','late_rb']:
    m={f:pads[f-1][:7]+'.'for f in range(12396,12481)}
    for f in m:
     if mode=='r':m[f]='R.......'
     if mode=='rb'or(mode=='late_rb'and f>=12410):m[f]='R.....B.'
    for f in range(start,start+hold):m[f]=m[f][:7]+'A'
    trials.append(dict(id=f'j{start}-h{hold}-{mode}',edits=compress(m)))
 assert len(trials)==625
 return dict(branch_frame=12395,end_frame=13250,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x')as f:f.write(json.dumps(generate(),indent=2)+'\n')
