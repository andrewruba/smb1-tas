#!/usr/bin/env python3
"""Catalog E017's bounded repair runs; does not execute emulator trials."""
import csv
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

ARM = Path(__file__).resolve().parent
ROOT = ARM.parents[3]
LOCAL = ROOT / 'local/experiments/E017'
RUNS = ['edge-coast', 'edge-ground', 'turn-b01', 'turn-b02', 'return']
SELECTED = {
    'edge-coast': ['baseline', 'coast-j3664-h2-p3661-n3-L'],
    'turn-b01': ['t2-j6-h4-d9', 't0-j1-h4-d4'],
    'return': ['baseline', 'j3740-n1-pR-h4', 'j3741-n2-pR-h4'],
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def readcsv(path):
    with path.open() as file:
        return list(csv.DictReader(file))


def module(name):
    spec = importlib.util.spec_from_file_location(name, ARM / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def writecsv(name, rows):
    with (ARM / name).open('w', newline='') as file:
        out = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def changed_inputs(movie, parent):
    a = [s.split('|') for s in movie.read_text().splitlines() if s.startswith('|')]
    b = [s.split('|') for s in parent.read_text().splitlines() if s.startswith('|')]
    assert len(a) == len(b)
    for x, y in zip(a, b):
        assert x[1] == y[1] and x[3:] == y[3:]
    return module('edge').compress({i + 1: x[2] for i, (x, y) in enumerate(zip(a, b)) if x[2] != y[2]})


def main():
    edge, turn, ret = module('edge'), module('turn'), module('return')
    turns = turn.generate()
    expected = {
        'edge-coast': edge.generate('coast'),
        'edge-ground': edge.generate('ground'),
        'turn-b01': dict(turns, trials=turns['trials'][:900]),
        'turn-b02': dict(turns, trials=turns['trials'][900:]),
        'return': ret.generate(),
    }
    entries, checkpoints, manifest, movie_hashes = [], [], [], set()
    for name in RUNS:
        run = LOCAL / ('transfer-repair-' + name + '-001')
        obs = LOCAL / ('transfer-repair-' + name + '-observed-001')
        meta = json.loads((run / 'run.json').read_text())
        assert meta['status'] == 'complete' and meta['config'] == expected[name]
        assert (obs / 'complete.txt').read_text() == 'ok\n'
        for key, path in [('driver', ROOT / 'scripts/try_inputs.py'), ('worker', ROOT / 'scripts/try_inputs.lua')]:
            assert meta['hashes_sha256'][key] == sha(path)
        results = {x['trial_id']: x for x in readcsv(run / 'results.csv')}
        observations = {x['trial_id']: x for x in readcsv(obs / 'summary.csv')}
        if 'noop' in results:
            assert results['baseline']['ram_sha256'] == results['noop']['ram_sha256']
            assert results['baseline']['target_frame'] == results['noop']['target_frame']
        for trial in meta['config']['trials']:
            r, o = results[trial['id']], observations[trial['id']]
            candidate = run / r['candidate_path']
            identity = sha(candidate)
            assert identity == meta['candidate_sha256'][candidate.name]
            movie_hashes.add(identity)
            entries.append(dict(batch=name, trial_id=trial['id'], target_frame=r['target_frame'],
                                first_observed_control4=o['activation'], pipe_entry=o['pipe_entry'],
                                death=o['death'], below=o['below'], final_x=o['final_x'],
                                final_y=o['final_y'], final_engine=o['final_engine'],
                                ram_sha256=r['ram_sha256'], movie_sha256=identity))
        for row in readcsv(obs / 'checkpoints.csv'):
            if row['trial_id'] in SELECTED.get(name, []) and (int(row['frame']) % 5 == 0 or int(row['frame']) in range(3661,3666) or int(row['frame']) in range(3737,3753) or int(row['frame']) in [3701,3702,3716,3723,3766,3769,3772,3773,3981,4100]):
                checkpoints.append(dict(batch=name, **row))
        explicit = [r for r in entries if r['batch'] == name]
        manifest.append(dict(batch=name, explicit_entries=len(meta['config']['trials']),
                             run_path=str(run.relative_to(ROOT)), observation_path=str(obs.relative_to(ROOT)),
                             target_frames=dict(Counter(r['target_frame'] or 'not_reached' for r in explicit)),
                             death_frames=dict(Counter(r['death'] or 'none_observed' for r in explicit)),
                             hashes_sha256=meta['hashes_sha256'],
                             evidence_sha256={str((run / f).relative_to(ROOT)): sha(run / f) for f in ['run.json','results.csv','job.lua']},
                             observation_sha256=sha(obs / 'observation.json')))
    assert len(entries) == 1758
    writecsv('screening.csv', entries)
    writecsv('selected-checkpoints.csv', checkpoints)
    original = LOCAL / 'transfer-repair-final-original-probe-001'
    trace = readcsv(original / 'trace.csv')
    # Original-start replay must equal the selected savestate continuation.
    observed = readcsv(LOCAL / 'transfer-repair-return-observed-001/checkpoints.csv')
    selected = {r['frame']:r for r in observed if r['trial_id'] == 'j3741-n2-pR-h4'}
    fields = {'world':'world','level':'level','mode':'mode','task':'task','engine':'engine','state':'state',
              'x_page':'xpage','x':'x','x_sub':'xsub','x_speed':'speed','x_force':'force','x_absolute':'absolute',
              'friction_high':'friction_hi','friction_low':'friction_lo','facing':'facing','moving':'moving',
              'camera_page':'camera_page','camera_x':'camera_x','warp_control':'warp_control',
              'area_pointer':'area_pointer','entrance_page':'entrance_page'}
    for row in trace:
        if row['frame'] in selected:
            assert all(row[k] == selected[row['frame']][v] for k,v in fields.items())
    first = lambda predicate: next((int(r['frame']) for r in trace if predicate(r)), None)
    metrics = dict(activation=first(lambda r:r['warp_control']=='4'),
                   pipe_entry=first(lambda r:r['engine']=='3'),
                   next_ready=first(lambda r:r['world']=='3' and r['level']=='0' and r['mode']=='1' and r['task']=='3' and r['engine']=='8' and r['area_pointer']=='194' and r['entrance_page']=='6' and r['x_page']=='0'))
    assert metrics == dict(activation=3716,pipe_entry=3772,next_ready=3981)
    writecsv('original-start-checkpoints.csv', [r for r in trace if int(r['frame']) in [3654,3663,3664,3701,3702,3708,3716,3723,3737,3738,3739,3740,3741,3749,3766,3772,3981,4100]])
    parent = ROOT / 'movies/reference/happylee-smb-warps-1715M.fm2'
    retained = {p.name:dict(sha256=sha(p), inputs_relative_to_R000=changed_inputs(p,parent)) for p in sorted((ARM/'candidates').glob('*.fm2'))}
    summary = dict(explicit_entries=1758, distinct_movie_files_sha256=len(movie_hashes), harness_runs=len(RUNS),
                   automatic_baselines=len(RUNS), explicit_noops=4, unused_allocation=742,
                   controller_policy='Unrestricted; actual controller inputs only; shared harness unchanged.',
                   independent_original_start_observations=1,
                   root_long_roof_observation_only='transfer-repair-high-observed-001 replays root\'s preexisting61 entries; not charged twice.',
                   note='first_observed_control4 is left-censored when already set at the branch (return family). Use original-start metrics for activation timing.',
                   status='bounded completed level-route repair; next 4-1 ready ties R000; no frame-rule save',
                   original_start_metrics=metrics, original_probe=json.loads((original/'probe.json').read_text()),
                   retained=retained, runs=manifest)
    verification = ARM.parents[1] / 'verification/continuation-validation.json'
    independent = json.loads(verification.read_text())
    full = independent['full_run']['measurement']
    assert full['status'] == 'complete'
    assert full['hashes']['movie'] == retained['coast-threshold-return-4-1.fm2']['sha256']
    assert full['published_convention_frame'] == 17868
    summary['independent_fceux'] = dict(catalog=str(verification.relative_to(ROOT)),
                                      catalog_sha256=sha(verification),
                                      calibrated_displayed_finish=17868,
                                      full_run_gain=0,
                                      note='Original-start full-run tie independently measured and visual endpoint checked by parent experiment.')
    summary['compact_outputs_sha256'] = {path.name: sha(path) for path in sorted(ARM.glob('*.csv'))}
    (ARM/'run-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:summary[k] for k in ['explicit_entries','distinct_movie_files_sha256','harness_runs','original_start_metrics']},indent=2))

if __name__ == '__main__':
    main()
