#!/usr/bin/env python3
"""Validate exact completed configs and archive compact E018 camera evidence."""
import csv
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / 'local/experiments/E018'
sys.path.insert(0, str(HERE))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def module(name):
    spec = importlib.util.spec_from_file_location('camera_' + name, HERE / (name + '.py'))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def write_rows(path, rows):
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def position(row):
    return int(row['xpage']) * 256 + int(row['x']) + int(row['xsub']) / 256


def main():
    configs = {f'camera-{name}-001': module(name).generate() for name in ['pilot', 'phase', 'edge']}
    refine = module('refine')
    configs.update({f'camera-refine-{name}-001': refine.generate(name) for name in refine.PARENTS})
    retained = {sha(path): str(path.relative_to(HERE)) for path in HERE.glob('candidates/*.fm2')}
    screens, selected, runs, unique_movies = [], [], [], set()
    pilot_rows = {}
    phase_forces = set()
    for name, expected in configs.items():
        run = LOCAL / name
        manifest = json.loads((run / 'run.json').read_text())
        assert manifest['status'] == 'complete' and manifest['config'] == expected, name
        assert (run / 'complete.txt').read_text() == 'ok\n'
        results = list(csv.DictReader((run / 'results.csv').open()))
        assert len(results) == len(expected['trials']) + 1 and results[0]['trial_id'] == 'baseline'
        baseline = results[0]
        for result, trial in zip(results[1:], expected['trials']):
            assert result['trial_id'] == trial['id']
            movie_hash = manifest['candidate_sha256'][trial['id'] + '.fm2']
            unique_movies.add(movie_hash)
            assert sha(run / result['candidate_path']) == movie_hash
            if not trial['edits']:
                assert result['ram_sha256'] == baseline['ram_sha256']
                assert movie_hash == manifest['hashes_sha256']['movie']
        observed = LOCAL / (name + '-observed')
        observation = json.loads((observed / 'observation.json').read_text())
        assert observation['status'] == 'complete'
        assert observation['source_run_sha256'] == sha(run / 'run.json')
        assert observation['job_sha256'] == sha(run / 'job.lua')
        for filename, digest in observation['outputs_sha256'].items():
            assert sha(observed / filename) == digest
        selected_ids = {'baseline', 'noop'} | {movie[:-4] for movie, digest in manifest['candidate_sha256'].items() if digest in retained}
        metrics = {}
        for row in csv.DictReader((observed / 'checkpoints.csv').open()):
            trial = row['trial_id']
            frame = int(row['frame'])
            metric = metrics.setdefault(trial, dict(source_pipe='', warp_ready='', final_pipe='', pipe_world='', pipe_pointer='', pipe_x='', first_land='', landing_x='', landing_speed='', landing_force='', x7710='', y7710='', speed7710=''))
            if name == 'camera-pilot-001':
                pilot_rows.setdefault(trial, {})[frame] = {key: int(value) for key, value in row.items() if key not in ['trial_id', 'frame']}
            if name == 'camera-phase-001' and frame == 7141 and trial not in ['baseline', 'noop']:
                phase_forces.add(int(row['force']))
            if row['engine'] == '3':
                if row.get('area_type') == '2' and not metric['source_pipe']:
                    metric['source_pipe'] = frame
                if row.get('area_type') == '1' and not metric['final_pipe']:
                    metric.update(final_pipe=frame, pipe_world=int(row['world']), pipe_pointer=int(row['pointer']), pipe_x=position(row))
            predicate = {'world': '3', 'level': '1', 'mode': '1', 'task': '3', 'engine': '8', 'area_type': '1', 'pointer': '47', 'entrance': '0'}
            if not metric['warp_ready'] and all(row.get(key) == value for key, value in predicate.items()) and int(row['xpage']) < 2:
                metric['warp_ready'] = frame
            if not metric['first_land'] and 7630 <= frame <= 7680 and row['engine'] == '8' and row['state'] == '0' and row['y'] == '128':
                metric.update(first_land=frame, landing_x=position(row), landing_speed=int(row['speed']) - 256 if int(row['speed']) >= 128 else int(row['speed']), landing_force=int(row['force']))
            if frame == 7710:
                metric.update(x7710=position(row), y7710=int(row['y']), speed7710=int(row['speed']) - 256 if int(row['speed']) >= 128 else int(row['speed']))
            checkpoints = {7067, 7103, 7104, 7105, 7109, 7141, 7161, 7162, 7163, 7238, 7543, 7544, 7562, 7624, 7625, 7630, 7634, 7657, 7658, 7659, 7660, 7661, 7662, 7663, 7664, 7665, 7686, 7688, 7690, 7709, 7710, 7713, 7714, 7715, 7767, 7770, 7788, 7933, 8000}
            if trial in selected_ids and frame in checkpoints:
                selected.append(dict(batch=name, **row))
        for result in results[1:]:
            trial = result['trial_id']
            digest = manifest['candidate_sha256'][trial + '.fm2']
            screens.append(dict(batch=name, trial_id=trial, movie_sha256=digest,
                                retained_path=retained.get(digest, ''), target_frame=result['target_frame'],
                                end_ram_sha256=result['ram_sha256'], **metrics.get(trial, {})))
        runs.append(dict(name=name, entries=len(expected['trials']), target_counts=dict(Counter(row['target_frame'] or 'not_reached' for row in results[1:])),
                         config_reproduction='exact', no_op_controls='passed', source=manifest['source'], hashes_sha256=manifest['hashes_sha256'],
                         run_sha256=sha(run / 'run.json'), results_sha256=sha(run / 'results.csv'), observation=observation))
    assert len(screens) == 1982 and len(screens) <= 3000
    assert pilot_rows['baseline'] == pilot_rows['noop']
    for frame, baseline in pilot_rows['baseline'].items():
        changed = pilot_rows['omit-right-7067'][frame]
        assert all(changed[key] == value for key, value in baseline.items() if key != 'force')
        assert (changed['force'] - baseline['force']) % 256 == 28
    assert phase_forces == set(range(4, 256, 8))
    shared = {name: sha(ROOT / 'scripts' / name) for name in ['try_inputs.py', 'try_inputs.lua']}
    assert shared == {'try_inputs.py': '75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d', 'try_inputs.lua': '0cf9ec1de0c551d3f4eb83eac2e05a07ae383d69729355e2faf04955a8c9c1e5'}
    write_rows(HERE / 'screening.csv', screens)
    write_rows(HERE / 'selected-checkpoints.csv', selected)
    report = dict(explicit_entries=len(screens), distinct_movie_hashes=len(unique_movies), harness_runs=len(runs),
                  outcome='No correct 8-1 arrival before 7933; earliest correct final pipe 7714. Input-realizable new force class verified; earlier landing states retained.',
                  pilot=dict(observed_frames=43, force_difference_mod256=28, motion_invariant=True, note='Reused E017 observer does not watch raw saved input. Root FCEUX confirms expected saved_pad difference at7067; movement fields remain equal.'),
                  force_values_before_braking=sorted(phase_forces), runs=runs,
                  retained_movie_sha256={path: digest for digest, path in retained.items()},
                  shared_harness_sha256=shared, scripts_sha256={path.name: sha(path) for path in HERE.glob('*.py')}, observer_worker_sha256=sha(HERE / 'observe.lua'),
                  note='Configured controls and repeated horizons counted; read-only observations excluded. No record promotion; root independent FCEUX verification archived separately.')
    fp = LOCAL / 'fceux-force-pilot-001'
    if (fp / 'validation.json').exists():
        validation = json.loads((fp / 'validation.json').read_text())
        assert validation['status'] == 'complete'
        assert validation['hashes']['movie'] == sha(HERE / 'candidates/force-class-pilot.fm2')
        assert validation['trace_sha256'] == sha(fp / 'trace.csv')
        report['root_independent_force_pilot'] = dict(local_run=str(fp.relative_to(ROOT)), validation_sha256=sha(fp / 'validation.json'), validation=validation,
            note='Root original-start FCEUX confirms force +28 modulo256 through7067–7109, with the deliberate saved_pad difference at7067. No complete-run timing claim.')
    (HERE / 'run-summary.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({key: report[key] for key in ['explicit_entries', 'distinct_movie_hashes', 'harness_runs', 'outcome']}))


if __name__ == '__main__':
    main()
