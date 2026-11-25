#!/usr/bin/env python3
"""Delay the piranha's offscreen erase to preserve an earlier cannon timer tick."""
import argparse,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SEEDS=[('base',ROOT/'movies/reference/happylee-smb-warps-1715M.fm2','66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'),('early',ROOT/'experiments/E015-bill-route-rebuild/speed/candidates/early-chain-landing.fm2','11bde5b614140adc3698080485466323f65dc3cfef50a3b4c5680bbacd6d6605')]
def compress(m):
 out=[]
 for f,b in sorted(m.items()):
  if out and out[-1]['buttons']==b and out[-1]['frame']+out[-1]['length']==f:out[-1]['length']+=1
  else:out.append(dict(frame=f,length=1,buttons=b))
 return out
def generate():
 base=[s.split('|')[2] for s in SEEDS[0][1].read_text().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for name,path,digest in SEEDS:
  raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==digest;pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
  prefix={f:pads[f-1] for f in range(12031,12106)}
  for f in range(12040,12106):prefix[f]='R.....B'+prefix[f][7]
  trials.append(dict(id=name+'-rb-control',edits=compress({f:b for f,b in prefix.items() if b!=base[f-1]})))
  for start in range(12040,12053):
   for length in range(1,9):
    for mode,mask in [('L','.L.....'),('LB','.L....B')]:
     m=prefix.copy()
     for f in range(start,start+length):m[f]=mask+m[f][7]
     trials.append(dict(id=f'{name}-f{start}-n{length}-{mode}',edits=compress({f:b for f,b in m.items() if b!=base[f-1]})))
 assert len(trials)==419
 return dict(branch_frame=12030,end_frame=12105,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'entries')
