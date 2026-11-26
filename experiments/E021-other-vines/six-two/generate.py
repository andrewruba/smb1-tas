#!/usr/bin/env python3
"""Generate committed finite controller families for the E021 6-2 vine."""
import argparse
import itertools
import json
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('family', choices=['contact', 'height', 'earlier', 'fall', 'continue', 'repair', 'align', 'brake'])
p.add_argument('--out',type=Path,required=True)
p.add_argument('--part',type=int,choices=[0,1])
p.add_argument('--seed',type=int,choices=[7,11,12])
a=p.parse_args()
trials=[{'id':'noop','edits':[]}]
if a.family == 'contact':
    for frame in [42811,42812,42813]:
        for bits in range(64):
            mask=''.join(c if bits&(1<<i) else '.' for i,c in enumerate('RLDU'))+'..'+('B' if bits&16 else '.')+('A' if bits&32 else '.')
            trials.append({'id':f'contact-f{frame}-m{bits:02d}','edits':[{'frame':frame,'length':1,'buttons':mask}]})
    c={'branch_frame':42810,'end_frame':44400,'trials':trials}
elif a.family == 'height':
    for direction, pre in [('u','...U....'),('d','..D.....'),('n','........')]:
        for delay in range(0,33,2):
            for name, mask in [('lr','RL......'),('ldr','RLD.....'),('lrud','RLDU....'),('r','R.......')]:
                start=42812+delay
                edits=[]
                if delay:edits.append({'frame':42812,'length':delay,'buttons':pre})
                edits.append({'frame':start,'length':1,'buttons':mask})
                edits.append({'frame':start+1,'length':43450-start,'buttons':'R.....B.'})
                trials.append({'id':f'height-{direction}{delay:02d}-{name}','edits':edits})
    c={'branch_frame':42811,'end_frame':43450,'trials':trials}
elif a.family == 'earlier':
    for jump in range(42807,42813):
        for bits in range(32):
            pre=''.join(c if bits&(1<<i) else '.' for i,c in enumerate('RLDU'))+'..'+('B' if bits&16 else '.')+'.'
            for name, mask in [('a','.......A'),('ra','R......A'),
                               ('rba','R.....BA'),('lrba','RL....BA')]:
                edits=[{'frame':jump-1,'length':1,'buttons':pre},
                       {'frame':jump,'length':1,'buttons':mask},
                       {'frame':jump+1,'length':1,'buttons':'..D.....'},
                       {'frame':jump+2,'length':1,'buttons':'RLD.....'},
                       {'frame':jump+3,'length':1,'buttons':'..D.....'}]
                trials.append({'id':f'earlier-j{jump}-m{bits:02d}-{name}','edits':edits})
    c={'branch_frame':42805,'end_frame':42900,'trials':trials}
elif a.family == 'continue':
    masks={'r':'R.......','rb':'R.....B.','n':'........','b':'......B.'}
    for names in [('r','r','r','n'),('r','r','r','b'),('r','r','rb','n')]:
        trials.append({'id':'fall-'+'-'.join(names),'edits':[
            {'frame':42814+i,'length':1,'buttons':masks[name]} for i,name in enumerate(names)]})
    c={'branch_frame':42813,'end_frame':44400,'trials':trials}
elif a.family == 'repair':
    for hold in range(4,13):
        for jump in range(43043,43048):
            edits=[{'frame':43008,'length':hold,'buttons':'......BA'},
                   {'frame':43008+hold,'length':18-hold,'buttons':'......B.'}]
            if jump>43043:edits.append({'frame':43043,'length':jump-43043,'buttons':'......B.'})
            edits.extend([{'frame':jump,'length':1,'buttons':'..D...BA'},
                          {'frame':jump+1,'length':31,'buttons':'......BA'},
                          {'frame':jump+32,'length':43081-jump-32,'buttons':'......B.'}])
            trials.append({'id':f'repair-h{hold:02d}-j{jump}','edits':edits})
    c={'branch_frame':43006,'end_frame':44400,'trials':trials}
elif a.family == 'align':
    if a.seed is None:p.error('align requires --seed 7, 11 or 12')
    parent=Path(__file__).resolve().parents[3]/f'local/experiments/E021/six-two-repair-001/candidates/repair-h{a.seed:02d}-j43046.fm2'
    masks=[line.split('|')[2] for line in parent.read_text().splitlines() if line.startswith('|')]
    for offset in range(-4,5):
        start=43081;current=masks[start+offset-1];edits=[]
        for frame in range(start+1,44402):
            value=masks[frame+offset-1] if frame<=44400 else None
            if value!=current:
                edits.append({'frame':start,'length':frame-start,'buttons':current})
                start,current=frame,value
        sign='m' if offset<0 else 'p'
        trials.append({'id':f'align-h{a.seed:02d}-{sign}{abs(offset)}','edits':edits})
    c={'branch_frame':43080,'end_frame':44400,'trials':trials}
elif a.family == 'brake':
    for start in range(43032,43046):
        for hold in range(1,4):
            if start+hold>43046:continue
            trials.append({'id':f'brake-f{start}-r{hold}','edits':[
                {'frame':start,'length':1,'buttons':'.L....B.'},
                {'frame':start+1,'length':hold,'buttons':'R.....B.'}]})
    c={'branch_frame':43030,'end_frame':44400,'trials':trials}
else:
    if a.part is None:p.error('fall requires --part 0 or 1')
    choices=[('r','R.......'),('rb','R.....B.'),('n','........'),
             ('b','......B.'),('l','.L......'),('lrb','RL....B.')]
    first=choices[:3] if a.part==0 else choices[3:]
    for sequence in itertools.product(first,choices,choices,choices):
        trials.append({'id':'fall-'+'-'.join(v[0] for v in sequence),
            'edits':[{'frame':42814+i,'length':1,'buttons':v[1]} for i,v in enumerate(sequence)]})
    c={'branch_frame':42813,'end_frame':42960,'trials':trials}
a.out.parent.mkdir(parents=True,exist_ok=True)
with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
print(json.dumps({'family':a.family,'explicit_entries':len(trials)}))
