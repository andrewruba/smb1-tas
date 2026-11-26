#!/usr/bin/env python3
"""Controller-only height/release grids from observed right-side attachments."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('level',choices=['three-one','five-two']);p.add_argument('--high',action='store_true');p.add_argument('--out',type=Path,required=True);a=p.parse_args()
branch,end={'three-one':(18600,19100),'five-two':(35631,36150)}[a.level]
trials=[{'id':'noop','edits':[]}]
preps=[('n',0,'........')]+[('u',n,'...U....') for n in range(1,17)]+[('d',n,'..D.....') for n in range(1,25)]+[('ud',n,'..DU....') for n in range(2,17,2)]
if a.high:
 assert a.level=='five-two'
 preps=[('u',n,'...U....') for n in [18,20,24,32,48,64]]
for name,duration,mask in preps:
 for pulse,buttons in ([('r','R.......'),('lr','RL......'),('lrud','RLDU....')] if a.high else [('r','R.......'),('lr','RL......'),('ldr','RLD.....'),('lrud','RLDU....')]):
  start=branch+4+duration
  edits=[{'frame':branch+1,'length':1,'buttons':'........'}, {'frame':branch+2,'length':1,'buttons':'.L......'}, {'frame':branch+3,'length':1,'buttons':'........'}]
  if duration:edits.append({'frame':branch+4,'length':duration,'buttons':mask})
  edits.extend([{'frame':start,'length':1,'buttons':buttons},{'frame':start+1,'length':end-start,'buttons':'R.....B.'}])
  trials.append({'id':f'place-{name}{duration:02d}-{pulse}','edits':edits})
with a.out.open('x') as f:json.dump(dict(branch_frame=branch,end_frame=end,trials=trials),f,indent=2);f.write('\n')
print(len(trials))
