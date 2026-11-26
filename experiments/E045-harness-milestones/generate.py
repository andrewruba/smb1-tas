#!/usr/bin/env python3
"""Build an E044-only regression fixture; never launch an emulator."""
import argparse
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT/'experiments/E044-upstream-paratroopa'
PARENT = 'movies/reference/happylee-smb-warps-1715M.fm2'
PARENT_SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
HOLD5 = 'experiments/E044-upstream-paratroopa/candidates/hold-5.fm2'
HOLD5_SHA = 'a926a2d945e45865c9a21b77a3f1bbae2264c98d866dc644a48e902cd40421c8'
SOURCES = {
    'initial': {'config': 'experiments/E044-upstream-paratroopa/config.json',
                'inputs': 'experiments/E044-upstream-paratroopa/inputs.json',
                'run': 'local/experiments/E044/pilot-001',
                'observation': 'local/experiments/E044/observed-001'},
    'recovery': {'config': 'experiments/E044-upstream-paratroopa/recovery/config.json',
                 'inputs': 'experiments/E044-upstream-paratroopa/recovery/inputs.json',
                 'run': 'local/experiments/E044/recovery-001',
                 'observation': 'local/experiments/E044/recovery-observed-001'},
}
TRACE_WINDOWS = [(16069,16069),(16085,16086),(16103,16103),(16131,16131),
                 (16354,16354),(16420,16420)]


def sha(raw): return hashlib.sha256(raw).hexdigest()
def encode(value): return (json.dumps(value, indent=2)+'\n').encode()
def read_json(path): return json.loads(Path(path).read_text())
def rows(path):
    with Path(path).open() as f: return list(csv.DictReader(f))
def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def conditions_match(ram, conditions):
    for address, condition in conditions.items():
        value = ram[int(address,16)]
        if isinstance(condition,dict):
            if not condition['min'] <= value <= condition['max']: return False
        elif value != condition: return False
    return True


def historical_data():
    data, files = {}, {PARENT: sha((ROOT/PARENT).read_bytes()),
                       HOLD5: sha((ROOT/HOLD5).read_bytes())}
    assert files[PARENT] == PARENT_SHA and files[HOLD5] == HOLD5_SHA
    for family, spec in SOURCES.items():
        config = read_json(ROOT/spec['config'])
        inputs = read_json(ROOT/spec['inputs'])
        run = read_json(ROOT/spec['run']/'run.json')
        observed = read_json(ROOT/spec['observation']/'observation.json')
        assert run['status'] == observed['status'] == 'complete'
        assert run['config'] == config
        assert observed['source_run_sha256'] == sha((ROOT/spec['run']/'run.json').read_bytes())
        names = [spec['config'],spec['inputs']]
        names += [spec['run']+'/'+n for n in ('run.json','results.csv','observations.csv')]
        names += [spec['observation']+'/'+n for n in
                  ('observation.json','geometry-ram.csv','branch-ram.hex','watches.csv','checkpoints.csv')]
        for name in names: files[name] = sha((ROOT/name).read_bytes())
        for name in ('geometry-ram.csv','branch-ram.hex','watches.csv','checkpoints.csv'):
            assert observed['outputs_sha256'][name] == files[spec['observation']+'/'+name], name
        memory = {}
        for row in rows(ROOT/spec['observation']/'geometry-ram.csv'):
            ram = bytes.fromhex(row['ram_hex']); assert len(ram) == 2048
            memory.setdefault(row['trial_id'],{})[int(row['frame'])] = ram
        branch = bytes.fromhex((ROOT/spec['observation']/'branch-ram.hex').read_text().strip())
        assert len(branch) == 2048
        for trace in memory.values(): trace[config['branch_frame']] = branch
        results = {r['trial_id']: r for r in rows(ROOT/spec['run']/'results.csv')}
        manifests = {m['trial_id']: m for m in inputs['movies']}
        assert set(memory) == set(results) == {'baseline'} | set(manifests)
        data[family] = dict(config=config, inputs=inputs, memory=memory,
                            results=results, manifests=manifests, run=run)
    assert data['initial']['memory']['hold-5'][16085] == data['recovery']['memory']['baseline'][16085]
    for f in range(16085,16421):
        assert data['initial']['memory']['hold-5'][f] == data['recovery']['memory']['baseline'][f]
    return data, files


def build():
    h = module('e045_v1_movie', ROOT/'scripts/try_inputs.py')
    data, files = historical_data()
    initial, recovery = data['initial'], data['recovery']
    assert (initial['config']['branch_frame'],initial['config']['end_frame'],len(initial['config']['trials'])) == (16036,16420,4)
    assert (recovery['config']['branch_frame'],recovery['config']['end_frame'],len(recovery['config']['trials'])) == (16085,16420,31)
    target = initial['config']['target']
    assert target == recovery['config']['target']
    reference_path = SOURCES['initial']['run']+'/results.csv'
    assert initial['results']['baseline']['target_frame'] == initial['results']['noop']['target_frame'] == '16354'
    source_room = {'0x075f':7,'0x075c':3,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':3}
    milestones = [
        dict(id='checkpoint',kind='diagnostic',start_frame=16085,end_frame=16085,
             when={'0x000e':8}),
        dict(id='slot0_stomp',kind='diagnostic',start_frame=16069,end_frame=16069,
             previous={'0x0016':14,'0x000f':1},
             when={**source_room,'0x000f':1,'0x0016':0,'0x009f':252}),
        dict(id='useful_ground',kind='diagnostic',start_frame=16086,end_frame=16133,
             when={**source_room,'0x001d':0,'0x0057':40}),
        dict(id='correct_room',kind='section',start_frame=16037,end_frame=16420,when=target),
    ]
    config = dict(schema_version=2,branch_frame=16036,end_frame=16420,
                  trials=initial['config']['trials'],milestones=milestones,
                  references={'correct_room':dict(label='R000 correct room from existing E044 observation',
                      frame=16354,kind='section',movie_sha256=PARENT_SHA,
                      evidence_path=reference_path,evidence_sha256=files[reference_path])},
                  continuations=[dict(id='recovery',from_trial='hold-5',at_milestone='checkpoint',
                      end_frame=16420,trials=recovery['config']['trials'])],
                  limits=dict(max_episodes=36,max_emulated_frames=40629),
                  watches={'stomp_enemy_flag0':'0x000f','stomp_enemy_id0':'0x0016',
                           'stomp_enemy_collision0':'0x0491','stomp_gravity':'0x0709',
                           'stomp_gravity_down':'0x070a','stomp_chain':'0x0484'},
                  trace_windows=[dict(start_frame=a,end_frame=b) for a,b in TRACE_WINDOWS])
    raw, lines, indices, parent_inputs = h.read_movie(ROOT/PARENT)
    assert sha(raw) == PARENT_SHA and len(parent_inputs) == 17868
    h.validate_config(initial['config'],parent_inputs)
    hold5_trial = next(t for t in initial['config']['trials'] if t['id']=='hold-5')
    hold5_raw = h.edited_movie(lines,indices,hold5_trial)
    assert hold5_raw == (ROOT/HOLD5).read_bytes()
    hold5_lines = hold5_raw.splitlines(keepends=True)
    h.validate_config(recovery['config'],h.read_movie(ROOT/HOLD5)[3])
    specifications = [('baseline','initial','baseline',None,None)]
    specifications += [(t['id'],'initial',t['id'],t,None) for t in initial['config']['trials']]
    specifications += [('hold-5--recovery--'+t['id'],'recovery',t['id'],hold5_trial,t)
                       for t in recovery['config']['trials']]
    episodes, movies = [], []
    for eid,family,old_id,root_trial,child_trial in specifications:
        old = data[family]; branch = old['config']['branch_frame']
        movie = raw if root_trial is None else h.edited_movie(lines,indices,root_trial)
        if child_trial is not None: movie = h.edited_movie(hold5_lines,indices,child_trial)
        expected_sha = (PARENT_SHA if family=='initial' else HOLD5_SHA) if old_id=='baseline' else old['manifests'][old_id]['sha256']
        assert sha(movie) == expected_sha, eid
        if old_id!='baseline': assert old['run']['candidate_sha256'][old_id+'.fm2'] == expected_sha
        memory = old['memory'][old_id]
        events=[]
        for event in milestones:
            for frame in range(max(branch+1,event['start_frame']),event['end_frame']+1):
                if conditions_match(memory[frame],event['when']) and (
                    'previous' not in event or conditions_match(memory[frame-1],event['previous'])):
                    events.append(dict(milestone_id=event['id'],frame=frame,ram_sha256=sha(memory[frame])))
                    break
        events.sort(key=lambda e:(e['frame'],next(i for i,m in enumerate(milestones) if m['id']==e['milestone_id'])))
        actual_target = next((e['frame'] for e in events if e['milestone_id']=='correct_room'),None)
        assert actual_target == (int(old['results'][old_id]['target_frame']) if old['results'][old_id]['target_frame'] else None),eid
        traces = [dict(frame=f,ram_sha256=sha(memory[f])) for a,b in TRACE_WINDOWS
                  for f in range(max(a,branch),b+1)]
        failure=next((f for f in range(branch+1,16421)
                      if memory[f][0x770]==1 and memory[f][0x772]==3
                      and memory[f][0xe] in (6,11)),None)
        episodes.append(dict(episode_id=eid,historical_family=family,historical_trial=old_id,
            branch_frame=branch,end_frame=16420,
            parent_episode='hold-5' if child_trial is not None else 'baseline' if eid!='baseline' else '',
            checkpoint_id='checkpoint' if child_trial is not None else '',movie_sha256=expected_sha,
            target_frame=actual_target,milestones=events,traces=traces,
            first_failure_frame=failure,first_failure_engine=memory[failure][0xe] if failure else None,
            terminal_ram_sha256=sha(memory[16420])))
        movies.append(dict(episode_id=eid,historical_family=family,historical_trial=old_id,sha256=expected_sha))
    assert len(episodes)==36 and len({m['sha256'] for m in movies})==34
    assert sum(e['target_frame'] is not None for e in episodes)==7
    assert len([e for e in episodes if e['historical_family']=='recovery'])==31
    expected=dict(id='E045',status='historical_expectations_not_new_execution',episodes=episodes,
                  logical_episodes=36,explicit_entries=35,distinct_movies=34,replay_controls=32,
                  original_prefix_frames=16036,root_evaluation_frames=1920,
                  child_evaluation_and_replay_frames=22289,baseline_repeat_frames=384,
                  maximum_emulated_frames=40629,comparison_frames=10769,new_input_histories=0)
    inputs=dict(id='E045',parent=PARENT,parent_sha256=PARENT_SHA,
                selected_checkpoint_parent=HOLD5,checkpoint_parent_sha256=HOLD5_SHA,
                generator_sha256=sha(Path(__file__).read_bytes()),movies=movies,
                historical_files_sha256=files)
    return {'config.json':encode(config),'inputs.json':encode(inputs),'expected.json':encode(expected)}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--write',action='store_true')
    args=parser.parse_args();generated=build()
    for name,raw in generated.items():
        path=HERE/name
        if args.write:
            assert not path.exists(),path
            path.write_bytes(raw)
        else: assert path.read_bytes()==raw,name
    print('E045: 35 historical entries / 34 distinct movies reconstructed; no gameplay.')
