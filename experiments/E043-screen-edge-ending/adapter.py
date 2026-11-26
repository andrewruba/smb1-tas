#!/usr/bin/env python3
"""Faithful unchanged power-on movie replay; gate on canonical FCEUX RAM first."""
import argparse,csv,hashlib,importlib.util,json,os,subprocess
from datetime import datetime,timezone
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open()as f:return list(csv.DictReader(f))
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    definition=json.loads((HERE/'adapter-definition.json').read_text())
    for path,digest in definition['files_sha256'].items():assert sha(ROOT/path)==digest,path
    plan=json.loads((HERE/'adapter-plan.json').read_text());source=ROOT/plan['source_run'];reference=ROOT/plan['reference_run']
    original=json.loads((source/'observation.json').read_text());canonical=json.loads((reference/'validation.json').read_text())
    assert original['status']=='failed' and original['parent']=='donor' and original['end_frame_bound']==13000
    assert sha(source/'job.lua')==original['job_sha256']
    assert canonical['status']=='complete' and canonical['original_start'] and canonical['first']==1 and canonical['last']==13000
    assert canonical['new_input_trials']==0 and canonical['hashes']['movie']==original['parent_sha256']
    assert canonical['settings']=={'PAL':0,'NewPPU':0}
    for path,digest in canonical['outputs'].items():assert sha(reference/path)==digest,path
    spec=importlib.util.spec_from_file_location('e043_adapter_harness',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    if a.check:print(f"{len(definition['files_sha256'])} adapter pins; exact original job and canonical reference checked; no gameplay.");return
    assert a.out;out=a.out.resolve();assert out.parent==ROOT/'local/experiments/E043';out.mkdir(parents=True,exist_ok=False)
    report=dict(status='running',source=h.git_provenance(),created_at=datetime.now(timezone.utc).isoformat(),source_run=plan['source_run'],source_manifest_sha256=sha(source/'observation.json'),job_sha256=sha(source/'job.lua'),definition_sha256=sha(HERE/'adapter-definition.json'),canonical_validation_sha256=sha(reference/'validation.json'),canonical_trace_sha256=sha(reference/'trace.csv'),end_frame_bound=13000,changed_input_histories=0,explicit_unchanged_poweron_replays=1,automatic_full_state_repeats=1,startup_adapter='Existing emu.poweron after loadrom and before original row1; no inserted/reset input command.')
    try:
        with (out/'runner.log').open('w')as log:
            subprocess.run([str(ROOT/'external/nesl/build/nesl'),str(HERE/'adapter.lua')],env=dict(os.environ,E043_JOB=str(source/'job.lua'),E043_OUT=str(out),E043_REFERENCE=str(reference/'trace.csv')),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=240)
        assert(out/'complete.txt').read_text()=='ok\n'
        assert(out/'startup-gate.txt').read_text()=='260 full RAM frames match canonical FCEUX\n'
        summary=rows(out/'summary.csv')[0];trace=rows(out/'trace.csv');snapshots=rows(out/'ram.csv')
        assert summary['branch_frame']=='5136' and summary['target_frame']==summary['terminal_frame']=='8642'
        assert len(trace)==len(snapshots)==3507
        ref={int(r['frame']):r['ram_hex']for r in rows(reference/'trace.csv')}
        for row in snapshots:assert row['ram_hex']==ref[int(row['frame'])]
        assert(out/'branch-ram.hex').read_text().strip()==ref[5136]
        assert(out/'terminal-ram.hex').read_text().strip()==ref[8642]
        report.update(status='complete',branch_frame=5136,target_frame=8642,watched_fields=len(trace[0])-1,startup_full_ram_pairs=260,section_full_ram_pairs=3507,restored_repeat_frames=3507,full_state_repeat_passed=True,outputs_sha256={p.name:sha(p)for p in out.iterdir()if p.name!='observation.json'})
    except Exception as error:report.update(status='failed',error=str(error));raise
    finally:(out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k]for k in ('status','branch_frame','target_frame','startup_full_ram_pairs','section_full_ram_pairs')}))
if __name__=='__main__':main()
