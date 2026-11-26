#!/usr/bin/env python3
"""Define/check or execute the single E042 interior beam. --check never emulates."""
import argparse
import csv
import hashlib
import json
import math
import os
import subprocess
from pathlib import Path

from common import HERE, ROOT, PARENT, actions, configuration, movie_for_masks, rows, sha


def outputs(out):
    return {p.name:sha(p) for p in sorted(out.glob('*.csv'))}


def lua_job_value(value,h):
    """Preserve shared scalar encoding while permitting finite ranking fractions."""
    if isinstance(value,float):
        assert math.isfinite(value),'Nonfinite Lua job number'
        return repr(value)
    if isinstance(value,(list,tuple)):
        return '{'+','.join(lua_job_value(v,h) for v in value)+'}'
    if isinstance(value,dict):
        return '{'+','.join('['+lua_job_value(k,h)+']='+lua_job_value(v,h) for k,v in value.items())+'}'
    return h.lua_value(value)


def make_job(plan,rom,out,inputs,prior_ram,parent,reference):
    keys=('branch','last','width','keep_final','maximum_expansions','actions','phases',
          'phase_progress','phase_offset','phase_quota','region_boundaries','height_targets',
          'separation_goal','offset_rank_cap','strong_x7141','watches')
    job={k:plan[k] for k in keys}
    job.update(rom=str(rom),out=str(out),inputs=inputs,prior_ram=prior_ram,
        parent_watches={f:{k:int(v) for k,v in row.items() if k not in ('trial_id','frame')}
                        for f,row in parent.items()},reference=reference)
    return job


def finish(out,plan,h,lines,indices):
    counts=list(map(int,(out/'complete.txt').read_text().splitlines()))
    assert len(counts)==5
    expanded,event_count,final_count,selected_count,repeat_frames=counts
    assert 0<expanded<=1245184 and repeat_frames==76
    assert 1<=final_count<=256 and selected_count==min(32,final_count)
    layers=rows(out/'layers.csv')
    assert [int(r['frame']) for r in layers]==list(range(7066,7142))
    previous=0
    for r in layers:
        current=int(r['expanded']);assert previous<current<=1245184
        assert 1<=int(r['retained'])<=256 and int(r['protected_paths'])==1
        assert sum(map(int,r['phase_counts'].split(':')))==int(r['retained'])
        previous=current
    assert previous==expanded and int(layers[-1]['events'])==event_count
    # Events are recoverable controller prefixes, not automatic extra replays.
    seen_events=0
    with (out/'events.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            seen_events+=1;assert int(row['event_id'])==seen_events
            f=int(row['frame']);masks=bytes.fromhex(row['masks_hex'])
            assert 7065<f<=7141 and len(masks)==f-7065 and all(m in actions() for m in masks)
    assert seen_events==event_count
    controls=rows(out/'controls.csv')
    assert len(controls)==77 and [int(r['frame']) for r in controls]==list(range(7065,7142))
    assert controls[0]['kind']=='branch' and all(r['kind']=='parent' for r in controls[1:])
    assert all(len(bytes.fromhex(r['ram_hex']))==2048 for r in controls)
    finals=rows(out/'finals.csv')
    assert len(finals)==final_count
    candidate_dir=out/'candidates';candidate_dir.mkdir()
    candidates={}
    for rank,row in enumerate(finals,1):
        assert int(row['final_id'])==rank and int(row['frame'])==7141
        assert int(row['selected'])==int(rank<=selected_count)
        masks=bytes.fromhex(row['masks_hex'])
        assert len(masks)==76 and all(m in actions() for m in masks)
        assert len(bytes.fromhex(row['ram_hex']))==2048
        if rank<=selected_count:
            content=movie_for_masks(h,lines,indices,7065,masks)
            filename=f'final-{rank:02d}.fm2'
            (candidate_dir/filename).write_bytes(content)
            candidates[filename]=dict(sha256=hashlib.sha256(content).hexdigest(),
                final_id=rank,masks_sha256=hashlib.sha256(masks).hexdigest(),
                x=float(row['x']),separation=float(row['separation']),speed=int(row['signed_speed']))
    return dict(adaptive_expansions=expanded,archived_event_prefixes=event_count,
        final_states=final_count,exported_final_movies=selected_count,
        original_parent_controls=2,control_frame_advances=152,prior_watch_values=76*51,
        prior_full_ram_pairs=45,branch_full_ram_match=True,parent_repeat_frames=76,
        continuation_trials=0,candidates=candidates)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    h,plan,runner,rom,lines,indices,inputs,prior_ram,parent,reference=configuration()
    if args.check:
        assert args.out is None
        # Byte-level round trip of the entire protected editable prefix.
        protected=bytes(r[1] for r in inputs[7065:7141])
        assert movie_for_masks(h,lines,indices,7065,protected)==(ROOT/PARENT).read_bytes()
        # Check the exact job shape, including fractional ranking/reference values,
        # without opening an output directory or invoking the emulator.
        rendered=lua_job_value(make_job(plan,rom,ROOT/'local/experiments/E042/check-only',
            inputs,prior_ram,parent,reference),h)
        assert '['+h.lua_value('strong_x7141')+']=1305.5' in rendered
        assert '['+h.lua_value('x')+']=1303.875' in rendered
        print('E042 interior definition checked:64 masks,76 frames,width256,max1,245,184 branches,32 final exports; no gameplay.')
        return
    assert args.out is not None,'Root commit and GO are required before --out execution'
    out=args.out.resolve();assert out.parent==ROOT/'local/experiments/E042'
    out.mkdir(parents=True,exist_ok=False)
    worker=HERE/'search.lua'
    paths=dict(movie=ROOT/PARENT,runner=runner,rom=rom,worker=worker,driver=Path(__file__),
        common=HERE/'common.py',exporter=HERE/'export_prefix.py',plan=HERE/'plan.json',
        definition=HERE/'definition.json',harness=ROOT/'scripts/try_inputs.py',toolchain=ROOT/'toolchain.json')
    meta=dict(status='running',started_at=h.now(),source=h.git_provenance(),config=plan,
        hashes={k:sha(v) for k,v in paths.items()},new_fixed_input_trials=0,
        adaptive_expansions=None,continuation_trials=0,
        note='Single heuristic full-savestate beam. Full CPU-RAM dedup is not complete machine equivalence. Exporting a prefix adds no emulation.')
    def save():
        (out/'search.json').write_text(json.dumps(meta,indent=2)+'\n')
    save()
    try:
        job=make_job(plan,rom,out,inputs,prior_ram,parent,reference)
        (out/'job.lua').write_text('return '+lua_job_value(job,h)+'\n')
        meta['job_sha256']=sha(out/'job.lua');save()
        with (out/'run.log').open('w') as log:
            subprocess.run([str(runner),str(worker)],cwd=ROOT,
                env=dict(os.environ,SMB1_E042_INTERIOR_JOB=str(out/'job.lua')),
                stdout=log,stderr=subprocess.STDOUT,check=True,timeout=900)
        meta['status']='worker_complete';meta['outputs_sha256']=outputs(out);save()
        meta.update(finish(out,plan,h,lines,indices));meta['status']='complete'
        print(json.dumps({k:meta[k] for k in ('adaptive_expansions','archived_event_prefixes','exported_final_movies')}))
    except BaseException as error:
        meta.update(status='failed',error=f'{type(error).__name__}: {error}')
        raise
    finally:
        meta['outputs_sha256']=outputs(out);meta['finished_at']=h.now()
        if (out/'layers.csv').exists():
            completed=rows(out/'layers.csv')
            if completed:meta['last_flushed_layer']=completed[-1]
        if (out/'candidates').exists():
            meta['exported_movie_sha256']={p.name:sha(p) for p in sorted((out/'candidates').glob('*.fm2'))}
        save()


if __name__=='__main__':
    main()
