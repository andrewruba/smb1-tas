#!/usr/bin/env python3
"""Compare an authorized E045 output with existing E044 evidence; never run inputs."""
import argparse
import json
import re
from pathlib import Path
import check_definition
import generate

HERE, ROOT = generate.HERE, generate.ROOT


def optional_int(value): return None if value in ('',None) else int(value)


def check_output(run_path, expected_commit):
    job=check_definition.check()
    assert re.fullmatch(r'[0-9a-f]{40}',expected_commit), 'Supply the reviewed launch commit in full.'
    run_path=run_path.resolve()
    assert run_path.parent==ROOT/'local/experiments/E045'
    config=generate.read_json(HERE/'config.json')
    expected=generate.read_json(HERE/'expected.json')
    manifest=generate.read_json(run_path/'run.json')
    assert manifest['status']=='complete'
    assert manifest['config']==config
    assert manifest['schema_version']==2
    assert manifest['source']=={'commit':expected_commit,'dirty':False}
    assert manifest['bounds']==job['bounds']
    assert manifest['reference_evidence_verified'] is True
    assert manifest['distinct_movie_count']==34
    counters={'episodes':36,'control_replays':32,'emulated_frames':40629,'comparison_frames':10769}
    assert manifest['counters']==counters
    complete=dict(line.split('=',1) for line in (run_path/'complete.txt').read_text().splitlines())
    assert complete.pop('status')=='ok'
    assert {k:int(v) for k,v in complete.items()}==counters
    actual_files={p.name for p in run_path.iterdir() if p.is_file() and p.name!='run.json'}
    assert set(manifest['outputs_sha256'])==actual_files
    for name,digest in manifest['outputs_sha256'].items():
        assert generate.sha((run_path/name).read_bytes())==digest,name
    required={'episodes.csv','milestones-raw.csv','milestones.csv','trace.csv',
              'families.csv','job.lua','complete.txt','runner.log'}
    assert actual_files==required
    runtime={'movie':generate.PARENT,'config':str((HERE/'config.json').relative_to(ROOT)),
             'rom':'roms/Super Mario Bros. (Japan, USA).nes','runner':'external/nesl/build/nesl',
             'driver':'scripts/try_inputs_v2.py','worker':'scripts/try_inputs_v2.lua',
             'legacy_helpers':'scripts/try_inputs.py'}
    assert set(manifest['hashes_sha256'])==set(runtime)
    for key,path in runtime.items():
        assert manifest['hashes_sha256'][key]==generate.sha((ROOT/path).read_bytes()),key
    for key in ('movie','rom','runner'):
        assert Path(manifest[key]).resolve()==(ROOT/runtime[key]).resolve()
    legacy=generate.module('e045_verify_v1',ROOT/'scripts/try_inputs.py')
    job.update(rom=manifest['rom'],out=str(run_path),inputs=legacy.read_movie(ROOT/generate.PARENT)[3])
    assert (run_path/'job.lua').read_text()=='return '+legacy.lua_value(job)+'\n'
    watches=dict(job['watches'])
    assert len(watches)==40
    watched_pairs=0
    def verify_watches(row,ram):
        for field,address in watches.items(): assert int(row[field])==ram[address],field
        return len(watches)
    data,_=generate.historical_data()
    by={e['episode_id']:e for e in expected['episodes']}
    episodes=generate.rows(run_path/'episodes.csv')
    assert [r['episode_id'] for r in episodes]==list(by)
    for row in episodes:
        item=by[row['episode_id']]
        assert int(row['branch_frame'])==item['branch_frame']
        assert int(row['end_frame'])==16420
        assert row['parent_episode']==item['parent_episode']
        assert row['checkpoint_id']==item['checkpoint_id']
        assert optional_int(row['first_failure_frame'])==item['first_failure_frame']
        assert optional_int(row['first_failure_engine'])==item['first_failure_engine']
        historical=data[item['historical_family']]['memory'][item['historical_trial']]
        actual=bytes.fromhex(row['terminal_ram_hex'])
        assert len(actual)==2048 and actual==historical[16420],row['episode_id']
        watched_pairs+=verify_watches(row,actual)
        assert generate.sha(actual)==item['terminal_ram_sha256']
        candidate=run_path/'candidates'/(row['episode_id']+'.fm2')
        assert generate.sha(candidate.read_bytes())==item['movie_sha256']
    assert {p.name for p in (run_path/'candidates').glob('*.fm2')}=={e+'.fm2' for e in by}
    assert manifest['candidate_sha256']=={e['episode_id']+'.fm2':e['movie_sha256'] for e in expected['episodes']}
    observed=generate.rows(run_path/'milestones.csv')
    raw_events=generate.rows(run_path/'milestones-raw.csv')
    assert len(raw_events)==len(observed)
    for raw,scored in zip(raw_events,observed):
        assert all(scored[k]==v for k,v in raw.items())
    event_by={(e['episode_id'],m['milestone_id']):(e,m)
              for e in expected['episodes'] for m in e['milestones']}
    assert len(observed)==len(event_by)==49
    assert {(r['episode_id'],r['milestone_id']) for r in observed}==set(event_by)
    baseline_events={m['milestone_id']:m['frame'] for m in by['baseline']['milestones']}
    hold5_events={m['milestone_id']:m['frame'] for m in by['hold-5']['milestones']}
    for row in observed:
        item,event=event_by[row['episode_id'],row['milestone_id']]
        assert int(row['frame'])==event['frame']
        historical=data[item['historical_family']]['memory'][item['historical_trial']][event['frame']]
        actual=bytes.fromhex(row['ram_hex'])
        assert len(actual)==2048 and actual==historical
        watched_pairs+=verify_watches(row,actual)
        assert generate.sha(actual)==event['ram_sha256']
        assert row['ram_sha256']==event['ram_sha256']
        definition=next(m for m in config['milestones'] if m['id']==row['milestone_id'])
        assert row['kind']==definition['kind']
        reference=config['references'].get(row['milestone_id'])
        assert row['reference_label']==(reference['label'] if reference else '')
        reference_delta=reference['frame']-event['frame'] if reference else None
        parent_events=hold5_events if item['historical_family']=='recovery' else baseline_events
        parent_frame=None if item['episode_id']=='baseline' else parent_events.get(row['milestone_id'])
        if parent_frame is not None and parent_frame<=item['branch_frame']: parent_frame=None
        parent_delta=parent_frame-event['frame'] if parent_frame is not None else None
        assert optional_int(row['reference_frames_earlier'])==reference_delta
        assert optional_int(row['parent_frames_earlier'])==parent_delta
    trace=generate.rows(run_path/'trace.csv')
    trace_by={(e['episode_id'],t['frame']):(e,t) for e in expected['episodes'] for t in e['traces']}
    assert len(trace)==len(trace_by)==221
    assert {(r['episode_id'],int(r['frame'])) for r in trace}==set(trace_by)
    for row in trace:
        item,sample=trace_by[row['episode_id'],int(row['frame'])]
        actual=bytes.fromhex(row['ram_hex'])
        historical=data[item['historical_family']]['memory'][item['historical_trial']][sample['frame']]
        assert len(actual)==2048 and actual==historical
        assert generate.sha(actual)==sample['ram_sha256']
    families=generate.rows(run_path/'families.csv')
    assert len(families)==1
    family=families[0]
    assert family['family_id']=='recovery' and family['parent_episode']=='hold-5'
    assert family['milestone_id']=='checkpoint' and int(family['checkpoint_frame'])==16085
    assert int(family['children'])==31
    assert family['status']=='hit'
    assert watched_pairs==3400
    return dict(id='E045',status='historical_regression_matches',new_input_histories=0,
                logical_episodes=36,distinct_movie_hashes=34,terminal_ram_pairs=36,
                milestone_ram_pairs=49,trace_ram_pairs=221,correct_room_hits=7,
                independent_reference_frame=16354,verified_timing_gain=False,
                watched_field_pairs=watched_pairs,counters=counters,launch_commit=expected_commit,
                run_manifest_sha256=generate.sha((run_path/'run.json').read_bytes()))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--expected-commit',required=True,help='Exact reviewed clean launch commit; never inferred from the run.')
    args=parser.parse_args()
    print(json.dumps(check_output(args.run,args.expected_commit),indent=2))
