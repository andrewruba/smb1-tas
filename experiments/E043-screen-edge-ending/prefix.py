#!/usr/bin/env python3
"""Observe the exact failed donor job from original power-on; no input changes."""
import argparse,hashlib,importlib.util,json,os,subprocess
from datetime import datetime,timezone
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    definition=json.loads((HERE/'prefix-definition.json').read_text())
    for path,digest in definition['files_sha256'].items():assert sha(ROOT/path)==digest,path
    plan=json.loads((HERE/'prefix-plan.json').read_text());source=ROOT/plan['source_run'];original=json.loads((source/'observation.json').read_text())
    assert original['status']=='failed' and original['parent']=='donor' and original['end_frame_bound']==13000
    assert sha(source/'job.lua')==original['job_sha256']
    spec=importlib.util.spec_from_file_location('e043_prefix_harness',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    if a.check:print(f"{len(definition['files_sha256'])} prefix pins and original failed job checked; no gameplay.");return
    assert a.out;out=a.out.resolve();assert out.parent==ROOT/'local/experiments/E043';out.mkdir(parents=True,exist_ok=False)
    report=dict(status='running',source=h.git_provenance(),created_at=datetime.now(timezone.utc).isoformat(),source_run=plan['source_run'],source_manifest_sha256=sha(source/'observation.json'),job_sha256=sha(source/'job.lua'),definition_sha256=sha(HERE/'prefix-definition.json'),end_frame_bound=13000,changed_input_histories=0,explicit_unchanged_prefix_reobservations=1,automatic_repeats=0)
    try:
        with (out/'runner.log').open('w')as log:
            subprocess.run([str(ROOT/'external/nesl/build/nesl'),str(HERE/'prefix.lua')],env=dict(os.environ,E043_JOB=str(source/'job.lua'),E043_OUT=str(out)),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=240)
        assert(out/'complete.txt').read_text()=='ok\n'
        report.update(status='complete',outputs_sha256={p.name:sha(p) for p in out.iterdir()if p.name!='observation.json'})
    except Exception as error:report.update(status='failed',error=str(error));raise
    finally:(out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(status=report['status'],unchanged_prefix_frames=13000,changed_input_histories=0)))
if __name__=='__main__':main()
