#!/usr/bin/env python3
"""Rebuild/check compact E032 native/model evidence; no emulator launches."""
import argparse
import collections
import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path

import generate
import model
import downstream_audit

HERE, ROOT = model.HERE, model.ROOT
LOCAL = ROOT/'local/experiments/E032'
RUN, OBS, BOUND = LOCAL/'validation-001', LOCAL/'validation-observed-001', LOCAL/'model-002'


def csv_blob(rows):
    out = io.StringIO(newline='')
    w = csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    return out.getvalue().encode()


def js(value):
    return (json.dumps(value,indent=2)+'\n').encode()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    plan=json.loads((HERE/'plan.json').read_text())
    run=json.loads((RUN/'run.json').read_text())
    obs=json.loads((OBS/'observation.json').read_text())
    bound=json.loads((BOUND/'model.json').read_text())
    validation=json.loads((LOCAL/'model-validation-001.json').read_text())
    failure=json.loads((LOCAL/'model-001/failure.json').read_text())
    assert run['status']==obs['status']==bound['status']=='complete'
    assert validation['status']=='passed' and validation['failures']==[]
    assert bound['model_sha256']==validation['model_sha256']==model.sha(HERE/'model.py')
    assert validation['validator_sha256']==model.sha(HERE/'validate.py')
    assert bound['maximum_lead_ticks']==0 and bound['completed_last']==16760
    assert bound['first']==16720 and bound['expanded_transitions']<=plan['model_transition_limit']
    assert validation['run_sha256']==obs['source_run_sha256']==model.sha(RUN/'run.json')
    assert validation['observed_sha256']==model.sha(OBS/'observation.json')
    assert obs['driver_sha256']==model.sha(HERE/'observe.py')
    assert obs['worker_sha256']==model.sha(HERE/'observe.lua')
    assert validation['branch_ram_sha256']==bound['branch_ram_sha256']==model.sha(OBS/'branch-ram.hex')
    assert (OBS/'branch-ram.hex').read_bytes()==(ROOT/'local/experiments/E030/startup-observed-001/branch-ram.hex').read_bytes()
    assert bound['source_trace_sha256']==model.sha(ROOT/'local/experiments/E030/startup-observed-001/checkpoints.csv')
    for directory,hashes in [(OBS,obs['outputs_sha256']),(BOUND,bound['outputs_sha256'])]:
        for name,digest in hashes.items(): assert model.sha(directory/name)==digest
    config=generate.build()
    assert run['config']==config==json.loads((HERE/'validation-inputs.json').read_text())
    assert plan['config_sha256']==model.sha(HERE/'validation-inputs.json')==run['hashes_sha256']['config']
    assert model.sha(generate.PARENT)==plan['parent_sha256']==run['hashes_sha256']['movie']
    for key,path in [('rom',Path(run['rom'])),('runner',Path(run['runner'])),
                     ('driver',ROOT/'scripts/try_inputs.py'),('worker',ROOT/'scripts/try_inputs.lua')]:
        assert model.sha(path)==run['hashes_sha256'][key]
    spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,lines,indices,inputs=h.read_movie(generate.PARENT);h.validate_config(config,inputs)
    rows=collections.defaultdict(list)
    for row in csv.DictReader((OBS/'checkpoints.csv').open()):
        name=row.pop('trial_id');rows[name].append({k:int(v) for k,v in row.items()})
    results={r['trial_id']:r for r in csv.DictReader((RUN/'results.csv').open())}
    terminals={r['trial_id']:bytes.fromhex(r['ram_hex']) for r in csv.DictReader((OBS/'terminal.csv').open())}
    assert set(rows)==set(results)==set(terminals)=={'baseline'}|{t['id'] for t in config['trials']}
    assert rows['baseline']==rows['inherited-noop']
    assert terminals['baseline']==terminals['inherited-noop']
    baseline={r['frame']:r for r in rows['baseline']}
    def x(r): return (r['xpage']*256+r['x'])*256+r['xsub']
    def water(r): return all(r[k]==v for k,v in dict(world=7,level=3,mode=1,task=3,engine=8,area_type=0).items())
    def first(rs,pred): return next((r['frame'] for r in rs if pred(r)),None)
    screening=[]
    for trial in config['trials']:
        name=trial['id'];rs=rows[name]
        digest=hashlib.sha256(h.edited_movie(lines,indices,trial)).hexdigest()
        assert digest==plan['candidate_sha256'][name]==model.sha(RUN/'candidates'/(name+'.fm2'))
        assert digest==run['candidate_sha256'][name+'.fm2']
        assert len(terminals[name])==2048
        terminal=hashlib.sha256(terminals[name]).hexdigest()
        assert terminal==results[name]['ram_sha256']
        assert [r['frame'] for r in rs]==list(range(16720,17951))
        end=first(rs,lambda r:not water(r)) or 17951
        diffs=[x(r)-x(baseline[r['frame']]) for r in rs if r['frame']<end and water(baseline[r['frame']])]
        assert diffs and max(diffs)<=0
        axe=first(rs,lambda r:r['world']==7 and r['level']==3 and r['mode']==2 and r['task']==0)
        assert str(axe or '')==results[name]['target_frame']
        screening.append(dict(trial_id=name,movie_sha256=digest,
            compared_initial_water_frames=len(diffs),max_water_x_lead_ticks=max(diffs),
            first_segment_exit=end if end!=17951 else None,
            first_speed24=first(rs,lambda r:r['frame']<end and water(r) and r['speed']==24),
            final_room=first(rs,lambda r:all(r[k]==v for k,v in dict(world=7,level=3,mode=1,task=3,engine=8,area_type=3,pointer=229,entrance=1,xpage=16).items())),
            axe_frame=axe,terminal_ram_sha256=terminal))
    assert len(screening)==len({r['movie_sha256'] for r in screening})==17
    assert [r['trial_id'] for r in screening if r['axe_frame'] is not None]==['inherited-noop']
    bound_rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader((BOUND/'bounds.csv').open())]
    assert [r['frame'] for r in bound_rows]==list(range(16720,16761))
    assert all(r['upper_x_ticks']==r['baseline_x_ticks']==x(baseline[r['frame']]) and r['lead_ticks']==0 for r in bound_rows)
    witnesses=json.loads((BOUND/'witnesses.json').read_text())
    for frame,w in witnesses.items():
        key,pos=model.initial()
        for choice in w['choices']:
            assert choice['raw_mask'] in model.MASKS
            key,delta,_=model.step(key,choice['raw_mask'],choice['filter_ground'],choice['physics_ground'])
            pos+=delta
        assert pos==w['x_ticks']==x(baseline[int(frame)])
        assert dict(zip(model.FIELDS,key))==w['state']
    for name in ('sustained-l','sustained-rda'):
        assert model.sha(HERE/'candidates'/(name+'.fm2'))==plan['candidate_sha256'][name]
    assert sum(r['compared'] for r in validation['comparisons'])==731
    assert all(validation['coverage'].get(k,0)>0 for k in ['ground','swimming','negative_speed','down_filter','low_speed_skid','neutral_direction'])
    picked=[dict(trial_id=name,**r) for name in ['baseline','sustained-l','sustained-rda','threshold-rd','gap-stroke-16735']
            for r in rows[name] if r['frame']<=16760]
    summary=dict(status='no_gain',initial_entries=17,distinct_movies=17,changed_histories=16,
        conditional_entries=0,automatic_harness_controls=2,unchanged_reobservations=17,automatic_observer_controls=2,
        positive_water_x_leads=0,changed_axe_completions=0,no_axe_by17950=16,
        model=bound,model_validation=validation,failed_preflight=failure,
        witness_scope='Every per-frame maximum has a checked relaxed witness; witnesses are not actual controller movies.',
        source_commit=run['source'],tool_hashes=run['hashes_sha256'],
        provenance={str(p.relative_to(ROOT)):model.sha(p) for p in [HERE/'plan.json',HERE/'generate.py',HERE/'model.py',HERE/'validate.py',
            ROOT/'external/smb1-disassembly/src/prg.asm',ROOT/'local/experiments/E025/fresh-r000-001/columns.csv',
            RUN/'run.json',OBS/'observation.json',BOUND/'model.json',LOCAL/'model-validation-001.json',LOCAL/'model-001/failure.json']},
        conclusion='The completed validated collision-free water horizontal relaxation matches R000 every frame through 16760. No changed controller history leads or reaches the axe by 17950. Geometry/global optimality is not claimed.')
    products={'evidence/bounds.csv':(BOUND/'bounds.csv').read_bytes(),
        'evidence/screening.csv':csv_blob(screening),'evidence/checkpoints.csv':csv_blob(picked),
        'evidence/native-model-summary.json':js(summary),
        'evidence/maximum-witness.json':js(witnesses['16760'])}
    for name,data in products.items():
        path=HERE/name
        if a.write:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
        else:assert path.read_bytes()==data,name
    downstream_audit.check(a.write)
    print('E032: 17 exact movies, 41 matching upper bounds, 731 native update checks; no gain. Later-water audit checks 666 existing capped updates.')


if __name__=='__main__':main()
