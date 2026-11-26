#!/usr/bin/env python3
"""Replay one unchanged tested job with additional read-only RAM observations."""
import argparse,csv,hashlib,importlib.util,json,os,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--check',action='store_true');a=p.parse_args()
    pins=json.loads((HERE/'definition.json').read_text())['files_sha256']
    for path,digest in pins.items():assert sha(ROOT/path)==digest,path
    plan=json.loads((HERE/'plan.json').read_text());run=ROOT/plan['source_run'];reference=ROOT/plan['reference_observer']
    source=json.loads((run/'run.json').read_text());prior=json.loads((reference/'observation.json').read_text());assert source['status']==prior['status']=='complete'
    assert prior['source_run_sha256']==sha(run/'run.json')
    for path,digest in prior['outputs_sha256'].items():assert sha(reference/path)==digest,path
    config=ROOT/'experiments/E042-top-clip-force-phase/direct-gap/config.json'
    parent=ROOT/'experiments/E042-top-clip-force-phase/direct-hop/candidates/j6853-h3.fm2'
    runner=ROOT/'external/nesl/build/nesl';worker=HERE/'observe.lua'
    assert source['config']==json.loads(config.read_text()) and source['config']['branch_frame']==6889 and source['config']['end_frame']==8000
    for key,path in [('movie',parent),('config',config),('runner',runner),('driver',ROOT/'scripts/try_inputs.py'),('worker',ROOT/'scripts/try_inputs.lua')]:assert sha(path)==source['hashes_sha256'][key],key
    spec=importlib.util.spec_from_file_location('e042_geometry_harness',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,_,_,inputs=h.read_movie(parent);job=h.validate_config(source['config'],inputs);job.update(rom=source['rom'],out=str(run),inputs=inputs)
    assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
    assert sha(Path(source['rom']))==source['hashes_sha256']['rom']==h.ROM_SHA256
    expected=(HERE.parent/'observe.lua').read_text().replace('snapshots6890–6960','snapshots7040–7110').replace('f>=6890 and f<=6960','f>=7040 and f<=7110')
    assert worker.read_text()==expected,'observer window-only delta'
    if a.check:print(f'{len(pins)} geometry pins and unchanged full job checked; no gameplay.');return
    out=a.out.resolve();assert out.parent==ROOT/'local/experiments/E042';out.mkdir(parents=True,exist_ok=False)
    report=dict(status='running',source_run=plan['source_run'],source_run_sha256=sha(run/'run.json'),reference_observer=plan['reference_observer'],
        job_sha256=sha(run/'job.lua'),job_reconstructed=True,definition_sha256=sha(HERE/'definition.json'),worker_sha256=sha(worker),driver_sha256=sha(Path(__file__)),
        new_input_trials=0,explicit_unchanged_reobservations=8,automatic_controls=2,branch_frame=6889,end_frame=8000,snapshot_first=7040,snapshot_last=7110)
    try:
        with (out/'runner.log').open('w') as log:
            subprocess.run([str(runner),str(worker)],env=dict(os.environ,SMB1_HARNESS_JOB=str(run/'job.lua'),E026_COLLISION_OUT=str(out)),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
        assert (out/'complete.txt').read_text()=='ok\n'
        for name in ('checkpoints.csv','summary.csv','terminal.csv','branch-ram.hex'):assert (out/name).read_bytes()==(reference/name).read_bytes(),name
        original={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')}
        replay={r['trial_id']:r['ram_hex'] for r in rows(out/'terminal.csv')}
        assert original==replay and len(original)==9
        snapshots=rows(out/'geometry-ram.csv');indexed={(r['trial_id'],int(r['frame'])):r['ram_hex'] for r in snapshots}
        assert len(indexed)==len(snapshots)==9*71 and all(len(bytes.fromhex(v))==2048 for v in indexed.values())
        for frame in range(7040,7111):assert indexed['baseline',frame]==indexed['noop',frame]
        report.update(status='complete',existing_trace_fields=51,existing_trace_rows=9*1111,existing_trace_values=9*1111*51,
            terminal_ram_pairs=9,full_snapshot_rows=639,noop_snapshot_pairs=71,
            outputs_sha256={q.name:sha(q) for q in out.glob('*.csv')})
    except Exception as error:
        report.update(status='failed',error=str(error));raise
    finally:(out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','new_input_trials','full_snapshot_rows','terminal_ram_pairs')}))
if __name__=='__main__':main()
