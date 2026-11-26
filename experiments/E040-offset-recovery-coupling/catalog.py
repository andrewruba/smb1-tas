#!/usr/bin/env python3
"""Check completed E040 evidence; --write archives compact results, never gameplay."""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMIT = '3a811a9eaf09d838e559db986eaf725089c8dfa5'
MUTABLE = {'README.md', 'experiment.json', 'results.csv'}
GEOMETRY = ('yhigh', 'y', 'y_fraction', 'y_dummy', 'yspeed', 'state',
            'vertical_force', 'vertical_force_down', 'collision', 'side_timer',
            'crouch', 'collision_disabled')


def digest(data): return hashlib.sha256(data).hexdigest()
def sha(path): return digest(path.read_bytes())
def read(path): return json.loads(path.read_text())
def blob(value): return (json.dumps(value, indent=2)+'\n').encode()
def rows(path): return list(csv.DictReader(path.open(newline='')))
def git_bytes(name):
    return subprocess.check_output(['git', '-C', str(ROOT), 'show', f'{COMMIT}:{name}'])


def csv_blob(values):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(values[0]), lineterminator='\n')
    writer.writeheader(); writer.writerows(values)
    return stream.getvalue().encode()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


def dominates(a, b):
    keys = ('position', 'separation', 'signed_speed')
    return all(a[k] >= b[k] for k in keys) and any(a[k] > b[k] for k in keys)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    prefix = str(HERE.relative_to(ROOT))+'/'
    definition = read(HERE/'definition.json')
    assert git_bytes(prefix+'definition.json') == (HERE/'definition.json').read_bytes()
    pins = definition['files_sha256']; assert len(pins) == 30
    for name, expected in pins.items():
        external = name.startswith(('external/', 'roms/'))
        assert digest((ROOT/name).read_bytes() if external else git_bytes(name)) == expected, name
        if not (name.startswith(prefix) and name[len(prefix):] in MUTABLE):
            assert sha(ROOT/name) == expected, name
    generator = load_module('e040_generator', HERE/'generate.py')
    for name, data in generator.build().items():
        assert (HERE/name).read_bytes() == data, name
    harness = load_module('e040_harness_catalog', ROOT/'scripts/try_inputs.py')
    inputs = read(HERE/'inputs.json'); plan = read(HERE/'plan.json')
    expected_movies = {(r['family'],r['trial_id']):r['sha256'] for r in inputs['trial_movies']}
    watches = dict((key,int(address,16)) for key,address in
                   re.findall(r"\{'(\w+)',(0x[0-9a-f]+)\}", (HERE/'observe.lua').read_text()))
    assert len(watches) == 51
    all_entries, sources, selected, outputs = [], [], [], {}
    for exit_frame in range(6799,6803):
        family = f'exit{exit_frame}'
        run = ROOT/f'local/experiments/E040/{family}-001'
        obs = ROOT/f'local/experiments/E040/{family}-observed-001'
        manifest, observation = read(run/'run.json'), read(obs/'observation.json')
        assert manifest['status'] == observation['status'] == 'complete'
        assert manifest['source'] == {'commit':COMMIT, 'dirty':False}
        assert (run/'complete.txt').read_text() == (obs/'complete.txt').read_text() == 'ok\n'
        config = read(HERE/f'configs/{family}.json')
        assert manifest['config'] == config
        parent = HERE/f'parents/{family}.fm2'
        paths = dict(movie=parent, config=HERE/f'configs/{family}.json',
                     runner=ROOT/'external/nesl/build/nesl', rom=Path(manifest['rom']),
                     driver=ROOT/'scripts/try_inputs.py', worker=ROOT/'scripts/try_inputs.lua')
        assert manifest['hashes_sha256'] == {k:sha(p) for k,p in paths.items()}
        _, lines, indices, parent_inputs = harness.read_movie(parent)
        job = harness.validate_config(config, parent_inputs)
        job.update(rom=manifest['rom'], out=str(run), inputs=parent_inputs)
        assert (run/'job.lua').read_text() == 'return '+harness.lua_value(job)+'\n'
        assert observation['job_reconstructed'] is True
        assert observation['source_run_sha256'] == sha(run/'run.json')
        assert observation['job_sha256'] == sha(run/'job.lua')
        assert observation['driver_sha256'] == sha(HERE/'observe.py')
        assert observation['worker_sha256'] == sha(HERE/'observe.lua')
        assert observation['runner_sha256'] == sha(paths['runner'])
        assert observation['branch_ram_sha256'] == sha(obs/'branch-ram.hex')
        assert len(bytes.fromhex((obs/'branch-ram.hex').read_text().strip())) == 2048
        assert observation['explicit_reobservations'] == 10 and observation['new_input_trials'] == 0
        assert observation['automatic_controls'] == 2
        for name, expected in observation['outputs_sha256'].items():
            assert sha(obs/name) == expected, name
        trials = {t['id']:t for t in config['trials']}
        ids = ['baseline', *trials]
        terminal = {r['trial_id']:bytes.fromhex(r['ram_hex']) for r in rows(obs/'terminal.csv')}
        native = {r['trial_id']:bytes.fromhex(r['ram_hex']) for r in rows(run/'observations.csv')}
        assert list(terminal) == list(native) == ids and terminal == native
        assert terminal['noop'] == terminal['baseline']
        results = {r['trial_id']:r for r in rows(run/'results.csv')}
        first40 = {r['trial_id']:r['first40'] for r in rows(obs/'summary.csv')}
        traces = defaultdict(list)
        for row in rows(obs/'checkpoints.csv'):
            traces[row.pop('trial_id')].append({k:int(v) for k,v in row.items()})
        assert list(traces) == ids and traces['noop'] == traces['baseline']
        for ident, trace in traces.items():
            assert [r['frame'] for r in trace] == list(range(6815,6844))
            assert len(terminal[ident]) == 2048
            last = trace[-1]
            assert all(last[key] == terminal[ident][address] for key,address in watches.items())
            assert results[ident]['ram_sha256'] == digest(terminal[ident])
            assert results[ident]['target_frame'] == '' and results[ident]['emulator_frame'] == '6843'
            assert first40[ident] == str(next((r['frame'] for r in trace if r['speed']==40), ''))
            assert all(last[k] == v for k,v in plan['viable_context'].items())
            if ident == 'baseline': continue
            candidate = run/f'candidates/{ident}.fm2'
            raw = harness.edited_movie(lines, indices, trials[ident])
            assert candidate.read_bytes() == raw
            assert sha(candidate) == expected_movies[family,ident] == manifest['candidate_sha256'][ident+'.fm2']
            position = last['xpage']*256+last['x']+last['xsub']/256
            camera = last['camera_page']*256+last['camera_x']
            entry = dict(family=family, trial_id=ident, movie_sha256=sha(candidate),
                         terminal_ram_sha256=digest(terminal[ident]), first40=first40[ident],
                         position=position, camera=camera, separation=position-camera,
                         signed_speed=last['speed']-256 if last['speed']>=128 else last['speed'],
                         **last)
            all_entries.append(entry)
            if exit_frame > 6799 and ident == f'p{exit_frame+18}-h1':
                path = f'candidates/{family}-recovery-tradeoff.fm2'
                outputs[path] = raw
                selected.append(dict(path=path,family=family,trial_id=ident,sha256=sha(candidate),
                                     purpose='Measured separation/progress tradeoff; no timing gain'))
        if exit_frame == 6799:
            benchmark = rows(HERE/'evidence/benchmark.csv')
            actual = traces['p6817-h1']
            assert len(benchmark) == len(actual) == 29
            fields = [k for k in benchmark[0] if k not in ('trial_id','frame')]
            assert len(fields) == 27
            for expected, row in zip(benchmark, actual):
                assert all(int(expected[k]) == row[k] for k in ['frame',*fields])
            assert observation['benchmark_comparison'] == dict(frames=29,ram_fields=27,values=783,
                mismatches=0,complete_movie_identical_to_existing_e017=True)
        paths_to_pin = [run/p for p in ('run.json','job.lua','results.csv','observations.csv','complete.txt')]
        paths_to_pin += [obs/p for p in ('observation.json','branch-ram.hex','checkpoints.csv','summary.csv','terminal.csv','complete.txt')]
        sources.append(dict(family=family,source_commit=COMMIT,source_dirty=False,
            hashes_sha256={str(p.relative_to(ROOT)):sha(p) for p in paths_to_pin}))
    assert len(all_entries) == len({r['movie_sha256'] for r in all_entries}) == 40
    benchmark = next(r for r in all_entries if (r['family'],r['trial_id'])==('exit6799','p6817-h1'))
    comparable = [r for r in all_entries if r['state']==0 and r['y']==112]
    pareto = [r for r in comparable if dominates(r,benchmark)]
    assert not pareto
    # Archive exact vertical/contact classes without conflating them with the ground benchmark.
    classes = defaultdict(list)
    for entry in all_entries:
        classes[tuple(entry[k] for k in GEOMETRY)].append(entry)
    frontier = [r for group in classes.values() for r in group
                if not any(dominates(other,r) for other in group)]
    best = [max((r for r in all_entries if r['family']==f'exit{e}'),
                key=lambda r:(r['position'],r['separation'],r['signed_speed'],-len(r['trial_id'])))
            for e in range(6799,6803)]
    outputs['evidence/entries.csv'] = csv_blob(all_entries)
    outputs['evidence/results.json'] = blob(dict(
        status='no_gain',source_commit=COMMIT,definition_sha256=sha(HERE/'definition.json'),
        definition_pins=30,explicit_entries=40,changed_entries=36,inherited_noops=4,
        harness_automatic_controls=8,observer_automatic_controls=8,unchanged_reobservations=40,
        terminal_ram_comparisons=44,terminal_ram_bytes_each=2048,watched_fields=51,
        observed_samples=1276,benchmark_values=783,benchmark_mismatches=0,
        comparable_grounded_entries=len(comparable),strict_pareto_improvements=0,
        geometry_class_fields=list(GEOMETRY),geometry_classes=len(classes),
        diagnostic_nondominated=[dict(family=r['family'],trial_id=r['trial_id']) for r in frontier],
        best_per_parent=[{k:r[k] for k in ('family','trial_id','position','camera','separation','signed_speed','first40','y','state','terminal_ram_sha256')} for r in best],
        sources=sources,selected=selected,new_fceux_replays=0,followup_trials=0,
        conclusion='No progress/separation/speed Pareto improvement over E017 within the frozen family. Later contacts gain separation at a larger progress cost. No timing saving or global optimality claim.'))
    for name, data in outputs.items():
        path = HERE/name
        if args.write:
            path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(data)
        else:
            assert path.read_bytes() == data, name
    print(f'E040: 30 definition pins, 40 exact movies, 44 full-RAM comparisons, 783 benchmark values; {len(pareto)} Pareto gains. No gameplay run.')


if __name__ == '__main__': main()
