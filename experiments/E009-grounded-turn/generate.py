#!/usr/bin/env python3
"""Generate E009 grounded reversal / return-hop grids for the unchanged harness."""
import argparse, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASELINE='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
TARGET={'0x075f':7,'0x075c':3,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':0,'0x0750':2,'0x0751':0}
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def generate(movie):
 raw=movie.read_bytes();assert hashlib.sha256(raw).hexdigest()==BASELINE
 pads=[l.split(b'|')[2].decode() for l in raw.splitlines() if l.startswith(b'|')]
 trials=[dict(id='noop',edits=[]),dict(id='remove-turn-hop',edits=[dict(frame=16503,length=5,buttons='.L......')])]
 for brake in range(16490,16497):
  for run in (False,True):
   for pulse in (False,True):
    for hop in range(16512,16537,2):
     for hold in (1,6,12):
      masks={f:'........' for f in range(16483,16591)}
      for f in range(brake,hop-2):masks[f]='.L....B.' if run else '.L......'
      if pulse and brake+11<hop-2:masks[brake+11]='RL....B.' if run else 'RL......'
      masks[hop-2]='.L....B.';masks[hop-1]='R.......'
      for f in range(hop,hop+hold):masks[f]='.L.....A'
      for f in range(hop+hold,hop+9):masks[f]='.L......'
      masks[hop+14]='.L....B.';masks[hop+15]='..D.....'
      trials.append(dict(id=f'b{brake}-B{int(run)}-p{int(pulse)}-j{hop}-h{hold}',edits=compress(masks)))
 return trials
def generate_followup(movie):
 raw=movie.read_bytes();assert hashlib.sha256(raw).hexdigest()==BASELINE
 trials=[dict(id='noop',edits=[])]
 for brake,pulse in ((16492,True),(16494,False)):
  for hop in range(16516,16539,2):
   for hold in (8,10,12,16,20):
    for down_offset in range(16,31,2):
     for down_length in (1,5):
      if down_offset<hold:continue
      masks={f:'........' for f in range(16483,16601)}
      for f in range(brake,hop-2):masks[f]='.L....B.'
      if pulse and brake+11<hop-2:masks[brake+11]='RL....B.'
      masks[hop-2]='.L....B.';masks[hop-1]='R.......'
      for f in range(hop,hop+hold):masks[f]='.L.....A'
      for f in range(hop+hold,hop+down_offset):masks[f]='.L......'
      for f in range(hop+down_offset,hop+down_offset+down_length):masks[f]='..D.....'
      trials.append(dict(id=f'b{brake}-p{int(pulse)}-j{hop}-h{hold}-d{down_offset}-n{down_length}',edits=compress(masks)))
 return trials
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--movie',type=Path,default=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2');p.add_argument('--out',type=Path,required=True);p.add_argument('--phase',choices=['initial','followup'],default='initial')
 a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);ts=generate(a.movie) if a.phase=='initial' else generate_followup(a.movie)
 for start in range(0,len(ts),900):
  batch=ts[start:start+900]
  if start:batch=[dict(id='noop',edits=[])]+batch
  (a.out/f'batch-{start//900+1:02}.json').write_text(json.dumps(dict(branch_frame=16460,end_frame=16850,target=TARGET,trials=batch),indent=2)+'\n')
 print(f'Generated {len(ts)} entries in {(len(ts)+899)//900} batches')
