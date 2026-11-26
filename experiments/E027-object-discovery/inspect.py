#!/usr/bin/env python3
"""Summarize observed object behavior; does not emulate or change movies."""
import csv,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def x(b):return b[0x6d]*256+b[0x86]+b[0x400]/256
def camera(b):return b[0x71a]*256+b[0x71c]
def signed(n):return n if n<128 else n-256
def load(path):
 rows={}
 with path.open() as f:
  for r in csv.DictReader(f):rows.setdefault(r['id'],[]).append((int(r['frame']),bytes.fromhex(r['ram_hex'])))
 return rows

def main():
 for name in ['lift','carry','stomp']:
  p=ROOT/'local/experiments/E027'/(name+'-001')
  if not (p/'complete.txt').exists():print(name,'incomplete');continue
  rows=load(p/'trace.csv');seed=bytes.fromhex((p/'branch-ram.hex').read_text());base=rows['baseline'];assert rows['inherited-noop']==base
  result=[]
  for id,rs in rows.items():
   last=seed; firstdeath=None; fast=[]; contacts=[]; bounces=[]; firsthigh=None; pc=[];enemychanges=[]
   for f,b in rs:
    dx=x(b)-x(last)
    if b[0xe] in (0xb,6) and firstdeath is None:firstdeath=f
    if b[0xb5]!=1 and firsthigh is None:firsthigh=f
    if b[0xe]==8 and last[0xe]==8 and 2.5<dx<10:fast.append((f,dx,signed(b[0x57]),signed(b[0x3a1])))
    for i in range(6):
     if b[0xf+i] and 0x24<=b[0x16+i]<=0x2c and b[0x3a2+i]!=255:contacts.append((f,i,b[0x16+i],b[0x3a2+i],b[0xce]))
     if b[0xf+i] and (b[0x16+i],b[0x1e+i])!=(last[0x16+i],last[0x1e+i]):enemychanges.append((f,i,last[0x16+i],last[0x1e+i],b[0x16+i],b[0x1e+i]))
    if signed(last[0x9f])>=0 and signed(b[0x9f])<0:bounces.append((f,signed(b[0x9f]),b[0x1d],b[0x791]))
    if b[0x3a1]:pc.append((f,signed(b[0x3a1])))
    last=b
   b=rs[-1][1];bb=base[-1][1]
   result.append(dict(id=id,final_x=x(b),x_vs_baseline=x(b)-x(bb),final_y=b[0xce],final_y_high=b[0xb5],state=b[0x1d],engine=b[0xe],speed=signed(b[0x57]),camera=camera(b),camera_vs_baseline=camera(b)-camera(bb),firstdeath=firstdeath,firsthigh=firsthigh,platform_contacts=len(contacts),first_contact=contacts[0] if contacts else None,last_contact=contacts[-1] if contacts else None,carry_frames=pc,fast_frames=fast,bounces=bounces,enemychanges=enemychanges))
  (p/'inspection.json').write_text(json.dumps(result,indent=2)+'\n')
  print(name,'baseline',result[0]);print('topX',sorted(result[1:],key=lambda r:r['x_vs_baseline'],reverse=True)[:5]);print('surviving',sum(r['firstdeath'] is None for r in result[1:]),'fast_trials',sum(bool(r['fast_frames']) for r in result[1:]))
if __name__=='__main__':main()
