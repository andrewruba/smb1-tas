#!/usr/bin/env python3
import argparse,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--end',type=int,default=6843);a=p.parse_args();run=a.run.resolve();out=a.out.resolve();m=json.loads((run/'run.json').read_text());assert m['status']=='complete';out.mkdir(parents=True,exist_ok=False);runner=ROOT/'external/nesl/build/nesl';worker=Path(__file__).with_suffix('.lua');assert sha(runner)==m['hashes_sha256']['runner']
 with(out/'runner.log').open('w')as f:subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_HARNESS_JOB=str(run/'job.lua'),E028_TRANSITION_OUT=str(out),E028_TRANSITION_END=str(a.end)),stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
 assert(out/'complete.txt').read_text()=='ok\n'
 report=dict(status='complete',source_run=str(run),source_run_sha256=sha(run/'run.json'),job_sha256=sha(run/'job.lua'),driver_sha256=sha(Path(__file__)),worker_sha256=sha(worker),runner_sha256=sha(runner),end_frame=a.end,outputs_sha256={f.name:sha(f)for f in out.glob('*.csv')},note='Read-only exact input replay to diagnostic horizon; initial RAM/counter restoration and full baseline trace/RAM repeat pass. No new trials or memory writes.')
 (out/'observation.json').write_text(json.dumps(report,indent=2)+'\n');print('observed',len(m['config']['trials']))
