#!/usr/bin/env python3
"""Check completed E039 artifacts; --write creates compact evidence, never gameplay."""
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT/'local/experiments/E039/joint-001'
COMMIT = '04889728a896bff11bd054f76fd58a05dd28c206'
BUTTONS = 'RLDUTSBA'
FIELDS = ('frame,x,signed_speed,score,phase,loaded,y,yhigh,yspeed,state,engine,force,xsub,'
          'y_fraction,y_dummy,cached_speed,facing,moving,collision,side_timer,pointer,entrance,camera,masks_hex').split(',')
OUTPUTS = {'controls.csv', 'layers.csv', 'paths.csv', 'useful.csv', 'entries.csv', 'continuations.csv'}
MEMORY = {'y':0xce, 'yhigh':0xb5, 'state':0x1d, 'engine':0xe, 'force':0x705,
          'xsub':0x400, 'y_fraction':0x433, 'y_dummy':0x416, 'cached_speed':0x700,
          'facing':0x33, 'moving':0x45, 'collision':0x490, 'side_timer':0x785,
          'pointer':0x750, 'entrance':0x751}


def digest(data): return hashlib.sha256(data).hexdigest()
def sha(path): return digest(path.read_bytes())
def read(path): return json.loads(path.read_text())
def blob(value): return (json.dumps(value, indent=2)+'\n').encode()
def signed(value): return value-256 if value >= 128 else value


def rows(path, fields=None):
    with path.open(newline='') as stream:
        reader = csv.DictReader(stream)
        if fields is not None:
            assert reader.fieldnames == fields, (path, reader.fieldnames)
        for row in reader:
            assert None not in row and all(v is not None for v in row.values()), path
            yield row


def csv_blob(values, fields):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
    writer.writeheader(); writer.writerows(values)
    return stream.getvalue().encode()


def git_bytes(name):
    return subprocess.check_output(['git', '-C', str(ROOT), 'show', f'{COMMIT}:{name}'],
                                   stderr=subprocess.DEVNULL)


def movie(path):
    lines = path.read_bytes().splitlines(keepends=True)
    indices, inputs = [], []
    for index, line in enumerate(lines):
        if not line.startswith(b'|'):
            continue
        parts = line.rstrip(b'\r\n').decode('ascii').split('|')
        assert len(parts) == 6 and parts[0] == parts[4] == parts[5] == ''
        assert parts[1] in ('0', '1', '2')
        pads = []
        for pad in parts[2:4]:
            assert len(pad) == 8 and all(c in (b, '.', ' ') for c,b in zip(pad,BUTTONS))
            pads.append(sum(1 << (7-i) for i,c in enumerate(pad) if c not in '. '))
        indices.append(index); inputs.append([int(parts[1]), *pads])
    return lines, indices, inputs


def edited_movie(lines, indices, branch, masks):
    result = list(lines)
    for frame, mask in enumerate(masks, branch+1):
        index = indices[frame-1]
        pieces = result[index].split(b'|')
        pieces[2] = ''.join(b if mask & (1 << (7-i)) else '.'
                            for i,b in enumerate(BUTTONS)).encode()
        result[index] = b'|'.join(pieces)
    return b''.join(result)


def lua_value(value):
    if isinstance(value, str):
        return '"'+''.join('\\%03d' % byte for byte in value.encode())+'"'
    if type(value) is int:
        return str(value)
    if isinstance(value, list):
        return '{'+','.join(map(lua_value,value))+'}'
    if isinstance(value, dict):
        return '{'+','.join('['+lua_value(k)+']='+lua_value(v) for k,v in value.items())+'}'
    raise AssertionError(type(value))


def distance(x, plan):
    return max(plan['goal_x_min']-x, 0, x-(plan['goal_x_max_exclusive']-1/256))


def physics(row, plan, with_ram=False):
    result = {k:(row[k] if k == 'masks_hex' else float(row[k]) if k in ('x','score') else int(row[k]))
              for k in FIELDS}
    frame, x = result['frame'], result['x']
    masks = bytes.fromhex(result['masks_hex'])
    assert masks.hex() == result['masks_hex'] and len(masks) == frame-plan['branch']
    assert plan['branch'] < frame <= plan['last'] and set(masks) <= set(plan['actions'])
    assert 0 <= x < 65536 and x*256 == int(x*256)
    assert 0 <= result['camera'] < 65536
    assert -128 <= result['signed_speed'] < 128 and -128 <= result['yspeed'] < 128
    assert all(0 <= result[k] <= 255 for k in MEMORY)
    assert int(x*256) % 256 == result['xsub']
    loaded = result['pointer'] == 2 and result['entrance'] == 0
    assert result['loaded'] == int(loaded)
    if loaded:
        expected = plan['loaded_bonus']-distance(x,plan)-distance(x+3*result['signed_speed']/16,plan)/2-abs(result['y']-plan['goal_y'])/2
        phase = 8 if x < plan['near_wall_x'] else 5 if result['state'] == 0 else 6 if result['yspeed'] < 0 else 7
    else:
        stop_x = x + max(result['signed_speed'],0)**2/57
        approach_y = plan['goal_y'] if x < plan['near_wall_x'] else 128
        expected = -max(plan['load_camera_goal']-result['camera'],0)-max(stop_x-plan['turn_x_goal'],0)/2-abs(result['y']-approach_y)/4
        phase = (1 if result['cached_speed'] >= 25 else 2) if result['state'] == 0 else 3 if result['yspeed'] < 0 else 4
    assert abs(result['score']-expected) < 1e-9, (frame,result['score'],expected)
    assert result['phase'] == phase
    if with_ram:
        memory = bytes.fromhex(row['ram_hex'])
        assert len(memory) == 2048 and memory.hex() == row['ram_hex']
        assert all(result[k] == memory[a] for k,a in MEMORY.items())
        assert result['signed_speed'] == signed(memory[0x57])
        assert result['yspeed'] == signed(memory[0x9f])
        assert x == memory[0x6d]*256+memory[0x86]+memory[0x400]/256
        assert result['camera'] == memory[0x71a]*256+memory[0x71c]
        assert all(memory[a] == v for a,v in {0x75f:7,0x75c:3,0x770:1,0x772:3,0xe:3,0x74e:3}.items())
        result['ram_sha256'] = digest(memory)
    return result


def entry_order(row):
    return (not(row['pointer'] == 2 and row['entrance'] == 0), row['frame'],
            abs(row['x']-row['camera']), bytes.fromhex(row['masks_hex']))


def target(memory, predicate):
    return all(memory[int(address,16)] == value for address,value in predicate.items())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    manifest = read(RUN/'search.json')
    assert manifest['status'] == 'complete', 'Catalog requires completed search and exports'
    assert manifest['source'] == {'commit':COMMIT, 'dirty':False}
    definition = read(HERE/'definition.json'); plan = read(HERE/'plan.json')
    assert manifest['config'] == plan and len(definition['files_sha256']) == 17
    assert git_bytes(str((HERE/'definition.json').relative_to(ROOT))) == (HERE/'definition.json').read_bytes()
    pin_evidence = []
    for name, expected in definition['files_sha256'].items():
        assert re.fullmatch('[0-9a-f]{64}', expected)
        # The README may acquire findings. Check its original committed definition;
        # all executable, data and external pins must also match current bytes.
        if name.startswith(('external/','local/')) or name == plan['parent']:
            origin, data = 'current external or original parent file', (ROOT/name).read_bytes()
        else:
            origin, data = 'recorded clean source commit', git_bytes(name)
        assert digest(data) == expected, name
        if name != str((HERE/'README.md').relative_to(ROOT)):
            assert sha(ROOT/name) == expected, name
        pin_evidence.append(dict(path=name, sha256=expected, verified_from=origin))
    toolchain = read(ROOT/'toolchain.json')
    paths = dict(movie=ROOT/plan['parent'], rom=ROOT/toolchain['baseline']['local_rom_path'],
                 runner=ROOT/toolchain['nesl']['executable_path'], driver=HERE/'search.py',
                 worker=HERE/'search.lua', exporter=HERE/'export_entry.py', plan=HERE/'plan.json',
                 definition=HERE/'definition.json', harness=ROOT/'scripts/try_inputs.py', toolchain=ROOT/'toolchain.json')
    assert manifest['hashes'] == {key:sha(path) for key,path in paths.items()}
    assert manifest['hashes']['rom'] == toolchain['baseline']['rom_file_sha256']
    assert manifest['hashes']['movie'] == plan['parent_sha256']
    assert set(manifest['outputs_sha256']) == OUTPUTS
    assert {p.name for p in RUN.glob('*.csv')} == OUTPUTS
    for name, expected in manifest['outputs_sha256'].items():
        assert sha(RUN/name) == expected, name
    lines, indices, inputs = movie(paths['movie'])
    anchors = []
    for anchor in plan['anchors']:
        path = ROOT/anchor['movie']; assert sha(path) == anchor['sha256']
        _, _, source_inputs = movie(path)
        assert len(source_inputs) == len(inputs)
        assert source_inputs[:plan['branch']] == inputs[:plan['branch']]
        assert all((a[0],a[2]) == (b[0],b[2]) for a,b in zip(source_inputs,inputs))
        assert not any(r[0] for r in source_inputs[plan['branch']:plan['transition_end']])
        assert all(r[1] in plan['actions'] for r in source_inputs[plan['branch']:plan['last']])
        anchors.append(dict(id=anchor['id'], masks={f:source_inputs[f-1][1]
                       for f in range(plan['branch']+1,plan['transition_end']+1)}))
    forwarded = ('branch','last','transition_end','actions','width','phase_quota','phases',
                 'per_bucket','keep_final','maximum_expansions','continuation_limit','maximum_continuation_frames',
                 'goal_x_min','goal_x_max_exclusive','goal_y','near_wall_x','baseline_room_ready',
                 'load_camera_goal','turn_x_goal','loaded_bonus')
    job = {key:plan[key] for key in forwarded}
    job.update(rom=str(paths['rom']), out=str(RUN), inputs=inputs, anchors=anchors,
               bucket_addresses=list(plan['bucket_fields'].values()),
               room_predicate=[[int(a,16),v] for a,v in plan['room_predicate'].items()])
    assert (RUN/'job.lua').read_bytes() == ('return '+lua_value(job)+'\n').encode()
    assert manifest['job_sha256'] == sha(RUN/'job.lua')
    controls = list(rows(RUN/'controls.csv', ['anchor_id','first_entry','room_ready','terminal_ram_hex']))
    assert [r['anchor_id'] for r in controls] == [a['id'] for a in anchors]
    for control in controls:
        memory = bytes.fromhex(control['terminal_ram_hex']); assert len(memory) == 2048
        entry = int(control['first_entry']) if control['first_entry'] else None
        ready = int(control['room_ready']) if control['room_ready'] else None
        assert entry is None or plan['branch'] < entry <= plan['transition_end']
        assert ready is None or plan['branch'] < ready <= plan['transition_end']
        assert not target(memory,plan['room_predicate']) or ready is not None
    assert controls[0]['first_entry'] == '16549' and controls[0]['room_ready'] == str(plan['baseline_room_ready'])

    entries, by_frame, groups = {}, Counter(), {}
    for index, row in enumerate(rows(RUN/'entries.csv', ['entry_id',*FIELDS,'ram_hex']),1):
        assert int(row['entry_id']) == index
        item = physics(row,plan,with_ram=True); item['entry_id'] = index
        entries[index] = item; by_frame[item['frame']] += 1
        key = (item['frame'],item['pointer'],item['entrance'])
        if key not in groups or entry_order(item) < entry_order(groups[key]):
            groups[key] = item
    group_order = sorted(groups.values(),key=entry_order)
    selected = group_order[:plan['continuation_limit']]
    group_ids = {r['entry_id'] for r in selected}
    fill = [r for r in sorted(entries.values(),key=entry_order) if r['entry_id'] not in group_ids]
    selected += fill[:plan['continuation_limit']-len(selected)]
    selected.sort(key=entry_order)
    selected_ids = [r['entry_id'] for r in selected]
    continuations = list(rows(RUN/'continuations.csv', ['entry_id','entry_frame','room_ready','continuation_frames','terminal_ram_hex']))
    assert [int(r['entry_id']) for r in continuations] == selected_ids
    assert len(selected) <= plan['continuation_limit'] == 64
    selection, room_times, continuation_frames = [], [], 0
    control_ram = bytes.fromhex(controls[0]['terminal_ram_hex'])
    for rank, (entry, continuation) in enumerate(zip(selected,continuations),1):
        assert int(continuation['entry_frame']) == entry['frame']
        count = plan['transition_end']-entry['frame']
        assert int(continuation['continuation_frames']) == count
        continuation_frames += count
        ready = int(continuation['room_ready']) if continuation['room_ready'] else None
        if ready is not None:
            assert entry['frame'] < ready <= plan['transition_end']; room_times.append(ready)
        memory = bytes.fromhex(continuation['terminal_ram_hex']); assert len(memory) == 2048
        terminal_target = target(memory,plan['room_predicate'])
        assert not terminal_target or ready is not None
        # The terminal RAM can imply a hit, but cannot independently locate the first hit.
        if ready == plan['transition_end']:
            assert terminal_target
        selection.append(dict(rank=rank,entry_id=entry['entry_id'],selection='group' if entry['entry_id'] in group_ids else 'fill',
            frame=entry['frame'],x=entry['x'],y=entry['y'],signed_speed=entry['signed_speed'],
            cached_speed=entry['cached_speed'],force=entry['force'],xsub=entry['xsub'],
            state=entry['state'],facing=entry['facing'],moving=entry['moving'],camera=entry['camera'],
            pointer=entry['pointer'],entrance=entry['entrance'],entry_ram_sha256=entry['ram_sha256'],
            masks_sha256=digest(bytes.fromhex(entry['masks_hex'])),room_ready=ready,
            frames_saved=plan['baseline_room_ready']-ready if ready is not None else None,
            continuation_frames=count,terminal_matches_target=terminal_target,
            terminal_matches_r000_full_ram=(memory == control_ram),terminal_ram_sha256=digest(memory),
            terminal_world=memory[0x75f],terminal_level=memory[0x75c],terminal_mode=memory[0x770],
            terminal_task=memory[0x772],terminal_engine=memory[0xe],terminal_type=memory[0x74e],
            terminal_pointer=memory[0x750],terminal_entrance=memory[0x751],terminal_xpage=memory[0x6d]))
    assert continuation_frames <= plan['maximum_continuation_frames'] == 22400

    layers = list(rows(RUN/'layers.csv', ['frame','expanded','generated_active','retained','best_goal_score',
                                         'baseline_goal_score','protected_paths','entry_count']))
    assert layers and len(layers) <= plan['last']-plan['branch']
    expanded, retained, cumulative_entries = 0, 1, 0
    for offset, layer in enumerate(layers,1):
        frame = int(layer['frame']); assert frame == plan['branch']+offset
        delta = retained*len(plan['actions'])
        assert int(layer['expanded']) == expanded+delta
        expanded += delta
        generated, retained, protected = (int(layer[k]) for k in ('generated_active','retained','protected_paths'))
        assert 0 <= generated <= delta and generated+by_frame[frame] <= delta
        assert 0 <= protected <= len(anchors) and protected <= retained <= plan['width']
        assert retained <= generated+protected
        cumulative_entries += by_frame[frame]
        assert int(layer['entry_count']) == cumulative_entries
        assert bool(layer['best_goal_score']) == (generated > 0)
        if retained == 0:
            assert offset == len(layers)
    assert int(layers[-1]['frame']) == plan['last'] or retained == 0
    assert cumulative_entries == len(entries) and expanded <= plan['maximum_expansions']
    layer_map = {int(r['frame']):r for r in layers}
    useful_counts = defaultdict(Counter)
    useful_examples = {}
    useful_milestones = {}
    for row in rows(RUN/'useful.csv', ['reason',*FIELDS]):
        item = physics(row,plan); assert item['frame'] in layer_map and item['engine'] == 8 and item['yhigh'] == 1
        reason = row['reason']
        assert reason in ('early_destination','return_ground','pipe_clearance','alignment','leftward_position_lead')
        if reason == 'early_destination': assert item['loaded']
        elif reason == 'return_ground': assert item['loaded'] and item['state'] == 0 and item['signed_speed'] <= 0
        elif reason == 'pipe_clearance': assert 3392 <= item['x'] < 3424 and item['y'] <= 87
        elif reason == 'alignment': assert item['loaded'] and plan['goal_x_min'] <= item['x'] < plan['goal_x_max_exclusive']
        else: assert item['loaded']
        useful_counts[item['frame']][reason] += 1
        if reason not in useful_examples or (item['frame'],-item['score'],bytes.fromhex(item['masks_hex'])) < (useful_examples[reason]['frame'],-useful_examples[reason]['score'],bytes.fromhex(useful_examples[reason]['masks_hex'])):
            useful_examples[reason] = item
        for label, condition in {
            'loaded': item['loaded'],
            'loaded_left': item['loaded'] and item['signed_speed'] < 0,
            'loaded_ground_left': item['loaded'] and item['state'] == 0 and item['signed_speed'] < 0,
            'loaded_fast_left': item['loaded'] and item['signed_speed'] <= -25,
            'loaded_pipe_top': item['loaded'] and item['state'] == 0 and item['y'] == 80,
        }.items():
            if condition and (label not in useful_milestones or
                (item['frame'],item['x'],bytes.fromhex(item['masks_hex'])) <
                (useful_milestones[label]['frame'],useful_milestones[label]['x'],bytes.fromhex(useful_milestones[label]['masks_hex']))):
                useful_milestones[label] = item
    paths = list(rows(RUN/'paths.csv', ['kind','rank',*FIELDS]))
    unique, candidate_hashes, provenance, by_masks = set(), {}, {}, {}
    layer_paths, final_paths, entry_paths = [], [], []
    for row in paths:
        item = physics(row,plan); rank = int(row['rank']); assert rank >= 1
        kind = row['kind']; assert kind in ('layer_goal','final_goal','entry_selected')
        if kind == 'layer_goal':
            assert rank == 1 and item['score'] == float(layer_map[item['frame']]['best_goal_score'])
            layer_paths.append(item['frame'])
        elif kind == 'final_goal':
            assert item['frame'] == int(layers[-1]['frame']) and rank == len(final_paths)+1
            final_paths.append(item)
        else:
            assert rank == len(entry_paths)+1 and rank <= len(selected)
            assert all(item[key] == selected[rank-1][key] for key in FIELDS)
            entry_paths.append(item)
        masks = bytes.fromhex(item['masks_hex'])
        if masks in unique:
            continue
        unique.add(masks)
        name = f'{kind}-{item["frame"]}-{rank}.fm2'
        content = edited_movie(lines,indices,plan['branch'],masks)
        assert (RUN/'candidates'/name).read_bytes() == content, name
        candidate_hashes[name] = digest(content); by_masks[masks] = name
        provenance[name] = dict(kind=kind,frame=item['frame'],rank=rank,edited_rows=len(masks),masks_sha256=digest(masks))
    assert layer_paths == [int(r['frame']) for r in layers if int(r['generated_active']) > 0]
    assert len(final_paths) == min(plan['keep_final'],retained) and len(entry_paths) == len(selected)
    assert len(paths) == len(layer_paths)+len(final_paths)+len(entry_paths)
    assert candidate_hashes == manifest['candidate_sha256'] and provenance == manifest['candidate_provenance']
    assert {p.name for p in (RUN/'candidates').iterdir()} == set(candidate_hashes)
    for row, entry in zip(selection,selected):
        name = by_masks[bytes.fromhex(entry['masks_hex'])]
        row['movie'] = name; row['movie_sha256'] = candidate_hashes[name]
    retained_movies = []
    retained_manifest = HERE/'retained-candidates.json'
    if retained_manifest.exists():
        for retained in read(retained_manifest):
            assert retained['sha256'] != plan['parent_sha256'], 'Retained changed witness is the unchanged parent'
            if 'source_movie' in retained:
                assert retained['source_movie'] in candidate_hashes
                assert sha(ROOT/retained['path']) == retained['sha256'] == candidate_hashes[retained['source_movie']]
            else:
                assert retained['source_archive'] == 'useful.csv'
                masks=bytes.fromhex(retained['masks_hex'])
                assert digest(masks) == retained['masks_sha256']
                matching=[r for r in rows(RUN/'useful.csv') if int(r['frame']) == retained['source_frame'] and r['masks_hex'] == masks.hex()]
                assert len(matching) == 1
                item=physics(matching[0],plan)
                assert all(str(matching[0][key]) == value for key,value in retained['observation'].items())
                content=edited_movie(lines,indices,plan['branch'],masks)
                assert (ROOT/retained['path']).read_bytes() == content
                assert digest(content) == retained['sha256']
            _, _, retained_inputs = movie(ROOT/retained['path'])
            changed = [index+1 for index,(original,current) in enumerate(zip(inputs,retained_inputs)) if original != current]
            assert changed and len(retained_inputs) == len(inputs)
            assert min(changed) > plan['branch'] and max(changed) <= plan['last']
            assert all((a[0],a[2]) == (b[0],b[2]) for a,b in zip(inputs,retained_inputs))
            assert retained['changed_rows'] == len(changed)
            assert retained['first_changed_frame'] == changed[0] and retained['last_changed_frame'] == changed[-1]
            retained_movies.append(retained)
    for item in [*useful_examples.values(),*useful_milestones.values()]:
        masks=bytes.fromhex(item['masks_hex'])
        item['matching_anchor_prefixes']=[a['id'] for a in anchors if masks == bytes(a['masks'][frame] for frame in range(plan['branch']+1,item['frame']+1))]
        item['matches_r000_prefix']='r000' in item['matching_anchor_prefixes']
    best = min(room_times) if room_times else None
    counts = dict(adaptive_expansions=expanded, generated_entry_states=len(entries),
        terminal_continuations=len(selected),continuation_frames=continuation_frames,
        baseline_room_ready=plan['baseline_room_ready'],best_room_ready=best,
        observed_room_frames_saved=plan['baseline_room_ready']-best if best is not None else None,
        automatic_anchor_continuations=6)
    assert all(manifest[key] == value for key,value in counts.items())
    marker = f'{expanded}\n{len(selected)}\n{continuation_frames}\n{plan["baseline_room_ready"]}\n{best if best is not None else ""}\n'
    assert (RUN/'complete.txt').read_text() == marker
    screening = []
    for layer in layers:
        frame = int(layer['frame'])
        screening.append(dict(**layer,new_entry_states=by_frame[frame],
            **{reason:useful_counts[frame][reason] for reason in ('early_destination','return_ground','pipe_clearance','alignment','leftward_position_lead')}))
    artifacts = {'source-run.json':blob(manifest), 'definition-verification.json':blob(dict(
        source_commit=COMMIT,definition_sha256=sha(HERE/'definition.json'),pins=pin_evidence)),
        'controls.csv':(RUN/'controls.csv').read_bytes(),
        'layer-screening.csv':csv_blob(screening,list(screening[0])),
        'useful-examples.json':blob(dict(scope='Earliest recorded example of each useful label and listed milestone among the archived useful rows, not all generated states. Labels involving baseline state are worker observations, not recomputed from an unlogged baseline trajectory.',examples=useful_examples,milestones=useful_milestones)),
        'entry-selection.csv':csv_blob(selection,list(selection[0]) if selection else ['rank','entry_id'])}
    summary = dict(status='earlier_room_unverified' if best is not None and best < plan['baseline_room_ready'] else 'no_gain',
        **counts,source_run=str(RUN.relative_to(ROOT)),source_run_sha256=sha(RUN/'search.json'),
        complete_marker_sha256=sha(RUN/'complete.txt'),run_log_sha256=sha(RUN/'run.log'),
        pinned_files_verified=17,job_reconstructed=True,exported_movies_reconstructed=len(candidate_hashes),
        layers=len(layers),useful_rows=sum(sum(c.values()) for c in useful_counts.values()),
        entry_groups=len(groups),selected_group_representatives=len(group_ids),
        selected_fill_entries=len(selected)-len(group_ids),excluded_entry_states=len(entries)-len(selected),
        earliest_entry_frame=min(by_frame) if by_frame else None,
        entry_frame_distribution={str(k):v for k,v in sorted(by_frame.items())},
        entry_destination_distribution={f'{p}:{e}':sum(r['pointer'] == p and r['entrance'] == e for r in entries.values())
                                        for p,e in sorted({(r['pointer'],r['entrance']) for r in entries.values()})},
        selected_terminal_full_ram_equal_r000=sum(r['terminal_matches_r000_full_ram'] for r in selection),
        selected_terminal_full_ram_different_r000=sum(not r['terminal_matches_r000_full_ram'] for r in selection),
        retained_candidates=retained_movies,
        room_observation_distribution=dict(sorted(Counter(r['room_ready'] or 'none' for r in continuations).items())),
        archive_hashes=manifest['outputs_sha256'],
        outputs_sha256={name:digest(data) for name,data in artifacts.items()},
        scope='Offline consistency and exact input reconstruction for the declared heuristic beam. All entry rows are checked; compact evidence retains only selected entry fields and full source hashes. Water-ready frames are recorded native observations, not independently inferable from terminal RAM. Protected repeats and full-savestate assertions are evidenced by completion of the pinned worker, not a second replay by this catalog. Useful baseline-relative labels cannot be independently recomputed without the unlogged baseline trajectory. No global optimality or calibrated full-run gain is claimed.')
    artifacts['summary.json'] = blob(summary)
    destination = HERE/'evidence'
    if args.write:
        destination.mkdir(exist_ok=True)
        for name,data in artifacts.items():
            (destination/name).write_bytes(data)
    else:
        for name,data in artifacts.items():
            assert (destination/name).read_bytes() == data, name
    print(json.dumps(dict(status=summary['status'],**counts,exported_movies_reconstructed=len(candidate_hashes))))


if __name__ == '__main__':
    main()
