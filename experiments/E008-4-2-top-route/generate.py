#!/usr/bin/env python3
"""Reconstruct the cited top route on R000, then vary bounded residual setups."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
REF='51c8d2f9e3bf868787f3a9ecbec8211390c0f43fe7bcc7e851241d2561772384'
def pads(path,sha=None):
 raw=path.read_bytes()
 if sha:assert hashlib.sha256(raw).hexdigest()==sha
 return [l.split('|')[2] for l in raw.decode().splitlines() if l.startswith('|')]
def compress(m):
 out=[]
 for f,p in sorted(m.items()):
  if out and out[-1]['frame']+out[-1]['length']==f and out[-1]['buttons']==p:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=p))
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 baseline=pads(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2',BASE);ref=pads(ROOT/'local/experiments/E008/reference/SuperMarioBros-LightSpike.fm2',REF)
 trials=[dict(id='noop',edits=[])]
 for shift in range(-2,3):
  m={f:ref[f-1+shift] for f in range(6585,7176)}
  trials.append(dict(id=f'transplant-shift{shift:+d}'.replace('+','p').replace('-','m'),edits=compress(m)))
 config=dict(branch_frame=6584,end_frame=8000,target={'0x075f':7,'0x075c':0,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':48,'0x0751':0},trials=trials)
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(config,indent=2)+'\n')
