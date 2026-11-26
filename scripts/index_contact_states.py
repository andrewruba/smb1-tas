#!/usr/bin/env python3
"""Index recorded V2 RAM observations offline; never emulate or prune histories.

Usage: python3 scripts/index_contact_states.py RUN_DIR [RUN_DIR ...] [--out FILE]
Default output is deterministic JSONL on stdout. --out creates a new file only.
Manifest hashes establish internal file integrity, not independent run validation.
RAM hashes identify observations, not equivalent complete emulator states.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys


HASH = re.compile(r'[0-9a-f]{64}\Z')
EPISODE = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,254}\Z')
RAM_HEX = re.compile(r'[0-9a-fA-F]{4096}\Z')
ROM_SHA256 = 'f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de'
FIELDS = {
    'world': 0x75f, 'level': 0x75c, 'mode': 0x770, 'task': 0x772,
    'engine': 0xe, 'area_type': 0x74e, 'area_pointer': 0x750, 'entrance': 0x751,
    'x_page': 0x6d, 'x': 0x86, 'x_sub': 0x400, 'speed_raw': 0x57,
    'cached_speed': 0x700, 'force': 0x705, 'facing': 0x33, 'moving': 0x45,
    'state': 0x1d, 'y': 0xce, 'y_high': 0xb5, 'y_speed_raw': 0x9f,
    'y_fraction': 0x433, 'y_dummy': 0x416, 'vertical_force': 0x709,
    'fall_force': 0x70a, 'jump_origin_y': 0x708, 'jump_origin_y_high': 0x707,
    'minimum_jump_height': 0x706, 'previous_ab': 0xd, 'saved_pad': 0x6fc,
    'collision': 0x490, 'side_timer': 0x785, 'running_speed': 0x703,
    'running_timer': 0x783, 'interval': 0x77f, 'internal_frame_counter': 0x09,
    'star_task': 0x746,
    'clock_hundreds': 0x7f8, 'clock_tens': 0x7f9, 'clock_ones': 0x7fa,
    'clock_timer': 0x787,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked_hash(value, label):
    require(isinstance(value, str) and HASH.fullmatch(value), 'Missing/invalid SHA256: '+label)
    return value


def frame_number(value, label):
    require(isinstance(value, str) and re.fullmatch(r'0|[1-9][0-9]*', value), 'Invalid frame: '+label)
    return int(value)


def read_hashed(run, relative, expected):
    checked_hash(expected, relative)
    path = (run / relative).resolve()
    require(path.is_relative_to(run) and path.is_file(), 'Missing/unsafe file: '+relative)
    data = path.read_bytes()
    require(digest(data) == expected, 'File hash mismatch: '+relative)
    return data


def csv_rows(data, required, label):
    reader = csv.DictReader(io.StringIO(data.decode('utf-8'), newline=''))
    names = reader.fieldnames or []
    require(len(names) == len(set(names)) and required <= set(names), 'Invalid CSV header: '+label)
    rows = []
    for ordinal, row in enumerate(reader, 1):
        require(None not in row and all(value is not None for value in row.values()),
                'Malformed CSV row: '+label)
        rows.append((ordinal, row))
    return rows


def decode_ram(ram):
    """Decode bytes only: X is in 1/256 px, signed X speed in 1/16 px/update.

    Vertical speed is signed pixels/update; its separate fractional state is
    retained. No terrain, collision cause or contact classification is inferred.
    """
    values = {key: ram[address] for key, address in FIELDS.items()}
    values['x_256'] = ((values['x_page'] * 256 + values['x']) * 256 + values['x_sub'])
    values['camera_pixels'] = ram[0x71a] * 256 + ram[0x71c]
    # These are separate from the movie frame and interval timer. In particular,
    # equal arrival times/RNG do not establish equal enemy-collision parity.
    values['rng_bytes'] = list(ram[0x7a7:0x7ae])
    values['speed'] = values['speed_raw'] if values['speed_raw'] < 128 else values['speed_raw'] - 256
    values['y_speed'] = values['y_speed_raw'] if values['y_speed_raw'] < 128 else values['y_speed_raw'] - 256
    values['previous_a'] = bool(values['previous_ab'] & 0x80)
    digits = [values[name] for name in ('clock_hundreds', 'clock_tens', 'clock_ones')]
    values['displayed_clock'] = digits[0]*100 + digits[1]*10 + digits[2] if all(digit <= 9 for digit in digits) else None
    return values


def index_run(directory):
    """Return one row per observed (episode, frame) in a completed V2 run."""
    run = Path(directory).expanduser().resolve()
    raw_manifest = (run / 'run.json').read_bytes()
    manifest = json.loads(raw_manifest)
    require(isinstance(manifest, dict) and type(manifest.get('schema_version')) is int
            and manifest['schema_version'] == 2 and manifest.get('status') == 'complete',
            'Expected a complete schema-2 run.json')
    source = manifest.get('source')
    require(isinstance(source, dict) and isinstance(source.get('commit'), str)
            and re.fullmatch(r'[0-9a-f]{40}', source['commit']) and type(source.get('dirty')) is bool,
            'Missing/invalid source provenance')
    hashes = manifest.get('hashes_sha256')
    require(isinstance(hashes, dict) and hashes, 'Missing runtime/movie provenance')
    for key, value in hashes.items():
        checked_hash(value, str(key))
    require(hashes.get('rom') == ROM_SHA256, 'Missing/wrong verified SMB1 ROM hash')
    parent_movie_hash = checked_hash(hashes.get('movie'), 'parent movie')
    candidates = manifest.get('candidate_sha256')
    require(isinstance(candidates, dict), 'Missing candidate movie provenance')
    outputs = manifest.get('outputs_sha256')
    require(isinstance(outputs, dict), 'Missing output hashes')
    definitions = (
        ('episodes.csv', {'episode_id', 'parent_episode', 'checkpoint_id', 'branch_frame', 'end_frame', 'terminal_ram_hex'}),
        ('milestones.csv', {'episode_id', 'milestone_id', 'kind', 'frame', 'ram_hex', 'ram_sha256'}),
        ('trace.csv', {'episode_id', 'frame', 'ram_hex'}),
    )
    tables = {filename: csv_rows(read_hashed(run, filename, outputs.get(filename)), required, filename)
              for filename, required in definitions}
    episodes = {}
    for _, row in tables['episodes.csv']:
        eid = row['episode_id']
        require(EPISODE.fullmatch(eid), 'Invalid episode ID')
        require(eid not in episodes, 'Duplicate episode metadata: '+eid)
        first = frame_number(row['branch_frame'], eid)
        last = frame_number(row['end_frame'], eid)
        require(first < last, 'Invalid episode bounds: '+eid)
        movie_name = eid + '.fm2'
        movie_hash = checked_hash(candidates.get(movie_name), 'candidate '+movie_name)
        if eid == 'baseline':
            require(movie_hash == parent_movie_hash, 'Baseline/parent movie hash mismatch')
        read_hashed(run, 'candidates/'+movie_name, movie_hash)
        episodes[eid] = dict(parent_episode=row['parent_episode'], checkpoint_id=row['checkpoint_id'],
                             branch_frame=first, end_frame=last, movie_sha256=movie_hash,
                             movie_path=str(run/'candidates'/movie_name))
    require(episodes, 'No episodes recorded')
    require(set(candidates) == {eid+'.fm2' for eid in episodes}, 'Candidate/episode inventory mismatch')
    for episode in episodes.values():
        require(not episode['parent_episode'] or episode['parent_episode'] in episodes,
                'Unknown parent episode')

    observations = {}
    for filename, _ in definitions:
        for ordinal, row in tables[filename]:
            eid = row['episode_id']
            require(eid in episodes, 'Unknown observed episode: '+eid)
            episode = episodes[eid]
            terminal = filename == 'episodes.csv'
            frame = frame_number(row['end_frame'] if terminal else row['frame'], filename)
            require(episode['branch_frame'] <= frame <= episode['end_frame'],
                    'Observation outside episode bounds')
            raw = row['terminal_ram_hex'] if terminal else row['ram_hex']
            require(RAM_HEX.fullmatch(raw), 'Invalid 2048-byte RAM snapshot: '+filename)
            ram = bytes.fromhex(raw)
            ram_hash = digest(ram)
            location = dict(file=filename, record=ordinal, file_sha256=outputs[filename],
                            kind='terminal' if terminal else 'milestone' if filename == 'milestones.csv' else 'trace')
            if filename == 'milestones.csv':
                require(row['ram_sha256'] == ram_hash, 'Milestone RAM hash mismatch')
                require(row['milestone_id'] and row['kind'] in {'diagnostic', 'section', 'internal_finish'},
                        'Invalid milestone metadata')
                location.update(milestone_id=row['milestone_id'], milestone_kind=row['kind'])
                # Preserve the source CSV strings: blank is distinct from a
                # recorded zero. These are existing scores, never recomputed.
                recorded = {key: row[key] for key in ('reference_frames_earlier', 'parent_frames_earlier', 'reference_label') if key in row}
                if recorded:
                    location['recorded_scores'] = recorded
            key = (eid, frame)
            if key not in observations:
                observations[key] = dict(ram=ram, locations=[])
            require(observations[key]['ram'] == ram, 'Conflicting RAM observations: '+eid+' frame '+str(frame))
            observations[key]['locations'].append(location)

    result = []
    for (eid, frame), observation in sorted(observations.items()):
        ram = observation['ram']
        result.append(dict(schema_version=1, run_dir=str(run), run_json_sha256=digest(raw_manifest),
                           source=source, runtime_hashes_sha256=hashes, parent_movie_sha256=parent_movie_hash,
                           episode_id=eid, frame=frame, **episodes[eid], ram_sha256=digest(ram),
                           observations=sorted(observation['locations'], key=lambda item: (item['file'], item['record'])),
                           decoded=decode_ram(ram)))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runs', type=Path, nargs='+')
    parser.add_argument('--out', type=Path, help='Create a new JSONL file; default: stdout, no writes')
    args = parser.parse_args(argv)
    try:
        runs = sorted(path.expanduser().resolve() for path in args.runs)
        require(len(runs) == len(set(runs)), 'Duplicate run directory')
        rows = [row for run in runs for row in index_run(run)]
        payload = ''.join(json.dumps(row, sort_keys=True, separators=(',', ':'))+'\n' for row in rows)
        if args.out is None:
            sys.stdout.write(payload)
        else:
            output = args.out.expanduser().resolve()
            require(not any(output.is_relative_to(run) for run in runs), 'Output must be outside input run directories')
            with output.open('x', encoding='utf-8', newline='\n') as stream:
                stream.write(payload)
    except (ValueError, TypeError, KeyError, OSError, csv.Error) as error:
        parser.exit(1, 'Contact index error: '+str(error)+'\n')


if __name__ == '__main__':
    main()
