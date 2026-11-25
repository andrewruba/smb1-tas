#!/usr/bin/env python3
import argparse,itertools,json
from pathlib import Path
from generate import pads,compress,TARGET
from run_top import generate as top

def generate():
 p=pads();anchor=next(t for t in top()['trials']if t['id']=='top-f0-c0-s16180-d16183');trials=[dict(id='noop',edits=[]),dict(id='near-miss',edits=anchor['edits'])]
 for first,second,hold,face,brake in itertools.product([16075,16076,16077],[16134,16135],[24,25,26],['.L......','RL......'],[16156,16157,16158]):
  m={f:p[f-1][:7]+'.'for f in range(16071,16164)}
  for j,n in [(first,32),(second,hold)]:
   for f in range(j,j+n):m[f]=m[f][:7]+'A'
  m[16134]='..'+m[16134][2:];m[second-1]=face[:7]+m[second-1][7]
  m[16157]='..'+m[16157][2:];m[brake]='.L'+m[brake][2:]
  for f in range(16180,16189):m[f]='R.....B.'if f<16183 else'........'
  m[16183]='..D.....'
  trials.append(dict(id=f'face-f{first}-j{second}-h{hold}-{face.replace(".","")}-b{brake}',edits=compress(m)))
 assert len(trials)==110
 return dict(branch_frame=16070,end_frame=16420,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.write_text(json.dumps(generate(),indent=2)+'\n')
