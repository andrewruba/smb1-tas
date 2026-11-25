#!/usr/bin/env python3
"""Read-only effect observations for an existing E012 harness run."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);run=a.run.resolve();worker=Path(__file__).with_suffix('.lua');runner=ROOT/'external/nesl/build/nesl'
 manifest=json.loads((run/'run.json').read_text());assert manifest['status']=='complete';assert sha(runner)==manifest['hashes_sha256']['runner']
 with (out/'runner.log').open('w') as f:subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_HARNESS_JOB=str(run/'job.lua'),SMB1_EFFECT_OUTPUT=str(out/'effects.csv')),stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
 (out/'measurement.json').write_text(json.dumps(dict(status='complete',source_run=str(run),source_run_sha256=sha(run/'run.json'),worker_sha256=sha(worker),driver_sha256=sha(Path(__file__)),effects_sha256=sha(out/'effects.csv'),horizon='100 frames after branch; first-entry sample and observed states; not instruction-level execution trace'),indent=2)+'\n')
