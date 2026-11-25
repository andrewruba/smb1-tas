#!/usr/bin/env python3
import argparse,itertools,json
from pathlib import Path
from generate import pads,compress,TARGET
from run_top import generate as top

def generate():
 p=pads();anchor=next(t for t in top()['trials']if t['id']=='top-f0-c0-s16180-d16183');trials=[dict(id='noop',edits=[]),dict(id='near-miss',edits=anchor['edits'])]
 for start,long,switch in itertools.product(range(16158,16164),[0,1],range(16179,16182)):
  m={f:'R'+p[f-1][1:]for f in range(start,16164 if long else start+1)}
  m.update({f:'R.....B.'if f<16183 else'........'for f in range(switch,16189)});m[16183]='..D.....'
  trials.append(dict(id=f'restore-s{start}-long{long}-run{switch}',edits=compress(m)))
 assert len(trials)==38
 return dict(branch_frame=16140,end_frame=16420,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.write_text(json.dumps(generate(),indent=2)+'\n')
