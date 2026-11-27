#!/usr/bin/env python3
"""Report inventory transitions from archived full-RAM observations, offline.

Usage: report_inventory_events.py RUN_DIR [RUN_DIR ...] [--out NEW.jsonl]
Adapters: completed V2/V3 runs, completed-frame FCEUX archives, and E043-style
native observation archives. No emulator, input generation, scoring or pruning.
Output is deterministic JSONL: run, episode, then selected transition records.
--out creates a new file outside all input directories; default is stdout.

All edges describe sampled bytes, not proven object identity or executed code.
Even adjacent after-frame snapshots cannot exclude an erase/rebirth within one
update. Timer increases are not evidence of an initialization attempt. Raw
bounding boxes and offscreen masks can be stale or inapplicable for an object.
Hash checks establish archive integrity, not independent gameplay certification.
"""
import argparse
import copy
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
HASH = re.compile(r'[0-9a-f]{64}\Z')
COMMIT = re.compile(r'[0-9a-f]{40}\Z')
EPISODE = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,254}\Z')
RAM_HEX = re.compile(r'[0-9a-fA-F]{4096}\Z')
ROM_SHA256 = 'f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de'
ROM_DEFINITION_KEY = 'roms/Super Mario Bros. (Japan, USA).nes'
NATIVE_DEFINITION = 'experiments/E043-screen-edge-ending/definition.json'
TIMER_ADDRESSES = {
    'timer_control': 0x747,
    **{'enemy_frame_timer'+str(i): 0x78a+i for i in range(5)},
    # EnemyFrameTimer+5 and FrenzyEnemyTimer are the SAME byte, not two events.
    'frenzy_enemy_timer': 0x78f,
    **{'enemy_interval_timer'+str(i): 0x796+i for i in range(6)},
}
SLOT_ADDRESSES = {
    'flag': 0x0f, 'id': 0x16, 'state': 0x1e, 'page': 0x6e,
    'x': 0x87, 'x_fraction': 0x401, 'y': 0xcf, 'y_high': 0xb6,
    'speed_raw': 0x58, 'direction': 0x46, 'y_speed_raw': 0xa0,
    'y_force_raw': 0x434, 'y_position_fraction_raw': 0x417,
    'collision_bits_raw': 0x491, 'offscreen_mask_raw': 0x3d8,
    'bounding_box_control_raw': 0x49a,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked_hash(value, label):
    require(isinstance(value, str) and HASH.fullmatch(value), 'Invalid SHA256: '+label)
    return value


def number(value, label):
    require((type(value) is int and value >= 0) or
            (isinstance(value, str) and re.fullmatch(r'0|[1-9][0-9]*', value)),
            'Invalid nonnegative integer: '+label)
    return int(value)


def signed(value):
    return value if value < 128 else value-256


def source_provenance(value):
    require(isinstance(value, dict) and isinstance(value.get('commit'), str)
            and COMMIT.fullmatch(value['commit']) and type(value.get('dirty')) is bool,
            'Missing/invalid source provenance')
    return value


def hash_mapping(value, label):
    require(isinstance(value, dict) and value, 'Missing '+label)
    for key, item in value.items():
        require(isinstance(key, str), 'Invalid hash label')
        checked_hash(item, label+'/'+key)
    return value


def safe_file(root, relative):
    root = Path(root).resolve()
    require(isinstance(relative, str) and relative and
            not Path(relative).is_absolute() and '..' not in Path(relative).parts,
            'Unsafe relative path: '+str(relative))
    path = (root / relative).resolve()
    require(path.is_relative_to(root) and path.is_file(), 'Missing/unsafe file: '+relative)
    return path


def read_hashed(root, relative, expected):
    checked_hash(expected, relative)
    data = safe_file(root, relative).read_bytes()
    require(digest(data) == expected, 'File hash mismatch: '+relative)
    return data


def csv_rows(data, required, label):
    reader = csv.DictReader(io.StringIO(data.decode('utf-8'), newline=''))
    names = reader.fieldnames or []
    require(len(names) == len(set(names)) and required <= set(names), 'Invalid CSV header: '+label)
    result = []
    for ordinal, row in enumerate(reader, 1):
        require(None not in row and all(v is not None for v in row.values()), 'Malformed CSV row: '+label)
        result.append((ordinal, row))
    return result


def decode_ram(ram):
    """Decode exact bytes; no initializer, collision eligibility or room inference."""
    require(isinstance(ram, (bytes, bytearray)) and len(ram) == 2048, 'Expected 2048 RAM bytes')
    slots = []
    for slot in range(6):
        item = {name: ram[address+slot] for name, address in SLOT_ADDRESSES.items()}
        item.update(slot=slot,
            x_256=(item['page']*256+item['x'])*256+item['x_fraction'],
            speed=signed(item['speed_raw']), y_speed=signed(item['y_speed_raw']),
            bounding_box_raw=list(ram[0x4b0+4*slot:0x4b4+4*slot]),
            occupied_flag=bool(item['flag']),
            dispatch_kind=('inactive' if not item['flag'] else
                           'linked_duplicate' if item['flag'] & 128 else 'ordinary'),
            duplicate_parent_slot_raw=(item['flag'] & 15) if item['flag'] & 128 else None)
        slots.append(item)
    context = dict(
        world=ram[0x75f], level=ram[0x75c], mode=ram[0x770], task=ram[0x772], engine=ram[0x0e],
        area_type=ram[0x74e],
        selected_destination=dict(area_pointer=ram[0x750], entrance_page=ram[0x751]),
        alt_entrance_control_raw=ram[0x752],
        parser_raw=dict(area_data_offset=ram[0x72c], enemy_data_offset=ram[0x739],
                        enemy_object_page=ram[0x73a], enemy_object_page_select=ram[0x73b]),
        loaded_pointer_bytes=list(ram[0xe7:0xeb]),
        area_data_pointer=ram[0xe7]+256*ram[0xe8], enemy_data_pointer=ram[0xe9]+256*ram[0xea],
        player=dict(x_256=(ram[0x6d]*256+ram[0x86])*256+ram[0x400], y=ram[0xce],
                    y_high=ram[0xb5], speed_raw=ram[0x57], speed=signed(ram[0x57]),
                    y_speed_raw=ram[0x9f], state=ram[0x1d], facing=ram[0x33], moving=ram[0x45],
                    collision_bits_raw=ram[0x490], bounding_box_raw=list(ram[0x4ac:0x4b0])),
        camera_pixels=256*ram[0x71a]+ram[0x71c], internal_frame_counter=ram[0x09],
        internal_counter_parity=ram[0x09] & 1, interval_timer=ram[0x77f],
        shared_enemy_offscreen_bits_raw=ram[0x3d1],
        ordinary_occupied_flags=sum(bool(s['flag']) for s in slots[:5]),
        all_occupied_flags=sum(bool(s['flag']) for s in slots),
        death_signal=ram[0x770] == 1 and ram[0x772] == 3 and ram[0x0e] in (6, 11))
    return dict(context=context, slots=slots, timers={k: ram[a] for k, a in TIMER_ADDRESSES.items()})


def changes(before, after, names):
    return [dict(field=name, before=before[name], after=after[name])
            for name in names if before[name] != after[name]]


def transitions(observations):
    """Return selected transitions from ONE history's observed snapshots.

    Items: {frame: nonnegative integer, ram: bytes, observations: [source refs]}.
    Samples are sorted; duplicate frames must already have been coalesced by an
    adapter. First samples and gaps never assert an activation/retirement time.
    Active segment tokens describe consecutive observed descriptors ONLY.
    """
    ordered = sorted(observations, key=lambda item: number(item['frame'], 'observation frame'))
    result, previous, before, segment = [], None, None, -1
    generations = [0]*6
    tokens = [None]*6
    for index, observation in enumerate(ordered):
        frame = number(observation['frame'], 'observation frame')
        require(previous is None or frame > previous['frame'], 'Duplicate observation frame')
        after = decode_ram(observation['ram'])
        gap = None if previous is None else frame-previous['frame']-1
        events = []
        boundary = previous is None or gap > 0
        if boundary:
            segment += 1
            generations, tokens = [0]*6, [None]*6
            if previous is None:
                events.append(dict(kind='observation_boundary', reason='first_sample'))
            else:
                events.append(dict(kind='observation_gap', missing_start=previous['frame']+1,
                                   missing_end=frame-1, missing_frames=gap))
                for slot, (old, new) in enumerate(zip(before['slots'], after['slots'])):
                    delta = changes(old, new, SLOT_ADDRESSES)
                    if delta:
                        events.append(dict(kind='endpoint_change_across_gap', slot=slot, changes=delta,
                                           timing='unknown_within_unsampled_interval'))
                for group in ('context', 'timers'):
                    delta = changes(before[group], after[group], after[group])
                    if delta:
                        events.append(dict(kind='endpoint_change_across_gap', group=group, changes=delta,
                                           timing='unknown_within_unsampled_interval'))
            if after['context']['death_signal']:
                events.append(dict(kind='death_signal_at_boundary', timing='state_observed_only'))
        else:
            for slot, (old, new) in enumerate(zip(before['slots'], after['slots'])):
                was, now = bool(old['flag']), bool(new['flag'])
                if not was and now:
                    events.append(dict(kind='slot_activation_observed', slot=slot,
                                       identity='initializer_and_hidden_lifetimes_unknown'))
                    tokens[slot] = None
                elif was and not now:
                    events.append(dict(kind='slot_retirement_observed', slot=slot,
                                       identity='cause_and_hidden_lifetimes_unknown'))
                    tokens[slot] = None
                elif was and now:
                    delta = changes(old, new, ('flag', 'id'))
                    if delta:
                        events.append(dict(kind='active_descriptor_change', slot=slot, changes=delta,
                                           identity='replacement_or_transformation_unknown'))
                        tokens[slot] = None
                    for field, kind in [('state', 'slot_state_change'), ('direction', 'slot_direction_change'),
                                        ('offscreen_mask_raw', 'offscreen_mask_changed'),
                                        ('collision_bits_raw', 'collision_bits_changed')]:
                        if old[field] != new[field]:
                            events.append(dict(kind=kind, slot=slot,
                                               changes=changes(old, new, (field,))))
                elif old['id'] != new['id']:
                    events.append(dict(kind='inactive_descriptor_change', slot=slot,
                                       changes=changes(old, new, ('id',)), identity='inactive_storage_only'))
            for timer, new in after['timers'].items():
                old = before['timers'][timer]
                kind = ('timer_reload_observed' if new > old else
                        'timer_reset_observed' if new == 0 and old > 1 else
                        'timer_decrease_observed' if old-new > 1 else None)
                if kind:
                    events.append(dict(kind=kind, timer=timer, address=TIMER_ADDRESSES[timer],
                                       before=old, after=new, interpretation='net_byte_change_only'))
            for fields, kind in [
                    (('mode', 'task', 'engine'), 'control_state_change'),
                    (('selected_destination',), 'selected_destination_change'),
                    (('loaded_pointer_bytes',), 'loaded_pointer_bytes_change'),
                    (('world', 'level', 'area_type'), 'world_level_type_bytes_change')]:
                delta = changes(before['context'], after['context'], fields)
                if delta:
                    events.append(dict(kind=kind, changes=delta))
            old_failure, new_failure = before['context']['death_signal'], after['context']['death_signal']
            if old_failure != new_failure:
                events.append(dict(kind='death_signal_started' if new_failure else 'death_signal_ended',
                                   meaning='same_byte_predicate_as_V2_V3_not_cause_or_attempt_count'))
        # A changed loaded pointer breaks observation-only scope, but does not
        # assert an InitializeArea call or visit. Selected destination never does.
        if before is not None and before['context']['loaded_pointer_bytes'] != after['context']['loaded_pointer_bytes']:
            tokens = [None]*6
        for slot, item in enumerate(after['slots']):
            if item['flag']:
                if tokens[slot] is None:
                    generations[slot] += 1
                    tokens[slot] = f'observed:{segment}:slot{slot}:segment{generations[slot]}'
            else:
                tokens[slot] = None
            item['active_segment_token'] = tokens[slot]
        refs = copy.deepcopy(observation.get('observations', []))
        for ref in refs:
            if ref.get('kind') == 'milestone':
                events.append(dict(kind='recorded_event_reference', reference=ref))
            for event in ref.get('context_events', []):
                if event['frame'] == frame:
                    events.append(dict(kind='recorded_event_reference', reference=event))
        if not events and index == len(ordered)-1:
            events.append(dict(kind='observation_endpoint', reason='last_sample'))
        if events:
            result.append(dict(type='transition', previous_frame=None if previous is None else previous['frame'],
                frame=frame, gap=gap, coverage_segment=segment, events=events,
                before=before, after=after,
                before_failure_phase=None if previous is None else previous.get('failure_phase'),
                after_failure_phase=observation.get('failure_phase'),
                observations_before=[] if previous is None else copy.deepcopy(previous.get('observations', [])),
                observations_after=refs,
                ram_sha256_before=None if previous is None else digest(previous['ram']),
                ram_sha256_after=digest(observation['ram'])))
        previous = dict(observation, frame=frame)
        before = after
    return result


def coverage(frames):
    segments = []
    for frame in sorted(frames):
        if not segments or frame != segments[-1]['end_frame']+1:
            segments.append(dict(start_frame=frame, end_frame=frame, samples=1))
        else:
            segments[-1]['end_frame'] = frame
            segments[-1]['samples'] += 1
    return segments


def add_snapshot(observations, episode, frame, raw, reference, metadata):
    require(episode in metadata, 'Unknown observed episode: '+episode)
    frame = number(frame, 'snapshot frame')
    require(metadata[episode]['branch_frame'] <= frame <= metadata[episode]['end_frame'], 'Observation outside episode bounds')
    require(isinstance(raw, str) and RAM_HEX.fullmatch(raw), 'Invalid 2048-byte RAM snapshot')
    ram = bytes.fromhex(raw)
    key = (episode, frame)
    item = observations.setdefault(key, dict(frame=frame, ram=ram, observations=[]))
    require(item['ram'] == ram, 'Conflicting RAM observations: '+episode+' frame '+str(frame))
    item['observations'].append(reference)


def output_table(run, outputs, filename, required):
    return csv_rows(read_hashed(run, filename, outputs.get(filename)), required, filename)


def movie_inputs(data):
    """Read recorded FM2 commands and both ports without filtering opposite pads."""
    result = []
    for line in data.decode('utf-8-sig').splitlines():
        if not line.startswith('|'):
            continue
        parts = line.split('|')
        require(len(parts) >= 5, 'Malformed FM2 input row')
        command = number(parts[1], 'FM2 command')
        require(command <= 255, 'Invalid FM2 command byte')
        masks = []
        for text in parts[2:4]:
            require(len(text) == 8 and all(c in '. ' or c == expected
                    for c, expected in zip(text, 'RLDUTSBA')), 'Malformed FM2 controller field')
            masks.append(sum(1 << (7-i) for i, c in enumerate(text) if c not in '. '))
        result.append((command, *masks))
    require(result, 'Movie lacks FM2 input rows')
    return result


def failure_phase(first_failure, frame):
    if first_failure is None or frame < first_failure:
        return 'before_first_observed_failure'
    return 'at_first_observed_failure' if frame == first_failure else 'after_first_observed_failure'


def optional_frame(value, label):
    return None if value == '' else number(value, label)


def harness_archive(run, manifest):
    version = manifest['schema_version']
    source = source_provenance(manifest.get('source'))
    hashes = hash_mapping(manifest.get('hashes_sha256'), 'runtime hashes')
    require(hashes.get('rom') == ROM_SHA256, 'Missing/wrong verified SMB1 ROM hash')
    parent_hash = checked_hash(hashes.get('movie'), 'parent movie')
    candidates = manifest.get('candidate_sha256')
    outputs = hash_mapping(manifest.get('outputs_sha256'), 'output hashes')
    require(isinstance(candidates, dict), 'Missing candidate movie hashes')
    tables = {
        'episodes.csv': output_table(run, outputs, 'episodes.csv',
            {'episode_id', 'parent_episode', 'checkpoint_id', 'branch_frame', 'end_frame', 'terminal_ram_hex'}),
        'trace.csv': output_table(run, outputs, 'trace.csv', {'episode_id', 'frame', 'ram_hex'}),
        'milestones.csv': output_table(run, outputs, 'milestones.csv',
            {'episode_id', 'milestone_id', 'kind', 'frame', 'ram_hex', 'ram_sha256'}),
    }
    episodes, observations, links, inputs = {}, {}, [], {}
    for _, row in tables['episodes.csv']:
        eid = row['episode_id']
        require(EPISODE.fullmatch(eid) and eid not in episodes, 'Invalid/duplicate episode ID')
        first, last = number(row['branch_frame'], eid), number(row['end_frame'], eid)
        require(first < last, 'Invalid episode bounds')
        name = eid+'.fm2'
        movie_hash = checked_hash(candidates.get(name), 'candidate '+name)
        movie = read_hashed(run, 'candidates/'+name, movie_hash)
        if version == 3:
            inputs[eid] = movie_inputs(movie)
        if eid == 'baseline':
            require(movie_hash == parent_hash, 'Baseline/parent movie hash mismatch')
        episodes[eid] = dict(branch_frame=first, end_frame=last, movie_sha256=movie_hash,
            movie_path=str(run/'candidates'/name), parent_episode=row['parent_episode'],
            checkpoint_id=row['checkpoint_id'], recorded_failure_fields={k: v for k, v in row.items() if 'failure' in k})
        if version == 3:
            require({'first_failure_frame', 'first_failure_engine', 'history_branch_failure_frame',
                     'history_terminal_failure_frame'} <= row.keys(), 'Missing V3 failure history fields')
            inherited = optional_frame(row['history_branch_failure_frame'], 'branch failure')
            local = optional_frame(row['first_failure_frame'], 'local failure')
            terminal = optional_frame(row['history_terminal_failure_frame'], 'terminal failure')
            require(inherited is None or 1 <= inherited <= first, 'Invalid inherited failure frame')
            require(local is None or first < local <= last, 'Invalid local failure frame')
            require(terminal == (inherited if inherited is not None else local), 'Terminal failure history mismatch')
            require((local is None and row['first_failure_engine'] == '') or
                    (local is not None and number(row['first_failure_engine'], 'failure engine') in (6, 11)),
                    'Invalid local failure engine')
            episodes[eid]['recorded_first_history_failure_frame'] = terminal
    require('baseline' in episodes and set(candidates) == {eid+'.fm2' for eid in episodes}, 'Candidate/episode inventory mismatch')
    for item in episodes.values():
        require(not item['parent_episode'] or item['parent_episode'] in episodes, 'Unknown parent episode')
    for eid in episodes:
        ancestors, current = set(), eid
        while current:
            require(current not in ancestors, 'Cyclic episode lineage')
            ancestors.add(current)
            current = episodes[current]['parent_episode']
    if version == 3:
        for eid, episode in episodes.items():
            parent_id = episode['parent_episode']
            inherited = optional_frame(episode['recorded_failure_fields']['history_branch_failure_frame'], 'branch failure')
            if parent_id and episode['checkpoint_id']:
                expected = episodes[parent_id]['recorded_first_history_failure_frame']
                if expected is not None and expected > episode['branch_frame']:
                    expected = None
                require(inherited == expected, 'Child checkpoint failure history mismatch')
            elif parent_id:
                expected = optional_frame(episodes['baseline']['recorded_failure_fields']['history_branch_failure_frame'], 'baseline failure')
                require(inherited == expected, 'Branch failure history mismatch')
    if version == 3:
        tables['context.csv'] = output_table(run, outputs, 'context.csv',
            {'episode_id', 'frame', 'command', 'p1', 'p2', 'ram_hex'})
        tables['context-events.csv'] = output_table(run, outputs, 'context-events.csv',
            {'episode_id', 'event_kind', 'event_id', 'frame', 'start_frame', 'end_frame',
             'history_first_failure_frame', 'failure_phase'})
        event_keys = set()
        for ordinal, row in tables['context-events.csv']:
            eid = row['episode_id']
            require(eid in episodes, 'Unknown context episode')
            link = dict(row)
            for key in ('frame', 'start_frame', 'end_frame'):
                link[key] = number(row[key], 'context '+key)
            require(episodes[eid]['branch_frame'] <= link['start_frame'] <= link['frame'] <=
                    link['end_frame'] <= episodes[eid]['end_frame'], 'Context event outside episode bounds')
            key = (eid, row['event_kind'], row['event_id'])
            require(key not in event_keys, 'Duplicate context event')
            event_keys.add(key)
            if row['event_kind'] == 'first_failure':
                require(row['event_id'] == 'first_failure' and link['frame'] ==
                        optional_frame(episodes[eid]['recorded_failure_fields']['first_failure_frame'], 'local failure'),
                        'Context first-failure trigger mismatch')
            else:
                require(row['event_kind'] == 'milestone' and any(
                    m['episode_id'] == eid and m['milestone_id'] == row['event_id'] and
                    number(m['frame'], 'milestone frame') == link['frame']
                    for _, m in tables['milestones.csv']), 'Context milestone trigger mismatch')
            first_failure = episodes[eid]['recorded_first_history_failure_frame']
            expected = first_failure if first_failure is not None and first_failure <= link['frame'] else None
            require(optional_frame(row['history_first_failure_frame'], 'event failure') == expected and
                    row['failure_phase'] == failure_phase(first_failure, link['frame']), 'Context failure history mismatch')
            link.update(file='context-events.csv', record=ordinal, file_sha256=outputs['context-events.csv'])
            links.append(link)
    seen_context = set()
    for filename, table in tables.items():
        if filename == 'context-events.csv':
            continue
        for ordinal, row in table:
            terminal = filename == 'episodes.csv'
            frame = number(row['end_frame'] if terminal else row['frame'], filename)
            raw = row['terminal_ram_hex'] if terminal else row['ram_hex']
            kind = 'terminal' if terminal else 'milestone' if filename == 'milestones.csv' else 'context' if filename == 'context.csv' else 'trace'
            ref = dict(file=filename, record=ordinal, file_sha256=outputs[filename], kind=kind)
            if filename == 'milestones.csv':
                require(row['ram_sha256'] == digest(bytes.fromhex(raw)), 'Milestone RAM hash mismatch')
                require(row['milestone_id'] and row['kind'] in {'diagnostic', 'section', 'internal_finish'}, 'Invalid milestone metadata')
                ref.update(milestone_id=row['milestone_id'], milestone_kind=row['kind'],
                    recorded_scores={k: row[k] for k in ('reference_frames_earlier', 'parent_frames_earlier', 'reference_label') if k in row})
            if filename == 'context.csv':
                key = (row['episode_id'], frame)
                require(key not in seen_context, 'Duplicate context snapshot')
                require(row['episode_id'] in episodes, 'Unknown context episode')
                seen_context.add(key)
                for key, maximum in [('command', 255), ('p1', 255), ('p2', 255)]:
                    ref[key] = number(row[key], key)
                    require(ref[key] <= maximum, 'Invalid context input byte')
                movie = inputs[row['episode_id']]
                expected = movie[frame-1] if 1 <= frame <= len(movie) else (0, 0, 0)
                require(tuple(ref[key] for key in ('command', 'p1', 'p2')) == expected, 'Context input/movie mismatch')
                ref['context_events'] = [link for link in links if link['episode_id'] == row['episode_id'] and link['start_frame'] <= frame <= link['end_frame']]
                require(ref['context_events'], 'Context sample lacks event reference')
            add_snapshot(observations, row['episode_id'], frame, raw, ref, episodes)
    if version == 3:
        actual_context = {(row['episode_id'], number(row['frame'], 'context frame')) for _, row in tables['context.csv']}
        required_context = {(link['episode_id'], f) for link in links for f in range(link['start_frame'], link['end_frame']+1)}
        require(actual_context == required_context, 'Context window has missing/extra snapshots')
        counters = manifest.get('counters', {})
        require(isinstance(counters, dict), 'Invalid context counters')
        for key, size in [('context_snapshots', len(seen_context)), ('context_events', len(links))]:
            if key in counters:
                require(type(counters[key]) is int and counters[key] == size, 'Context counter mismatch')
        for (eid, frame), item in observations.items():
            episode = episodes[eid]
            item['failure_phase'] = failure_phase(episode['recorded_first_history_failure_frame'], frame)
            decoded = decode_ram(item['ram'])['context']
            known_failure = episode['recorded_first_history_failure_frame']
            require(not decoded['death_signal'] or
                    (known_failure is not None and known_failure <= frame),
                    'Observed failure contradicts recorded history')
            local = optional_frame(episode['recorded_failure_fields']['first_failure_frame'], 'local failure')
            if frame == local:
                require(decoded['death_signal'] and decoded['engine'] ==
                        number(episode['recorded_failure_fields']['first_failure_engine'], 'failure engine'),
                        'Recorded failure contradicts observed RAM')
    meta = dict(adapter='harness_v'+str(version), provenance_level='native_diagnostic_archive',
                source=source, runtime_hashes_sha256=hashes, parent_movie_sha256=parent_hash,
                output_hashes_sha256=outputs, raw_table_rows={k: len(v) for k, v in tables.items()},
                recorded_context_events=links)
    return meta, episodes, observations


def fceux_archive(run, manifest):
    outputs = hash_mapping(manifest.get('outputs_sha256'), 'output hashes')
    start_data = read_hashed(run, 'start.json', manifest.get('start_sha256'))
    require(outputs.get('start.json') == digest(start_data), 'Conflicting start manifest hash')
    start = json.loads(start_data)
    source = source_provenance(start.get('source'))
    hashes = hash_mapping(start.get('hashes_sha256'), 'runtime hashes')
    require(hashes.get('rom') == ROM_SHA256, 'Missing/wrong verified SMB1 ROM hash')
    require(start.get('original_start') is True and manifest.get('actual_completed_frames_verified') is True
            and manifest.get('exit_code') == 0, 'Expected completed-frame original-start FCEUX archive')
    read_hashed(run, 'movie.fm2', hashes.get('movie'))
    require(outputs.get('movie.fm2') == hashes['movie'], 'Conflicting movie hash')
    complete = json.loads(read_hashed(run, 'complete.json', outputs.get('complete.json')))
    last = number(complete.get('actual_completed_frames'), 'completed frames')
    require(last > 0 and complete.get('end_counter') == last and manifest.get('actual_completed_frames') == last,
            'Completed frame count mismatch')
    table = output_table(run, outputs, 'trace.csv', {'frame', 'owner', 'ram_hex'})
    sequence = output_table(run, outputs, 'sequence.csv', {'sequence', 'kind', 'emulator_counter', 'owner', 'yield_call'})
    require(len(table) == complete.get('trace_rows') == manifest.get('trace_rows'), 'Trace count mismatch')
    require(len(sequence) == complete.get('sequence_rows') == manifest.get('sequence_rows'), 'Sequence count mismatch')
    # Validate the recorded frame/owner association. This is not a replay of the
    # experiment's historical prefix checks or a full emulator certification.
    owners, active, seen_owners, before_count, bootstrap = {}, None, set(), 0, 0
    for ordinal, row in sequence:
        require(number(row['sequence'], 'sequence') == ordinal, 'Nonconsecutive callback sequence')
        frame, owner = number(row['emulator_counter'], 'counter'), number(row['owner'], 'owner')
        require(frame <= last, 'Counter exceeds completed horizon')
        if row['kind'] == 'before':
            require(active is None and owner > 0 and owner not in seen_owners, 'Invalid before callback owner')
            active = owner
            seen_owners.add(owner)
            before_count += 1
        elif row['kind'] == 'after':
            require(owner == (active or 0), 'After callback owner mismatch')
            if frame == 0:
                require(not owners, 'Late bootstrap callback')
                bootstrap += 1
            else:
                require(active is not None and frame == len(owners)+1, 'Nonconsecutive completed frame')
                owners[frame] = owner
            active = None
        else:
            require(row['kind'] in {'start', 'yield_call', 'yield_return'}, 'Unknown callback sequence kind')
    require(active is None and len(owners) == last and before_count == complete.get('before_callbacks')
            and bootstrap == complete.get('bootstrap_after_callbacks'), 'Incomplete callback ownership')
    episodes = {'movie': dict(branch_frame=0, end_frame=last, movie_sha256=hashes['movie'],
                    movie_path=str(run/'movie.fm2'), parent_episode='', checkpoint_id='', recorded_failure_fields={})}
    observations = {}
    for ordinal, row in table:
        frame = number(row['frame'], 'trace frame')
        require(0 < frame <= last and number(row['owner'], 'trace owner') == owners[frame], 'Trace/callback owner mismatch')
        add_snapshot(observations, 'movie', frame, row['ram_hex'],
            dict(file='trace.csv', record=ordinal, file_sha256=outputs['trace.csv'], kind='trace', owner=owners[frame]), episodes)
    meta = dict(adapter='fceux_completed_frames', provenance_level='recorded_FCEUX_original_start_archive',
        source=source, runtime_hashes_sha256=hashes, parent_movie_sha256=None,
        start_json_sha256=digest(start_data), output_hashes_sha256=outputs,
        raw_table_rows={'trace.csv': len(table), 'sequence.csv': len(sequence)},
        recorded_completed_frames=last, recorded_context_events=[])
    return meta, episodes, observations


def native_observation_archive(run, manifest):
    source = source_provenance(manifest.get('source'))
    outputs = hash_mapping(manifest.get('outputs_sha256'), 'output hashes')
    parent_hash = checked_hash(manifest.get('parent_sha256'), 'parent movie')
    parent = safe_file(ROOT, manifest.get('parent_path'))
    require(digest(parent.read_bytes()) == parent_hash, 'Parent movie hash mismatch')
    definition_data = read_hashed(ROOT, NATIVE_DEFINITION, manifest.get('definition_sha256'))
    definition = json.loads(definition_data)
    require(isinstance(definition, dict) and definition.get('id') == 'E043', 'Unsupported native observation definition')
    pins = hash_mapping(definition.get('files_sha256'), 'native definition file pins')
    require(pins.get(ROM_DEFINITION_KEY) == ROM_SHA256, 'Missing/wrong verified SMB1 ROM pin in native definition')
    require(pins.get(manifest['parent_path']) == parent_hash, 'Native definition parent pin mismatch')
    require(manifest.get('unchanged_original_inputs') is True, 'Expected unchanged native observation archive')
    first = number(manifest.get('branch_frame'), 'branch frame')
    last = number(manifest.get('terminal_frame'), 'terminal frame')
    require(first < last, 'Invalid observation bounds')
    table = output_table(run, outputs, 'ram.csv', {'frame', 'ram_hex'})
    if 'trace_rows' in manifest:
        require(len(table) == manifest['trace_rows'], 'Observation count mismatch')
    episodes = {'movie': dict(branch_frame=first, end_frame=last, movie_sha256=parent_hash,
                    movie_path=str(parent), parent_episode='', checkpoint_id='', recorded_failure_fields={})}
    observations = {}
    for ordinal, row in table:
        add_snapshot(observations, 'movie', row['frame'], row['ram_hex'],
            dict(file='ram.csv', record=ordinal, file_sha256=outputs['ram.csv'], kind='trace'), episodes)
    meta = dict(adapter='native_observation', provenance_level='native_diagnostic_archive', source=source,
        runtime_hashes_sha256={}, definition_rom_sha256=pins[ROM_DEFINITION_KEY],
        definition_path=str(ROOT/NATIVE_DEFINITION), definition_sha256=digest(definition_data),
        definition_rom_pin_path=ROM_DEFINITION_KEY,
        definition_pin_semantics='immutable_definition_pin_not_direct_runtime_ROM_observation',
        parent_movie_sha256=parent_hash, output_hashes_sha256=outputs,
        raw_table_rows={'ram.csv': len(table)}, recorded_context_events=[],
        recorded_observer_claims={k: manifest[k] for k in ('full_state_repeat_passed', 'full_ram_pairs',
            'terminal_ram_repeat', 'unchanged_original_inputs', 'parent') if k in manifest})
    return meta, episodes, observations


def report_run(directory):
    """Read and validate one supported archive; return JSONL-ready report rows."""
    run = Path(directory).expanduser().resolve()
    manifest_name = 'run.json' if (run/'run.json').is_file() else 'observation.json'
    raw_manifest = safe_file(run, manifest_name).read_bytes()
    manifest = json.loads(raw_manifest)
    require(isinstance(manifest, dict) and manifest.get('status') == 'complete', 'Expected a complete archive')
    if manifest_name == 'observation.json':
        meta, episodes, observations = native_observation_archive(run, manifest)
    elif type(manifest.get('schema_version')) is int and manifest['schema_version'] in (2, 3):
        meta, episodes, observations = harness_archive(run, manifest)
    elif 'start_sha256' in manifest:
        meta, episodes, observations = fceux_archive(run, manifest)
    else:
        raise ValueError('Unsupported archive schema')
    run_key = digest(raw_manifest)
    common = dict(schema_version=1, run_dir=str(run), manifest_sha256=run_key,
                  adapter=meta['adapter'])
    rows = [dict(common, type='run', manifest_file=manifest_name, **{k:v for k,v in meta.items() if k != 'adapter'},
        unique_observed_snapshots=len(observations), episode_count=len(episodes),
        semantics=dict(active_segment_tokens='observation_only_not_entity_identity',
            timer_events='net_byte_changes_not_initialization_attempts',
            loaded_scope='raw_pointers_only_no_inferred_room_visit',
            raw_collision_fields='may_be_stale_or_inapplicable_no_global_eligibility_claim',
            frame_convention='archive_after_frame_or_recorded_branch_snapshot',
            inventory_counts='nonzero_flags_including_linked_duplicates_not_distinct_dispatched_enemies'),
        timer_addresses=TIMER_ADDRESSES,
        timer_aliases={'frenzy_enemy_timer': 'EnemyFrameTimer+5'}, slot_addresses=SLOT_ADDRESSES)]
    for eid, episode in sorted(episodes.items()):
        samples = [item for (episode_id, _), item in sorted(observations.items()) if episode_id == eid]
        require(samples, 'Episode has no RAM observations')
        for sample in samples:
            sample['observations'].sort(key=lambda ref: (ref['file'], ref['record']))
        emitted = transitions(samples)
        episode_common = dict(common, episode_id=eid, movie_sha256=episode['movie_sha256'])
        rows.append(dict(episode_common, type='episode', **{k:v for k,v in episode.items() if k != 'movie_sha256'},
            observed_snapshots=len(samples), first_observed_frame=samples[0]['frame'], last_observed_frame=samples[-1]['frame'],
            coverage_segments=coverage(item['frame'] for item in samples), transition_records=len(emitted),
            recorded_context_events=[link for link in meta['recorded_context_events'] if link['episode_id'] == eid]))
        rows.extend(dict(episode_common, **row) for row in emitted)
    rows[0]['transition_records'] = sum(row['type'] == 'transition' for row in rows)
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runs', type=Path, nargs='+')
    parser.add_argument('--out', type=Path, help='Create a new JSONL file; default stdout, no writes')
    args = parser.parse_args(argv)
    try:
        runs = sorted(path.expanduser().resolve() for path in args.runs)
        require(len(runs) == len(set(runs)), 'Duplicate run directory')
        output = None if args.out is None else args.out.expanduser().resolve()
        require(output is None or not any(output.is_relative_to(run) for run in runs),
                'Output must be outside input run directories')
        rows = [row for run in runs for row in report_run(run)]
        payload = ''.join(json.dumps(row, sort_keys=True, separators=(',', ':'))+'\n' for row in rows)
        if output is None:
            sys.stdout.write(payload)
        else:
            with output.open('x', encoding='utf-8', newline='\n') as stream:
                stream.write(payload)
    except (ValueError, TypeError, KeyError, OSError, csv.Error, UnicodeError) as error:
        parser.exit(1, 'Inventory report error: '+str(error)+'\n')


if __name__ == '__main__':
    main()
