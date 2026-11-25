#!/usr/bin/env python3
"""Read-only earlier cannon/enemy history on unchanged harness trials."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--timeout',type=int,default=240);a=p.parse_args();run=a.run.resolve();out=a.out.resolve();m=json.loads((run/'run.json').read_text());assert m['status']=='complete';runner=ROOT/'external/nesl/build/nesl';worker=Path(__file__).with_suffix('.lua');assert sha(runner)==m['hashes_sha256']['runner'];out.mkdir(parents=True,exist_ok=False)
 with (out/'runner.log').open('w') as log:subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_HARNESS_JOB=str(run/'job.lua'),SMB1_HISTORY_OUT=str(out)),stdout=log,stderr=subprocess.STDOUT,timeout=a.timeout,check=True)
 assert (out/'complete.txt').read_text()=='ok\n'
 d=dict(status='complete',source_run=str(run),source_run_sha256=sha(run/'run.json'),job_sha256=sha(run/'job.lua'),driver_sha256=sha(Path(__file__)),worker_sha256=sha(worker),runner_sha256=sha(runner),outputs_sha256={x.name:sha(x) for x in out.glob('*.csv')},note='Read-only after-frame enemy transitions and checkpoints; baseline summary/RAM/events/checkpoints replay match. Blank death does not prove future survival. First-Bill diagnostics refer to original early slot2 Bill and do not identify final useful Bill.')
 (out/'observation.json').write_text(json.dumps(d,indent=2)+'\n');print('Observed',len(m['config']['trials']),'entries')
