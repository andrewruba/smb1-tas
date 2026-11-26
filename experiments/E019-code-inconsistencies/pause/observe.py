#!/usr/bin/env python3
import argparse,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);run=a.run.resolve();worker=Path(__file__).with_suffix('.lua');runner=ROOT/'external/nesl/build/nesl';m=json.loads((run/'run.json').read_text());assert m['status']=='complete';assert sha(runner)==m['hashes_sha256']['runner']
with (out/'runner.log').open('w') as f:subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_HARNESS_JOB=str(run/'job.lua'),SMB1_EFFECT_OUT=str(out)),stdout=f,stderr=subprocess.STDOUT,check=True,timeout=240)
(out/'measurement.json').write_text(json.dumps(dict(status='complete',run_sha256=sha(run/'run.json'),worker_sha256=sha(worker),driver_sha256=sha(Path(__file__)),hashes={p.name:sha(p) for p in out.glob('*.csv')},note='Read-only replay of already-counted input entries; game-frame subtracts observed paused frames, not a timing score.'),indent=2)+'\n')
