#!/usr/bin/env python3
"""Read-only detailed acceleration probe for existing selected ground trials."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();run=a.run.resolve();out=a.out.resolve();m=json.loads((run/'run.json').read_text());assert m['status']=='complete';out.mkdir(parents=True,exist_ok=False)
 runner=ROOT/'external/nesl/build/nesl';worker=Path(__file__).with_suffix('.lua');assert sha(runner)==m['hashes_sha256']['runner']
 with (out/'run.log').open('w') as f:subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_HARNESS_JOB=str(run/'job.lua'),SMB1_RECOVERY_OUT=str(out)),stdout=f,stderr=subprocess.STDOUT,check=True,timeout=60)
 assert (out/'complete.txt').read_text()=='ok\n';metadata=dict(status='complete',source_run=str(run),source_run_sha256=sha(run/'run.json'),job_sha256=sha(run/'job.lua'),driver_sha256=sha(Path(__file__)),worker_sha256=sha(worker),runner_sha256=sha(runner),trace_sha256=sha(out/'trace.csv'),note='Selected existing trials replayed read-only; no additional variations. Baseline trace/RAM restoration passed.')
 (out/'probe.json').write_text(json.dumps(metadata,indent=2)+'\n');print('Physics probe passed')
