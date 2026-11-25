#!/usr/bin/env python3
"""Aggregate the staged earlier-speed arm without claiming a run improvement."""
import csv,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];LOCAL=ROOT/'local/experiments/E015'
RUNS=['speed-initial-001','speed-initial-002','speed-repair-001','speed-repair-002','speed-fine-001','speed-fine-002','speed-fine-003','speed-ground-001','speed-ground-002','speed-ground-003','speed-compose-001','speed-landing-001','speed-velocity-001','speed-chain-001','speed-chain-002','speed-fast-001','speed-fast-002','speed-high-001','speed-low-001','speed-low-repair-001','speed-low-history-002','speed-low-compose-001','speed-low-compose-002','speed-low-cross-001','speed-low-cross-002','speed-low-cross-003']
OBS=['speed-compose-observed-001','speed-velocity-observed-001','speed-fast-observed-001','speed-fast-observed-002','speed-high-observed-001','speed-low-repair-observed-001','speed-low-compose-observed-001','speed-low-compose-observed-002','speed-low-cross-observed-001','speed-low-cross-observed-002','speed-low-cross-observed-003']
CHAIN_OBS=['speed-chain-observed-001','speed-chain-observed-002','speed-low-observed-001','speed-low-history-observed-002']
PROBES=['speed-contact-probe-001','speed-early-ground-probe-001','speed-ground-contact-probe-001','speed-ground20-probe-002','speed-early-exit-probe-001','speed-repaired-landing-probe-001','speed-fast-probe-001','speed-fast-probe-002','speed-fast-probe-003','speed-low-probe-001','speed-low-direction-probe-001','speed-low-ground-probe-001','speed-skip-ground-probe-001']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 runs=[];screen=[];hashes=set()
 for name in RUNS:
  folder=LOCAL/name;m=json.loads((folder/'run.json').read_text());assert m['status']=='complete'
  rows=read(folder/'observations.csv');noop=next(r for r in rows if r['trial_id']=='noop');assert noop['ram_hex']==rows[0]['ram_hex'];assert m['candidate_sha256']['noop.fm2']==m['hashes_sha256']['movie']
  assert len(rows)==len(m['config']['trials'])+1
  hashes.update(m['candidate_sha256'].values())
  for r in rows[1:]:
   b=bytes.fromhex(r['ram_hex']);screen.append(dict(batch=name,trial_id=r['trial_id'],horizon=m['config']['end_frame'],movie_sha256=m['candidate_sha256'][r['trial_id']+'.fm2'],world=b[0x75f],level=b[0x75c],mode=b[0x770],task=b[0x772],engine=b[0xe],state=b[0x1d],x=b[0x6d]*256+b[0x86]+b[0x400]/256,y=b[0xce],y_page=b[0xb5],x_speed=b[0x57],side_timer=b[0x785],ram_sha256=hashlib.sha256(b).hexdigest()))
  runs.append(dict(name=name,entries=len(m['config']['trials']),branch=m['config']['branch_frame'],horizon=m['config']['end_frame'],source=m['source'],hashes=m['hashes_sha256'],run_sha256=sha(folder/'run.json'),results_sha256=sha(folder/'results.csv'),restoration='passed'))
 observers=[];events=[];checks=[]
 for name in OBS:
  folder=LOCAL/name;m=json.loads((folder/'observation.json').read_text());assert m['status']=='complete'
  for f,d in m['outputs_sha256'].items():assert sha(folder/f)==d
  observers.append(dict(folder=name,manifest=m));events.extend(dict(batch=name,**r) for r in read(folder/'events.csv'))
  selected={'baseline','noop','s2-rb-g4','s3-neutral-g4','s2-rb-g8','s2-rb-g9','j12100-h9-a-s12142-n9','h8-s12140-n16','h16-s12136-n12','p12038-h6-j12136-n12','p12038-h7-j12136-n12'}
  checks.extend(dict(batch=name,**r) for r in read(folder/'checkpoints.csv') if r['trial_id'] in selected)
 chain_rows=[];chain_checks=[]
 for name in CHAIN_OBS:
  folder=LOCAL/name;m=json.loads((folder/'observation.json').read_text());assert m['status']=='complete'
  for f,d in m['outputs_sha256'].items():assert sha(folder/f)==d
  observers.append(dict(folder=name,manifest=m));chain_rows.extend(dict(batch=name,**r) for r in read(folder/'summary.csv'))
  chain_checks.extend(dict(batch=name,**r) for r in read(folder/'checkpoints.csv') if r['trial_id'] in {'baseline','noop','base-j12038-h1-a-l0','p12038-h6-j12091-n16','p12038-h7-j12091-n16'})
 probes=[]
 for name in PROBES:
  folder=LOCAL/name;m=json.loads((folder/'probe.json').read_text());assert m['status']=='complete' and sha(folder/'trace.csv')==m['trace_sha256'];probes.append(dict(folder=name,manifest=m))
 summary=dict(entries=sum(r['entries'] for r in runs),distinct_movie_hashes=len(hashes),runs=runs,observers=observers,probes=probes,scripts_sha256={p.name:sha(p) for p in HERE.iterdir() if p.suffix in {'.py','.lua'}},movies_sha256={p.name:sha(p) for p in (HERE/'candidates').glob('*.fm2')},note='Input entries include repeated/no-op controls and successive horizons. Probes and observers are separate verification. Endpoint normal-engine status alone does not prove future survival. Independent FCEUX validation of early-chain-landing is owned and catalogued by root. No full-run saving claimed in this arm.')
 assert summary['entries']==16947
 (HERE/'run-summary.json').write_text(json.dumps(summary,indent=2)+'\n');write(HERE/'screening.csv',screen);write(HERE/'selected-checkpoints.csv',checks);write(HERE/'bill-events.csv',events);write(HERE/'chain-summary.csv',chain_rows);write(HERE/'chain-checkpoints.csv',chain_checks)
 print(summary['entries'],'entries;',len(hashes),'distinct movies; all run, observer and probe hashes passed.')
if __name__=='__main__':main()
