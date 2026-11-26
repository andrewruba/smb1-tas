#!/usr/bin/env python3
"""Retain/check compact original-start FCEUX evidence, without launching emulators."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
LOCAL = ROOT / 'local/experiments/E019'
RUNS = {
    'vine-page-002': [7498, 7499, 7500, 7501, 7502],
    'vine-high-001': [7496, 7497, 7498, 7499, 7500, 7510, 7530, 7542, 7543, 7544, 7545, 7546, 7884, 7885, 7886, 7900],
    'vine-zero-001': list(range(7499, 7508)) + [7510],
    'vine-zero-high-001': [7521, 7522, 7523, 7524, 7589, 7590, 7591, 7592, 7593, 7932, 7933, 7934, 7950],
    'vine-up-control-001': [7521, 7522, 7523, 7524, 7589, 7590, 7591, 7592, 7593, 7932, 7933, 7934, 7950],
    'vine-height-negative-001': list(range(7520, 7525)) + [7560],
    'underwater-early-four-001': [17425] + list(range(17430, 17437)) + [17607, 17608, 17609, 18000],
    'underwater-early-one-001': list(range(17430, 17436)) + [17589, 18000],
    'underwater-late-eight-001': list(range(17589, 17598)) + [17768, 17769, 17770, 18000],
}
FIELDS = ['frame', 'world', 'level', 'mode', 'task', 'engine', 'state',
          'area_type', 'area_pointer', 'entrance_page', 'x_page', 'x', 'x_sub',
          'x_speed', 'x_force', 'facing', 'moving', 'y', 'y_high', 'y_speed',
          'camera_page', 'camera_x', 'right_page', 'right_x', 'scroll',
          'saved_pad', 'climb_timer', 'vine_count', 'vine_height',
          'scratch4', 'scratch6', 'scratch7', 'change_timer']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def csv_text(rows):
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true', help='create new evidence files; refuse replacements')
    args = parser.parse_args()
    summaries, checkpoints, hooks = [], [], []
    for name, frames in RUNS.items():
        directory = LOCAL / ('fceux-' + name)
        manifest = json.loads((directory / 'validation.json').read_text())
        assert manifest['status'] == 'complete'
        assert (directory / 'complete.txt').read_text() == 'ok\n'
        assert manifest['trace_sha256'] == sha(directory / 'trace.csv')
        assert manifest['hooks_sha256'] == sha(directory / 'hooks.csv')
        assert manifest['hashes']['movie'] == sha(Path(manifest['movie']))
        trace = read_csv(directory / 'trace.csv')
        assert [int(r['frame']) for r in trace] == list(range(manifest['start_frame'], manifest['end_frame'] + 1))
        for row in trace:
            if int(row['frame']) in frames:
                checkpoints.append(dict(run=name, **{k: row[k] for k in FIELDS}))
        for row in read_csv(directory / 'hooks.csv'):
            if int(row['frame']) in frames and row['site'] not in ('pause_skip', 'rng_rotate'):
                hooks.append(dict(run=name, **{k: row[k] for k in ['site', 'cpu_a', 'cpu_x', 'cpu_y'] + FIELDS}))
        water = name.startswith('underwater')
        target = dict(world='7', level='3', mode='1', task='3', engine='8', area_type='3', x_page='16') if water else dict(world='3', level='1', mode='1', task='3', engine='8', area_type='1', area_pointer='47', entrance_page='0')
        ready = next((int(r['frame']) for r in trace if all(r[k] == v for k, v in target.items())), None)
        entry = next((int(r['frame']) for r in trace if r['engine'] == ('2' if water else '1')), None)
        summaries.append(dict(run=name, local_output=str(directory.relative_to(ROOT)),
                              first_entry_or_auto_climb_in_window=entry,
                              first_correct_room_control_in_window=ready,
                              target=target, validation=manifest))

    by_name = {r['run']: r for r in summaries}
    expected = {'vine-high-001': 7885, 'vine-zero-high-001': 7933,
                'vine-up-control-001': 7933, 'underwater-early-four-001': 17608,
                'underwater-late-eight-001': 17769}
    for name, frame in expected.items():
        assert by_name[name]['first_correct_room_control_in_window'] == frame
    assert by_name['underwater-early-one-001']['first_correct_room_control_in_window'] is None
    assert by_name['vine-height-negative-001']['first_entry_or_auto_climb_in_window'] is None

    data = {
        'status': 'verified_bounded_gameplay_effects',
        'successful_original_start_replays': len(summaries),
        'new_input_trial_entries': 0,
        'game_memory_writes': False,
        'full_run_improvement_claimed': False,
        'runs': summaries,
        'failed_initial_launch': {
            'local_output': 'local/experiments/E019/fceux-vine-page-001',
            'reason': 'Sandbox could not initialize SDL display; rerun in fresh directory succeeded.',
            'validation_sha256': sha(LOCAL / 'fceux-vine-page-001/validation.json'),
        },
        'limitations': 'Selected trace/hook fields and bounded horizons; no whole-emulator equivalence, complete-run finish, or global glitch optimality claim. Pause verification is catalogued separately.',
    }
    outputs = {'summary.json': json.dumps(data, indent=2) + '\n',
               'checkpoints.csv': csv_text(checkpoints), 'hooks.csv': csv_text(hooks)}
    evidence = HERE / 'evidence'
    if args.write:
        evidence.mkdir(exist_ok=True)
        assert not any((evidence / name).exists() for name in outputs)
        for name, value in outputs.items():
            (evidence / name).write_text(value)
    else:
        for name, value in outputs.items():
            assert (evidence / name).read_text() == value, name
    print(f'Verified {len(summaries)} original-start FCEUX replays and compact evidence.')


if __name__ == '__main__':
    main()
