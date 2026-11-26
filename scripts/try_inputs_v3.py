#!/usr/bin/env python3
"""Versioned bounded event-context diagnostics; V2 input and scoring semantics."""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('tas_harness_v2', ROOT/'scripts/try_inputs_v2.py')
v2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v2)
h = v2.h
require, integer, sha = v2.require, v2.integer, v2.sha
exports, reference_files = v2.exports, v2.reference_files
read_rows, write_rows, score_event = v2.read_rows, v2.write_rows, v2.score_event


def lua_value(value):
    # V3 introduces booleans; keep the frozen V1 serializer unchanged.
    if type(value) is bool:
        return 'true' if value else 'false'
    if isinstance(value, list):
        return '{' + ','.join(lua_value(item) for item in value) + '}'
    if isinstance(value, dict):
        return '{' + ','.join('[' + lua_value(k) + ']=' + lua_value(v)
                              for k, v in value.items()) + '}'
    return h.lua_value(value)


def validate_config(config, inputs):
    require(isinstance(config, dict) and type(config.get('schema_version')) is int
            and config['schema_version'] == 3, 'Expected schema_version 3')
    legacy = copy.deepcopy(config)
    context = legacy.pop('event_context', None)
    legacy['schema_version'] = 2
    job = v2.validate_config(legacy, inputs)
    require(not set(config.get('watches', {})) & {'history_branch_failure_frame',
            'history_terminal_failure_frame'}, 'Reserved history watch name')
    fields = {'before_frames', 'after_frames', 'first_failure', 'milestones', 'max_snapshots'}
    require(isinstance(context, dict) and set(context) == fields, 'Invalid event_context fields')
    before = integer(context['before_frames'], 0, 120, 'context before_frames')
    after = integer(context['after_frames'], 0, 120, 'context after_frames')
    require(type(context['first_failure']) is bool, 'first_failure must be boolean')
    selected = context['milestones']
    known = {m['id'] for m in job['milestones']}
    require(isinstance(selected, list) and all(isinstance(s, str) for s in selected)
            and len(set(selected)) == len(selected) and set(selected) <= known,
            'Invalid/duplicate context milestone')
    count = len(selected) + int(context['first_failure'])
    require(count > 0, 'Select at least one context event')
    window = before + 1 + after
    def bound(first, last):
        return min(last - first + 1, count * window)
    maximum = (len(job['trials']) + 1) * bound(job['branch_frame'], job['end_frame'])
    milestones = {m['id']: m for m in job['milestones']}
    for family in job['continuations']:
        first = milestones[family['at_milestone']]['start_frame']
        maximum += len(family['trials']) * bound(first, family['end_frame'])
    integer(context['max_snapshots'], maximum, 100000, 'context snapshot budget')
    job['schema_version'] = 3
    job['event_context'] = copy.deepcopy(context)
    job['bounds']['max_context_snapshots'] = maximum
    return job


def context_phase(failure, frame):
    if failure is None:
        return 'before_first_observed_failure'
    return 'at_first_observed_failure' if failure == frame else 'after_first_observed_failure'


def validate_context(job, inputs, episodes, events, rows, links, overrides, counters):
    """Independently check event windows, input provenance and the union of rows.

    RAM is checked against existing event/terminal observations when available.
    This does not assert the collision cause or full-machine equivalence.
    """
    ctx = job['event_context']
    episode_map = {r['episode_id']: r for r in episodes}
    expected = {}
    branch_history = {}
    for episode in episodes:
        eid = episode['episode_id']
        inherited = episode['history_branch_failure_frame']
        inherited = int(inherited) if inherited else None
        first, last = int(episode['branch_frame']), int(episode['end_frame'])
        require(inherited is None or 1 <= inherited <= first, 'Invalid branch failure history')
        local = episode['first_failure_frame']
        local = int(local) if local else None
        require(local is None or first < local <= last, 'Invalid episode failure frame')
        terminal = episode['history_terminal_failure_frame']
        terminal = int(terminal) if terminal else None
        require(terminal == (inherited if inherited is not None else local), 'Terminal failure history mismatch')
        branch_history[eid] = inherited
        parent_id = episode['parent_episode']
        if not parent_id:
            require(eid == 'baseline', 'Unexpected history root')
        elif episode['checkpoint_id']:
            parent = episode_map[parent_id]
            parent_first = parent['history_branch_failure_frame'] or parent['first_failure_frame']
            parent_first = int(parent_first) if parent_first else None
            if parent_first is not None and parent_first > first:
                parent_first = None
            require(inherited == parent_first, 'Child did not inherit checkpoint failure history')
        else:
            require(inherited == branch_history['baseline'], 'Root branch history differs')
    for episode in episodes:
        eid = episode['episode_id']
        if ctx['first_failure'] and episode['first_failure_frame'] != '':
            expected[(eid, 'first_failure', 'first_failure')] = int(episode['first_failure_frame'])
    for event in events:
        if event['milestone_id'] in ctx['milestones']:
            expected[(event['episode_id'], 'milestone', event['milestone_id'])] = int(event['frame'])
    actual, needed = {}, set()
    for link in links:
        key = (link['episode_id'], link['event_kind'], link['event_id'])
        require(key in expected and key not in actual, 'Unexpected/duplicate context event')
        frame = int(link['frame']); episode = episode_map[key[0]]
        first, last = int(episode['branch_frame']), int(episode['end_frame'])
        require(frame == expected[key], 'Context trigger mismatch')
        lo, hi = max(first, frame-ctx['before_frames']), min(last, frame+ctx['after_frames'])
        require((int(link['start_frame']), int(link['end_frame'])) == (lo, hi), 'Context window mismatch')
        failure = int(link['history_first_failure_frame']) if link['history_first_failure_frame'] else None
        require(failure is None or 1 <= failure <= frame, 'Invalid historical failure frame')
        local = episode['first_failure_frame']
        local = int(local) if local and int(local) <= frame else None
        require(failure == (branch_history[key[0]] if branch_history[key[0]] is not None else local),
                'Event failure history mismatch')
        require(link['failure_phase'] == context_phase(failure, frame), 'Failure phase mismatch')
        # An episode can inherit an earlier signal from its prefix/checkpoint.
        local_failure = episode['first_failure_frame']
        if local_failure and int(local_failure) <= frame:
            require(failure is not None and failure <= int(local_failure), 'Missing prior failure history')
        needed.update((key[0], f) for f in range(lo, hi+1))
        actual[key] = link
    require(set(actual) == set(expected), 'Missing context event')
    observed = {}
    for row in rows:
        key = (row['episode_id'], int(row['frame']))
        require(key in needed and key not in observed, 'Unexpected/duplicate context snapshot')
        data = bytes.fromhex(row['ram_hex'])
        require(len(data) == 2048, 'Context lacks full RAM')
        f = key[1]; base = inputs[f-1] if 1 <= f <= len(inputs) else [0, 0, 0]
        expected_input = [base[0], overrides[key[0]].get(f, base[1]), base[2]]
        require([int(row[k]) for k in ('command', 'p1', 'p2')] == expected_input,
                'Context input mismatch')
        observed[key] = data
    require(set(observed) == needed, 'Missing context snapshot')
    require(counters['context_snapshots'] == len(rows) <= job['bounds']['max_context_snapshots']
            <= ctx['max_snapshots'], 'Context count/budget mismatch')
    require(counters['context_events'] == len(links), 'Context event count mismatch')
    for episode in episodes:
        failure_frame = episode['first_failure_frame']
        if ctx['first_failure'] and failure_frame:
            data = observed[(episode['episode_id'], int(failure_frame))]
            require(data[0x770] == 1 and data[0x772] == 3 and data[0xe] in {6, 11}
                    and data[0xe] == int(episode['first_failure_engine']),
                    'Failure signal contradicts captured RAM')
    definitions = {m['id']: m for m in job['milestones']}
    def matches(data, conditions):
        return all(lo <= data[address] <= hi for address, lo, hi in conditions)
    for event in events:
        key = (event['episode_id'], int(event['frame']))
        data = bytes.fromhex(event['ram_hex'])
        definition = definitions[event['milestone_id']]
        require(matches(data, definition['when']), 'Milestone predicate contradicts RAM')
        for name, address in job['watches']:
            if name in event:
                require(int(event[name]) == data[address], 'Watched value contradicts RAM')
        previous = observed.get((key[0], key[1]-1))
        if previous is not None:
            require(matches(previous, definition['previous']), 'Previous predicate contradicts RAM')
        if key in observed:
            require(observed[key] == bytes.fromhex(event['ram_hex']), 'Context/event RAM mismatch')
    for episode in episodes:
        key = (episode['episode_id'], int(episode['end_frame']))
        if key in observed:
            require(observed[key] == bytes.fromhex(episode['terminal_ram_hex']), 'Context/terminal RAM mismatch')
    return observed


def validate_episode_schedule(job, episodes, events, families):
    event_times = {(r['episode_id'], r['milestone_id']): int(r['frame']) for r in events}
    require(len(event_times) == len(events), 'Duplicate milestone event')
    expected = {'baseline': ('', '', job['branch_frame'], job['end_frame'])}
    expected.update({t['id']: ('baseline', '', job['branch_frame'], job['end_frame'])
                     for t in job['trials']})
    require(len(families) == len(job['continuations']), 'Family inventory mismatch')
    for family, actual in zip(job['continuations'], families):
        source, milestone = family['from_trial'], family['at_milestone']
        checkpoint = event_times.get((source, milestone))
        require((actual['family_id'], actual['parent_episode'], actual['milestone_id']) ==
                (family['id'], source, milestone), 'Family source mismatch')
        require(actual['status'] == ('hit' if checkpoint is not None else 'skipped'),
                'Family status contradicts checkpoint event')
        require(actual['checkpoint_frame'] == (str(checkpoint) if checkpoint is not None else ''),
                'Family checkpoint mismatch')
        require(int(actual['children']) == (len(family['trials']) if checkpoint is not None else 0),
                'Family child count mismatch')
        if checkpoint is not None:
            for trial in family['trials']:
                expected[trial['episode_id']] = (source, milestone, checkpoint, family['end_frame'])
    require([r['episode_id'] for r in episodes] == list(expected), 'Episode schedule mismatch')
    for episode in episodes:
        require((episode['parent_episode'], episode['checkpoint_id'], int(episode['branch_frame']),
                 int(episode['end_frame'])) == expected[episode['episode_id']],
                'Episode boundaries/source contradict configuration')


def validate_update_counts(job, episodes, counters):
    branch, end = job['branch_frame'], job['end_frame']
    root_count = 1 + len(job['trials'])
    children = [r for r in episodes if r['checkpoint_id']]
    updates = branch + (root_count + 1) * (end - branch)
    comparisons = end - branch
    for child in children:
        first, last = int(child['branch_frame']), int(child['end_frame'])
        updates += (last - first) + (last - branch)
        comparisons += last - first
    require(counters['emulated_frames'] == updates <= job['bounds']['max_emulated_frames'],
            'Exact emulated-frame count mismatch')
    require(counters['comparison_frames'] == comparisons, 'Exact comparison-frame count mismatch')


def episode_overrides(config):
    def masks(trial):
        return {f: h.button_mask(e['buttons']) for e in trial['edits']
                for f in range(e['frame'], e['frame']+e['length'])}
    roots = {'baseline': {}}
    roots.update({trial['id']: masks(trial) for trial in config['trials']})
    result = dict(roots)
    for family in config['continuations']:
        for trial in family['trials']:
            eid = family['from_trial']+'--'+family['id']+'--'+trial['id']
            result[eid] = dict(roots[family['from_trial']])
            result[eid].update(masks(trial))
    return result


def run(args):
    raw=args.config.read_bytes(); config=json.loads(raw)
    movie,lines,indices,inputs=h.read_movie(args.movie)
    job=validate_config(config,inputs); reference_files(job)
    candidates=exports(config,lines,indices)
    require(sha(args.rom)==h.ROM_SHA256,'Pinned ROM checksum mismatch')
    require(args.timeout>0 and args.timeout<float('inf'),'Timeout must be finite and positive')
    if args.check:
        require(args.out is None,'--check does not accept --out')
        print(json.dumps(dict(bounds=job['bounds'],possible_movies=len(candidates),distinct_movies=len(set(candidates.values())),emulation=False),sort_keys=True))
        return
    require(args.out is not None,'--out is required')
    args.out.mkdir(parents=True,exist_ok=False)
    worker=Path(__file__).with_suffix('.lua')
    manifest=dict(status='running',schema_version=3,started_at=h.now(),source=h.git_provenance(),
        movie=str(args.movie),rom=str(args.rom),runner=str(args.runner),config=config,bounds=job['bounds'],
        hashes_sha256=dict(movie=h.digest(movie),config=h.digest(raw),rom=sha(args.rom),runner=sha(args.runner),
            driver=sha(Path(__file__)),worker=sha(worker),legacy_helpers=sha(ROOT/'scripts/try_inputs.py'),v2_helpers=sha(ROOT/'scripts/try_inputs_v2.py'),context_module=sha(ROOT/'scripts/event_context_v3.lua')),
        note='Native event/section diagnostics only. No verified displayed finish, complete-state identity or new record claim.')
    started=time.perf_counter()
    try:
        job.update(rom=str(args.rom),out=str(args.out),inputs=inputs,context_module=str(ROOT/'scripts/event_context_v3.lua'))
        job_path=args.out/'job.lua'; job_path.write_text('return '+lua_value(job)+'\n')
        with (args.out/'runner.log').open('w') as log:
            subprocess.run([str(args.runner),str(worker)],env=dict(os.environ,SMB1_V3_JOB=str(job_path)),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=args.timeout)
        counters=dict(line.split('=',1) for line in (args.out/'complete.txt').read_text().splitlines())
        require(counters.pop('status')=='ok','Native worker did not finish')
        counters={key:int(value) for key,value in counters.items()}
        episodes=read_rows(args.out/'episodes.csv'); events=read_rows(args.out/'milestones-raw.csv')
        families=read_rows(args.out/'families.csv')
        expected=['baseline']+[t['id'] for t in config['trials']]
        require([f['family_id'] for f in families]==[f['id'] for f in config['continuations']],'Family inventory mismatch')
        for family,actual in zip(config['continuations'],families):
            require(actual['status'] in {'hit','skipped'},'Unknown family status')
            n=len(family['trials']) if actual['status']=='hit' else 0
            require(int(actual['children'])==n,'Child count mismatch')
            if n:
                expected += [family['from_trial']+'--'+family['id']+'--'+t['id'] for t in family['trials']]
        require([row['episode_id'] for row in episodes]==expected,'Episode inventory mismatch')
        require(counters['episodes']==len(expected)<=job['bounds']['max_episodes'],'Episode counter mismatch')
        require(counters['control_replays']==1+len(expected)-(len(config['trials'])+1)<=job['bounds']['max_control_replays'],'Control counter mismatch')
        require(counters['emulated_frames']<=job['bounds']['max_emulated_frames'],'Frame counter exceeds derived bound')
        validate_episode_schedule(job, episodes, events, families)
        validate_update_counts(job, episodes, counters)
        validate_context(job, inputs, episodes, events, read_rows(args.out/'context.csv'),
            read_rows(args.out/'context-events.csv'), episode_overrides(config), counters)
        episode_map={r['episode_id']:r for r in episodes}
        event_times={}; milestones={m['id']:m for m in job['milestones']}
        for row in events:
            key=(row['episode_id'],row['milestone_id'])
            require(key not in event_times and key[0] in episode_map and key[1] in milestones,'Invalid/duplicate event')
            frame=int(row['frame']); definition=milestones[key[1]]; episode=episode_map[key[0]]
            require(max(definition['start_frame'],int(episode['branch_frame'])+1)<=frame<=min(definition['end_frame'],int(episode['end_frame'])),'Event outside episode/window')
            require(len(bytes.fromhex(row['ram_hex']))==2048,'Event lacks full RAM snapshot')
            event_times[key]=frame
        for row in events:
            episode=episode_map[row['episode_id']]
            parent=episode['parent_episode']
            ref=job['references'].get(row['milestone_id'])
            parent_frame=event_times.get((parent,row['milestone_id']))
            # A parent's earlier contact before the child branch is not the
            # same episode event as a later child contact with that label.
            if parent_frame is not None and parent_frame<=int(episode['branch_frame']):
                parent_frame=None
            row.update(score_event(int(row['frame']),ref,parent_frame))
            row['reference_label']=ref['label'] if ref else ''
            row['kind']=milestones[row['milestone_id']]['kind']
            row['ram_sha256']=h.digest(bytes.fromhex(row['ram_hex']))
        raw_fields=['episode_id','milestone_id','frame','ram_hex']+[w[0] for w in job['watches']]
        write_rows(args.out/'milestones.csv',events,raw_fields+['reference_frames_earlier','parent_frames_earlier','reference_label','kind','ram_sha256'])
        out_movies=args.out/'candidates'; out_movies.mkdir()
        for row in episodes:
            require(len(bytes.fromhex(row['terminal_ram_hex']))==2048,'Episode lacks terminal RAM')
            (out_movies/(row['episode_id']+'.fm2')).write_bytes(candidates[row['episode_id']])
        manifest.update(status='complete',counters=counters,
            candidate_sha256={eid+'.fm2':h.digest(candidates[eid]) for eid in expected},
            distinct_movie_count=len({candidates[eid] for eid in expected}),
            reference_evidence_verified=True)
        print(f"Completed {len(episodes)} logical episodes, {counters['control_replays']} replay controls, {len(events)} milestone snapshots.")
        print('Native diagnostic deltas only; original-start FCEUX is required for timing claims.')
    except Exception as error:
        manifest.update(status='failed',error=str(error)); raise
    finally:
        manifest.update(finished_at=h.now(),wall_seconds=round(time.perf_counter()-started,6))
        manifest['outputs_sha256']={p.name:sha(p) for p in args.out.iterdir() if p.is_file() and p.name!='run.json'}
        (args.out/'run.json').write_text(json.dumps(manifest,indent=2)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,required=True)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--movie',type=Path,default=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2')
    parser.add_argument('--rom',type=Path,default=ROOT/'roms/Super Mario Bros. (Japan, USA).nes')
    parser.add_argument('--runner',type=Path,default=ROOT/'external/nesl/build/nesl')
    parser.add_argument('--timeout',type=float,default=180)
    args=parser.parse_args()
    for key in ('config','out','movie','rom','runner'):
        value=getattr(args,key)
        if value is not None:setattr(args,key,value.expanduser().resolve())
    try:run(args)
    except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as error:
        parser.exit(1,f'V3 harness error: {error}\n')


if __name__=='__main__':main()
