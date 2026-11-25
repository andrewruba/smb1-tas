#!/usr/bin/env python3
"""Compose distinct viable earlier prefixes with downstream pipe and Goomba jumps."""
import argparse,hashlib,json
from pathlib import Path
from generate import ROOT,SHA,compress
HERE=Path(__file__).resolve().parent
SEEDS=[('r000',ROOT/'movies/reference/happylee-smb-warps-1715M.fm2',SHA),('early',HERE/'candidates/earlier-exit-jump.fm2','5cf1a7658d91af042aec29833ff86426361715bd2a6772e0922998367a86dd3e'),('brake',HERE/'candidates/different-brake-contact.fm2','4cf30b9cce96c0ffa0c1812ab6e08ab396d3b68db8806b443778e8d56f202c75'),('late',HERE/'candidates/later-middle-jump.fm2','a9f3158423c44ff7c2e54f00b6914abf734d40d60d71903cd6f506fa0fd5006d')]
def generate():
 base=[s.split('|')[2] for s in SEEDS[0][1].read_text().splitlines() if s.startswith('|')];trials=[dict(id='noop',edits=[])]
 for name,path,digest in SEEDS:
  raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==digest
  pads=[s.split('|')[2] for s in raw.decode().splitlines() if s.startswith('|')]
  for j1 in range(12037,12041):
   for j2 in range(12101,12104):
    for h2 in [11,13,15,17,19]:
     for h3 in [4,8,9]:
      m={f:pads[f-1] for f in range(11911,12155)}
      for start,hold in [(12039,1),(12102,13),(12145,4)]:
       for f in range(start,start+hold):m[f]=m[f][:7]+'.'
      for start,hold in [(j1,1),(j2,h2),(12145,h3)]:
       for f in range(start,start+hold):m[f]=m[f][:7]+'A'
      m={f:b for f,b in m.items() if b!=base[f-1]}
      trials.append(dict(id=f'{name}-j{j1}-k{j2}-h{h2}-g{h3}',edits=compress(m)))
 assert len(trials)==721
 return dict(branch_frame=11910,end_frame=12280,trials=trials)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();c=generate();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
 print(len(c['trials']),'explicit entries')
