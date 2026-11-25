#!/usr/bin/env python3
import argparse,itertools,json
from pathlib import Path
from generate import pads,compress,TARGET

def generate():
 p=pads();trials=[dict(id='noop',edits=[])]
 for count,contact,switch,down in itertools.product(range(12),[0,1],range(16174,16182),range(16181,16186)):
  if switch>=down:continue
  m={f:'R'+p[f-1][1:]for f in range(16146,16146+count)}
  if contact:m[16163]='R.......'
  for f in range(switch,16189):m[f]='R.....B.'if f<down else'........'
  m[down]='..D.....'
  trials.append(dict(id=f'top-f{count}-c{contact}-s{switch}-d{down}',edits=compress(m)))
 assert len(trials)==937
 return dict(branch_frame=16140,end_frame=16420,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.write_text(json.dumps(generate(),indent=2)+'\n')
