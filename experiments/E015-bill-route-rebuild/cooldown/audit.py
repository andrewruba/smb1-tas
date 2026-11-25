#!/usr/bin/env python3
"""Audit the temporary extra cannon timer tick and its later cancellation."""
import csv,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];LOCAL=ROOT/'local/experiments'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,r):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(r[0]),lineterminator='\n');w.writeheader();w.writerows(r)
def main():
 folder=LOCAL/'E015/cooldown-brake-001';meta=json.loads((folder/'run.json').read_text());assert meta['status']=='complete' and len(meta['config']['trials'])==419
 raw=rows(folder/'observations.csv');assert len(raw)==420;noop=next(r for r in raw if r['trial_id']=='noop');assert raw[0]['ram_hex']==noop['ram_hex']
 assert meta['candidate_sha256']['noop.fm2']==meta['hashes_sha256']['movie']
 screen=[]
 for r in raw:
  b=bytes.fromhex(r['ram_hex']);screen.append(dict(trial_id=r['trial_id'],x=b[0x6d]*256+b[0x86]+b[0x400]/256,y=b[0xce],state=b[0x1d],engine=b[14],speed=b[0x57],cannon1_timer=b[0x47e],cannon3_timer=b[0x480],slot2_id=b[0x18],slot2_direction=b[0x48],ram_sha256=hashlib.sha256(b).hexdigest(),movie_sha256=meta['candidate_sha256'].get(r['trial_id']+'.fm2',meta['hashes_sha256']['movie'])))
 checks=[];traces=[];frames={12030,12052,12053,12054,12059,12062,12082,12083,12085,12086,12090,12091,12092,12093,12094,12095,12096,12097,12098,12099,12100,12101,12105,12131,12133,12137,12140,12148,12149}
 for name,relative in [('baseline','E010/baseline-probe-001'),('larger-brake','E015/cooldown-brake-probe-001'),('retained-delay','E015/cooldown-brake-probe-002')]:
  path=LOCAL/relative;p=json.loads((path/'probe.json').read_text());assert p['status']=='complete' and sha(path/'trace.csv')==p['trace_sha256'];traces.append(dict(name=name,folder=str(path),manifest=p))
  for r in rows(path/'trace.csv'):
   if int(r['frame']) not in frames:continue
   checks.append(dict(trace=name,frame=r['frame'],mario_x=int(r['x_page'])*256+int(r['x'])+int(r['x_sub'])/256,mario_y=r['y'],speed=r['x_speed'],camera_x=int(r['camera_page'])*256+int(r['camera_x']),cannon1_timer=r['cannon_timer1'],cannon3_timer=r['cannon_timer3'],cannon3_x=int(r['cannon_page3'])*256+int(r['cannon_x3']),slot0_flag=r['enemy_flag0'],slot0_id=r['enemy_id0'],slot1_flag=r['enemy_flag1'],slot1_id=r['enemy_id1'],slot2_flag=r['enemy_flag2'],slot2_id=r['enemy_id2'],slot2_direction=r['enemy_dir2'],slot0_selection=int(r['rng1'])&7,slot1_selection=int(r['rng2'])&7,slot2_selection=int(r['rng3'])&7))
 write(HERE/'screening.csv',screen);write(HERE/'timing-checkpoints.csv',checks)
 result=dict(status='complete',entries=419,distinct_movie_hashes=len(set(meta['candidate_sha256'].values())),run=str(folder),run_sha256=sha(folder/'run.json'),config_sha256=sha(LOCAL/'E015/cooldown-brake-001.json'),source=meta['source'],hashes=meta['hashes_sha256'],traces=traces,source_sha256=sha(ROOT/'external/smb1-disassembly/src/prg.asm'),scripts_sha256={p.name:sha(p) for p in HERE.glob('*.py')},selected_movie_sha256=sha(HERE/'candidates/transient-extra-tick.fm2'),outputs_sha256={p.name:sha(p) for p in HERE.glob('*.csv')},result='Slot0 piranha delay preserves one record1 timer tick at12053, but delayed Goomba1 spawn leaves slot1 free for a compensating decrement12098. No entry retains timer4 at12105. A transient Bill12097 would require record3 timer0; observed before value is6. No earlier rightward Bill or run improvement claimed.')
 (HERE/'run-summary.json').write_text(json.dumps(result,indent=2)+'\n');print(result['entries'],'entries;',result['distinct_movie_hashes'],'distinct movies; restoration/probe hashes passed')
if __name__=='__main__':main()
