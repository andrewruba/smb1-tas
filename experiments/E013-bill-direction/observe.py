#!/usr/bin/env python3
"""Observe final-cannon events in an existing E013 job; no game RAM writes."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();run=a.run.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
 meta=json.loads((run/'run.json').read_text());assert meta['status']=='complete'
 runner=ROOT/'external/nesl/build/nesl';worker=Path(__file__).with_suffix('.lua');assert sha(runner)==meta['hashes_sha256']['runner']
 with (out/'runner.log').open('w') as f:subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_HARNESS_JOB=str(run/'job.lua'),SMB1_BILL_OUT=str(out)),stdout=f,stderr=subprocess.STDOUT,check=True,timeout=240)
 assert (out/'complete.txt').read_text()=='ok\n'
 m=dict(status='complete',source_run=str(run),source_run_sha256=sha(run/'run.json'),job_sha256=sha(run/'job.lua'),driver_sha256=sha(Path(__file__)),worker_sha256=sha(worker),runner_sha256=sha(runner),outputs_sha256={f.name:sha(f) for f in out.glob('*.csv')},note='Read-only after-frame observations; acceptance requires observed flying state1 and direction1/2, not merely allocation. Same inputs as source run; restoration controls passed.')
 (out/'observation.json').write_text(json.dumps(m,indent=2)+'\n');print('Observed',len(meta['config']['trials']),'trials:',out)
