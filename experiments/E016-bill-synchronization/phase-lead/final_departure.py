#!/usr/bin/env python3
"""Synchronize final departure on the completed half-pixel phase lead."""
import argparse,hashlib,json
from pathlib import Path
from generate import ROOT,TARGET,compress
HERE=Path(__file__).resolve().parent
SEED=HERE/'candidates/phase-lead-complete.fm2'
PARENTS=[('complete','964574a86054eb7550d05fcd41224f9abecdd2a8db33b1915a40d1fc043ced53'),('accelerated','dde553af0ddc3429444eca5fd2b68b96402c2ec1fdb33e4b9f213db7ff686bda')]
def read(p):return [r.split('|')[2] for r in p.read_text().splitlines() if r.startswith('|')]
def generate():
    r000=read(ROOT/'movies/reference/happylee-smb-warps-1715M.fm2');trials=[]
    for label,sha in PARENTS:
      path=SEED if label=='complete' else HERE/'candidates/accelerated-top-parent.fm2'
      assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
      pads=read(path);base={f:pads[f-1] for f in range(12386,12505)}
      trials.append(dict(id='noop' if label=='complete' else 'parent-accelerated',edits=[] if label=='complete' else compress(base)))
      for jump in range(12413,12422):
       for hold in range(1,7):
        for tail in ['original','relative']:
          m=base.copy()
          if tail=='relative':m.update({f:r000[f-(jump-12417)-1] for f in range(jump,12505)})
          for f in range(12411,12435):m[f]=m[f][:7]+'.'
          for f in range(jump,jump+hold):m[f]=m[f][:7]+'A'
          m[jump]='R'+m[jump][1:]
          trials.append(dict(id=f'final-{label}-j{jump}-h{hold}-{tail}',edits=compress(m)))
    assert len(trials)==218
    return dict(branch_frame=12385,end_frame=13400,target=TARGET,trials=trials)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
    print(len(generate()['trials']),'entries')
