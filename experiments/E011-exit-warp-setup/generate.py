#!/usr/bin/env python3
"""Bounded E011 clip approach and combined activation/return input grids."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASELINE='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
TARGET={'0x075f':3,'0x075c':0,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x006d':0}
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def pads_for(movie):
 raw=movie.read_bytes();assert hashlib.sha256(raw).hexdigest()==BASELINE
 return [l.split(b'|')[2].decode() for l in raw.splitlines() if l.startswith(b'|')]
def approach(pads,jump,hold,brake,contact):
 m={f:pads[f-1] for f in range(3505,3612)}
 for f in range(3509,3528):m[f]='........'
 for f in range(jump,jump+hold):m[f]='.......A'
 m[3549]='........';m[brake]=m[brake][0]+'L'+m[brake][2:]
 for f in (3579,3583):m[f]=m[f][:-1]+'.'
 for f in (3579+contact,3583+contact):m[f]=m[f][:-1]+'A'
 return m
def initial(movie):
 pads=pads_for(movie);trials=[dict(id='noop',edits=[])]
 for jump in range(3505,3514):
  for hold in (14,18,19,20,24):
   for brake in range(3547,3552):
    for contact in (-1,0,1):
     m=approach(pads,jump,hold,brake,contact)
     if (jump,hold,brake,contact)==(3509,19,3549,0):assert all(pads[f-1]==b for f,b in m.items())
     trials.append(dict(id=f'j{jump}-h{hold}-b{brake}-c{contact+1}',edits=compress(m)))
 return trials
def followup(movie):
 pads=pads_for(movie);trials=[dict(id='noop',edits=[])]
 for approach_hold in (18,19,20):
  for turn_delta in range(-1,4):
   for hop_delta in range(-2,5):
    for hop_hold in (4,6):
     for down_delta in range(-2,7):
      m=approach(pads,3509,approach_hold,3549,0)
      for f in range(3700,3791):m[f]='........'
      turn=3706+turn_delta;hop=3738+hop_delta
      m[turn-3]='R.....B.';m[turn-2]='R.......';m[turn-1]='R.......';m[turn]='RL......'
      for f in range(turn+1,turn+6):m[f]='.L.....A'
      for f in range(turn+6,hop-2):m[f]='.L......'
      m[hop-2]='.L....B.';m[hop-1]='R.......'
      for f in range(hop,hop+hop_hold):m[f]='.L.....A'
      for f in range(hop+hop_hold,hop+9):m[f]='.L......'
      m[3766+down_delta]='..D.....'
      if (approach_hold,turn_delta,hop_delta,hop_hold,down_delta)==(19,0,0,6,0):assert all(pads[f-1]==b for f,b in m.items())
      trials.append(dict(id=f'a{approach_hold}-t{turn_delta+1}-j{hop_delta+2}-h{hop_hold}-d{down_delta+2}',edits=compress(m)))
 return trials
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--movie',type=Path,default=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2');p.add_argument('--out',type=Path,required=True);p.add_argument('--horizon',type=int,default=4100)
 p.add_argument('--phase',choices=['initial','followup'],default='initial')
 a=p.parse_args();ts=initial(a.movie) if a.phase=='initial' else followup(a.movie)
 if a.phase=='initial':
  config=dict(branch_frame=3500,end_frame=a.horizon,trials=ts)
  if a.horizon>=3981:config['target']=TARGET
  a.out.parent.mkdir(parents=True,exist_ok=True)
  with a.out.open('x') as f:f.write(json.dumps(config,indent=2)+'\n')
 else:
  a.out.mkdir(parents=True,exist_ok=False)
  for start in range(0,len(ts),800):
   batch=ts[start:start+800]
   if start:batch=[dict(id='noop',edits=[])]+batch
   config=dict(branch_frame=3500,end_frame=4100,target=TARGET,trials=batch)
   (a.out/f'batch-{start//800+1:02}.json').write_text(json.dumps(config,indent=2)+'\n')
 print(f'Generated {len(ts)} trials')
