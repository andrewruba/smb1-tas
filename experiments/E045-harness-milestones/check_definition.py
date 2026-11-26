#!/usr/bin/env python3
"""Freeze or verify E045's exact historical regression definition; no gameplay."""
import argparse
import json
from pathlib import Path
import generate

HERE, ROOT = generate.HERE, generate.ROOT


def preflight():
    for name,raw in generate.build().items():
        assert (HERE/name).read_bytes()==raw,name
    config=generate.read_json(HERE/'config.json')
    expected=generate.read_json(HERE/'expected.json')
    v1=generate.module('e045_check_v1',ROOT/'scripts/try_inputs.py')
    v2=generate.module('e045_check_v2',ROOT/'scripts/try_inputs_v2.py')
    _,lines,indices,inputs=v1.read_movie(ROOT/generate.PARENT)
    job=v2.validate_config(config,inputs)
    assert job['bounds']=={'max_episodes':36,'max_control_replays':32,'max_emulated_frames':40629}
    assert len(job['watches'])==40
    assert sum(len(e['milestones']) for e in expected['episodes'])==49
    assert sum(len(e['traces']) for e in expected['episodes'])==221
    plan=generate.read_json(HERE/'plan.json')
    for key,value in {'logical_episodes':36,'distinct_full_movie_hashes':34,
                      'control_replays':32,'emulated_frames':40629,'comparison_frames':10769,
                      'expected_milestone_snapshots':49,
                      'expected_trace_snapshots_including_child_branches':221,
                      'expected_terminal_snapshots':36,'expected_watched_field_pairs':3400,
                      'independent_correct_room_reference_frame':16354,
                      'expected_correct_room_hits':7,'new_input_histories':0}.items():
        assert plan[key]==value,key
    roots={'baseline':dict(id='baseline',edits=[])}
    roots.update({t['id']:t for t in config['trials']})
    children={t['id']:t for t in config['continuations'][0]['trials']}
    for episode in expected['episodes']:
        if episode['historical_family']=='initial':
            raw=v2.export_episode(lines,indices,roots[episode['historical_trial']])
        else:
            raw=v2.export_episode(lines,indices,roots['hold-5'],children[episode['historical_trial']])
        assert generate.sha(raw)==episode['movie_sha256'],episode['episode_id']
    assert config['limits']=={'max_episodes':36,'max_emulated_frames':40629}
    assert expected['maximum_emulated_frames']==16036+5*384+31*(335+384)+384
    assert expected['logical_episodes']==5+31
    assert expected['replay_controls']==31+1
    assert len(config['continuations'])==1 and config['continuations'][0]['from_trial']=='hold-5'
    assert all(e['branch_frame']==16085 for e in expected['episodes'] if e['historical_family']=='recovery')
    reference=config['references']['correct_room']
    assert reference['frame']==16354 and reference['movie_sha256']==generate.PARENT_SHA
    assert generate.sha((ROOT/reference['evidence_path']).read_bytes())==reference['evidence_sha256']
    return job


def pin_paths():
    names=set(generate.read_json(HERE/'inputs.json')['historical_files_sha256'])
    names.update(str((HERE/name).relative_to(ROOT)) for name in
                 ('plan.json','generate.py','check_definition.py',
                  'verify_results.py','config.json','inputs.json','expected.json'))
    names.update(['scripts/try_inputs.py','scripts/try_inputs.lua','scripts/try_inputs_v2.py',
                  'scripts/try_inputs_v2.lua','toolchain.json',
                  'external/nesl/build/nesl','roms/Super Mario Bros. (Japan, USA).nes'])
    return sorted(names)


def check():
    definition=generate.read_json(HERE/'definition.json')
    for name,digest in definition['files_sha256'].items():
        assert generate.sha((ROOT/name).read_bytes())==digest,name
    assert set(definition['files_sha256'])==set(pin_paths())
    return preflight()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freeze',action='store_true')
    parser.add_argument('--preflight',action='store_true',help='Check without requiring frozen pins')
    args=parser.parse_args()
    assert not(args.freeze and args.preflight)
    if args.freeze:
        assert not(HERE/'definition.json').exists()
        preflight()
        pins={name:generate.sha((ROOT/name).read_bytes()) for name in pin_paths()}
        (HERE/'definition.json').write_bytes(generate.encode(dict(id='E045',
            status='frozen_historical_regression_not_run',new_input_histories=0,
            logical_episodes=36,replay_controls=32,maximum_emulated_frames=40629,
            files_sha256=pins)))
    elif args.preflight: preflight()
    else: check()
    print('E045 definition: exact historical exports, independent reference and finite bounds pass; no gameplay.')
