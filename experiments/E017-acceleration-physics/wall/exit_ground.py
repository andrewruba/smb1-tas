#!/usr/bin/env python3
import argparse,itertools,json
from pathlib import Path
from generate import compress
from exit_hop import TARGET
MASKS=['........','R.......','.L......','RL......','......B.','R.....B.','.L....B.','RL....B.','..D.....','R.D.....','.LD.....','RLD.....']
def generate(part):
 trials=[]
 for codes in itertools.product(range(len(MASKS)),repeat=3):
  m={3587+i:MASKS[c]for i,c in enumerate(codes)};m.update({f:'R.....B.'for f in range(3590,3636)})
  trials.append(dict(id='ground-'+ '-'.join(map(str,codes)),edits=compress(m)))
 trials=[dict(id='noop',edits=[])]+trials[part*864:(part+1)*864];assert len(trials)==865
 return dict(branch_frame=3585,end_frame=4050,target=TARGET,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--part',type=int,choices=[0,1],required=True);a=p.parse_args();a.out.write_text(json.dumps(generate(a.part),indent=2)+'\n')
