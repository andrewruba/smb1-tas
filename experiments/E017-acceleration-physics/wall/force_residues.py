#!/usr/bin/env python3
import argparse,itertools,json
from pathlib import Path
from generate import pads,compress,TARGET
from run_top import generate as top

def generate():
 p=pads();anchor=next(t for t in top()['trials']if t['id']=='top-f0-c0-s16180-d16183');trials=[dict(id='noop',edits=[]),dict(id='near-miss',edits=anchor['edits'])]
 for odd,count in itertools.product([0,1],range(-11,12)):
  m={}
  if odd:m[16133]='R'+p[16133-1][1:]
  for f in range(16135,16135-count)if count<0 else range(16146,16146+count):m[f]=('.'if count<0 else'R')+p[f-1][1:]
  m.update({f:'R.....B.'if f<16183 else'........'for f in range(16180,16189)});m[16183]='..D.....'
  trials.append(dict(id=f'residue-o{odd}-n{count+11}',edits=compress(m)))
 assert len(trials)==48
 return dict(branch_frame=16070,end_frame=16420,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.write_text(json.dumps(generate(),indent=2)+'\n')
