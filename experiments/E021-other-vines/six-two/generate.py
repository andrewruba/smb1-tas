#!/usr/bin/env python3
"""Generate committed finite controller families for the E021 6-2 vine."""
import argparse
import json
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('family', choices=['contact'])
p.add_argument('--out',type=Path,required=True)
a=p.parse_args()
trials=[{'id':'noop','edits':[]}]
for frame in [42811,42812,42813]:
    for bits in range(64):
        mask=''.join(c if bits&(1<<i) else '.' for i,c in enumerate('RLDU'))+'..'+('B' if bits&16 else '.')+('A' if bits&32 else '.')
        trials.append({'id':f'contact-f{frame}-m{bits:02d}','edits':[{'frame':frame,'length':1,'buttons':mask}]})
c={'branch_frame':42810,'end_frame':44400,'trials':trials}
a.out.parent.mkdir(parents=True,exist_ok=True)
with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
print(json.dumps({'family':a.family,'explicit_entries':len(trials)}))
