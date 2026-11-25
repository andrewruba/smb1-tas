#!/usr/bin/env python3
import argparse,itertools,json
from pathlib import Path
from generate import pads,compress
TARGET={'0x075f':3,'0x075c':0,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':194,'0x0751':6,'0x006d':0}
def generate(initial=False):
 p=pads();trials=[dict(id='noop',edits=[])]
 for start,hold,mode,end in itertools.product(range(3587,3592),range(1,7),['R.......','R.....B.','RL......','RL....B.'],[3599,3604,3609,3614]):
  m={f:mode for f in range(start,end+1)}
  for f in range(start,start+hold):m[f]=m[f][:7]+'A'
  trials.append(dict(id=f'hop-j{start}-h{hold}-{mode.replace(".","")}-e{end}',edits=compress(m)))
 assert len(trials)==481
 target=dict(TARGET)
 if initial:target.pop('0x006d');target['0x0750']=0;target['0x0751']=0
 return dict(branch_frame=3585,end_frame=4050,target=target,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--initial-target',action='store_true');a=p.parse_args();a.out.write_text(json.dumps(generate(a.initial_target),indent=2)+'\n')
