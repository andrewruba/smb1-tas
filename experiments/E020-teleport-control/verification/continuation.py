#!/usr/bin/env python3
"""Check existing original-start FCEUX route evidence; never run the game."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LOCAL = ROOT / 'local/experiments/E020'
HERE = Path(__file__).resolve().parent
READY = dict(world='7', level='0', mode='1', task='3', engine='8',
             area_type='1', area_pointer='48', entrance_page='0')
FIELDS = ['frame', 'world', 'level', 'mode', 'task', 'engine', 'state',
          'area_type', 'area_pointer', 'entrance_page', 'x_page', 'x',
          'x_sub', 'x_speed', 'x_force', 'y', 'y_high', 'camera_page',
          'camera_x', 'interval', 'saved_pad', 'facing', 'scroll_lock']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def ready(row):
    return all(row[key] == value for key, value in READY.items())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    runs, checkpoints, traces = [], [], {}
    for route, expected in [('normal', 8647), ('teleport', 8605)]:
        directory = LOCAL / f'fceux-continuation-{route}-001'
        manifest = json.loads((directory / 'validation.json').read_text())
        assert manifest['status'] == 'complete'
        assert (directory / 'complete.txt').read_text() == 'ok\n'
        assert sha(directory / 'trace.csv') == manifest['trace_sha256']
        assert sha(directory / 'hooks.csv') == manifest['hooks_sha256']
        assert sha(Path(manifest['movie'])) == manifest['hashes']['movie']
        for name, digest in manifest['screenshots_sha256'].items():
            assert sha(directory / name) == digest
        trace = rows(directory / 'trace.csv')
        assert [int(row['frame']) for row in trace] == list(range(7885, 8701))
        traces[route] = {int(row['frame']): row for row in trace}
        first_ready = next(row for row in trace if ready(row))
        assert int(first_ready['frame']) == expected
        native_directory = LOCAL / f'continuation-entry-{route}-001'
        native_manifest = json.loads((native_directory / 'run.json').read_text())
        assert native_manifest['status'] == 'complete'
        assert sha(native_directory / 'trace.csv') == native_manifest['trace_sha256']
        assert sha(native_directory / 'candidates/entry-d00-d.fm2') == manifest['hashes']['movie']
        native = {int(row['frame']): row for row in rows(native_directory / 'trace.csv')
                  if row['id'] == 'entry-d00-d'}
        rename = dict(x_speed='speed', x_force='force', area_pointer='destination',
                      entrance_page='entrance')
        pairs = [(key, rename.get(key, key)) for key in trace[0]
                 if rename.get(key, key) in next(iter(native.values()))]
        overlap = 0
        for row in trace:
            frame = int(row['frame'])
            if frame in native:
                assert all(row[a] == native[frame][b] for a, b in pairs), (route, frame)
                overlap += 1
        events = {'shared_arrival': 7885, 'teleport_input': 7895,
                  'x600': 8123 if route == 'normal' else 8073,
                  'first_stair_landing': 8159 if route == 'normal' else 8110,
                  'far_floor': 8305 if route == 'normal' else 8264,
                  'right_pipe': 8353 if route == 'normal' else 8312,
                  'middle_pipe': 8391 if route == 'normal' else 8350,
                  'left_pipe': 8429 if route == 'normal' else 8388,
                  'correct_8_1_ready': expected}
        for name, frame in events.items():
            checkpoints.append(dict(route=route, event=name,
                                    **{key: traces[route][frame][key] for key in FIELDS}))
        runs.append(dict(route=route, validation=manifest, first_8_1_ready=expected,
                         native_matching_frames=overlap, native_matching_fields=pairs))
    assert traces['normal'][7885] == traces['teleport'][7885]
    tele = traces['teleport']
    assert tele[7894]['x'] == '57' and tele[7895]['x'] == '202'
    assert tele[7895]['x_page'] == '0' and tele[7895]['facing'] == '0'
    assert int(tele[7896]['x']) >= 202
    comparable = list(READY) + ['x_page', 'x', 'x_sub', 'x_speed', 'x_force',
                               'y', 'camera_page', 'camera_x', 'interval']
    normal_ready, tele_ready = traces['normal'][8647], tele[8605]
    assert all(normal_ready[key] == tele_ready[key] for key in comparable)
    baseline_path = ROOT / 'local/experiments/E001/calibration-001/baseline-a/trace.csv'
    baseline_ready = next(row for row in rows(baseline_path) if ready(row))
    assert baseline_ready['frame'] == '7933'
    assert all(baseline_ready[key] == tele_ready[key] for key in comparable)
    summary = dict(status='verified_local_section_gain', new_input_trials=0,
                   original_start_fceux_replays=2, local_gain_frames=42,
                   normal_ready_frame=8647, teleport_ready_frame=8605,
                   shared_arrival_frame=7885, teleport_setup_included=True,
                   baseline_ready_frame=7933, teleport_later_than_R000_frames=672,
                   baseline_trace_sha256=sha(baseline_path),
                   comparable_arrival_fields=comparable, runs=runs,
                   limitations='Bounded through 8700. Same destination and listed arrival fields; '
                   'not identical full emulator state. No wall/gap bypass, ending teleport, '
                   'full-run completion, or R000 improvement claimed.')
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(checkpoints[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(checkpoints)
    files = {'continuation-summary.json': json.dumps(summary, indent=2) + '\n',
             'continuation-checkpoints.csv': stream.getvalue()}
    for name, content in files.items():
        path = HERE / 'evidence' / name
        if args.write:
            with path.open('x') as output:
                output.write(content)
        else:
            assert path.read_text() == content, name
    print('Verified 42-frame local gain to correct 8-1; 672 frames later than R000.')


if __name__ == '__main__':
    main()
