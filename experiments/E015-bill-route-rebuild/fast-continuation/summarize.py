#!/usr/bin/env python3
"""Audit and compact the complete next-level continuation repair."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / 'local/experiments/E015'
RUNS = ['fast-continuation-brake-001', 'fast-continuation-late-001', 'fast-continuation-fraction-001']
PROBES = ['fast-continuation-baseline-probe-001', 'fast-continuation-seed-probe-002',
          'fast-continuation-filled-brake-probe-001', 'fast-continuation-repaired-probe-001']
SELECTED = 'fraction-f12274-r'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    with path.open() as file:
        return list(csv.DictReader(file))


def write(path, rows):
    with path.open('w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def ready(row):
    return all(int(row[k]) == v for k, v in dict(world=7, level=2, mode=1,
        task=3, engine=8, area_type=1, area_pointer=33, entrance_page=8).items())


def main():
    records, screening, checkpoints, hashes = [], [], [], set()
    success = []
    for name in RUNS:
        run, obs = LOCAL / name, LOCAL / (name + '-observed')
        meta = json.loads((run / 'run.json').read_text())
        observer = json.loads((obs / 'observation.json').read_text())
        assert meta['status'] == observer['status'] == 'complete'
        assert observer['source_run_sha256'] == sha(run / 'run.json')
        for file, digest in observer['outputs_sha256'].items():
            assert sha(obs / file) == digest
        rows = read(run / 'results.csv')
        assert rows[0]['trial_id'] == 'baseline'
        assert rows[0]['ram_sha256'] == next(r for r in rows if r['trial_id'] == 'noop')['ram_sha256']
        assert meta['candidate_sha256']['noop.fm2'] == meta['hashes_sha256']['movie']
        hashes.update(meta['candidate_sha256'].values())
        for row in rows[1:]:
            ident = row['trial_id']
            screening.append(dict(batch=name, trial_id=ident,
                movie_sha256=meta['candidate_sha256'][ident + '.fm2'],
                ready_frame=row['target_frame'], ram_sha256=row['ram_sha256'],
                end_world=row['world_index'], end_level=row['level_index'],
                end_area_pointer=row['area_pointer']))
            if row['target_frame']:
                success.append(dict(batch=name, trial_id=ident,
                    ready_frame=int(row['target_frame']),
                    movie_sha256=meta['candidate_sha256'][ident + '.fm2']))
        ids = ['baseline', SELECTED, 'brake-s12273-n2-both12288', 'late-s12304-n1-l']
        checkpoints.extend(dict(batch=name, **r) for r in read(obs / 'checkpoints.csv') if r['trial_id'] in ids)
        records.append(dict(name=name, entries=len(meta['config']['trials']),
            branch=meta['config']['branch_frame'], end=meta['config']['end_frame'],
            target=meta['config']['target'], hashes=meta['hashes_sha256'], source=meta['source'],
            run_sha256=sha(run / 'run.json'), results_sha256=sha(run / 'results.csv'),
            observer=observer, restore_controls='passed'))
    assert sum(r['entries'] for r in records) == 257
    assert len(success) == 10 and all(r['ready_frame'] == 13122 for r in success)
    probes, trace_rows, all_rows = {}, [], {}
    frames = {12220, 12225, 12240, 12274, 12275, 12280, 12288, 12316, 12317,
              12318, 12475, 13121, 13122, 13250}
    for name in PROBES:
        path = LOCAL / name
        meta = json.loads((path / 'probe.json').read_text())
        assert sha(path / 'trace.csv') == meta['trace_sha256']
        assert sha(HERE / 'probe.py') == meta['script_sha256']
        assert sha(HERE / 'probe.lua') == meta['worker_sha256']
        rows = read(path / 'trace.csv')
        all_rows[name] = {int(r['frame']): r for r in rows}
        meta['observed_ready'] = next((int(r['frame']) for r in rows if ready(r)), None)
        probes[name] = meta
        trace_rows.extend(dict(probe=name, **r) for r in rows if int(r['frame']) in frames)
    base, repaired = all_rows[PROBES[0]], all_rows[PROBES[-1]]
    fields = ['x_page', 'x', 'x_sub', 'x_speed', 'x_force', 'y', 'y_page',
              'y_speed', 'state', 'facing', 'moving', 'camera_page', 'camera_x']
    assert all(all(base[n][f] == repaired[n][f] for f in fields) for n in range(12274, 13251))
    assert all(base[n] == repaired[n] for n in range(13122, 13251))
    candidate = HERE / 'candidates/fast-prefix-repaired.fm2'
    selected_hash = next(r['movie_sha256'] for r in success if r['trial_id'] == SELECTED)
    assert sha(candidate) == selected_hash == probes[PROBES[-1]]['movie_sha256']
    seed = HERE.parent / 'speed/candidates/fast-cannon-approach.fm2'
    seed_rows = [r for r in seed.read_text().splitlines() if r.startswith('|')]
    final_rows = [r for r in candidate.read_text().splitlines() if r.startswith('|')]
    changes = [(i + 1, a, b) for i, (a, b) in enumerate(zip(seed_rows, final_rows)) if a != b]
    assert changes == [(12274, '|0|........|........||', '|0|R.......|........||')]
    independent = {}
    for name, file in [('fceux-fast-repaired-001', 'validation.json'), ('timing-fast-repaired-001', 'measurement.json')]:
        path = LOCAL / name
        validation = json.loads((path / file).read_text())
        assert validation['status'] == 'complete' and validation['hashes']['movie'] == selected_hash
        assert sha(path / 'trace.csv') == validation['trace_sha256']
        independent[name] = dict(manifest=str((path / file).relative_to(ROOT)), manifest_sha256=sha(path / file), result=validation)
    assert independent['fceux-fast-repaired-001']['result']['world8_3_ready'] == 13122
    assert independent['timing-fast-repaired-001']['result']['full_completion']
    assert independent['timing-fast-repaired-001']['result']['published_convention_frame'] == 17868
    summary = dict(explicit_entries=257, distinct_movie_hashes=len(hashes),
        runs=records, successful_entries=success, selected_movie=str(candidate.relative_to(ROOT)),
        selected_movie_sha256=selected_hash, added_inputs=changes,
        probes=probes, observed_8_3_ready=13122, baseline_8_3_ready=13122,
        native_movement_matches_baseline_from=12274,
        all_watched_native_state_matches_baseline_from=13122,
        measured_level_frames_saved=0, promoted=False, independent_root_validation=independent,
        note='Input-only continuation repair. Full-horizon native controls and read-only replay pass. Root independently verified FCEUX8-3 ready13122 and full completion at calibrated17868, tying R000; no record claim.',
        superseded_probe='fast-continuation-seed-probe-001 had a mislabeled extra watch at$0405 (enemy4 X fraction, not player velocity fraction). Replaced by seed-probe-002; no inputs or emulation changed.',
        scripts_sha256={p.name: sha(p) for p in HERE.iterdir() if p.suffix in ['.py', '.lua']})
    (HERE / 'run-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    write(HERE / 'screening.csv', screening)
    write(HERE / 'selected-checkpoints.csv', checkpoints)
    write(HERE / 'comparison.csv', trace_rows)
    print('257 entries;', len(hashes), 'distinct movies; 10 repaired continuations reach8-3 at13122; all evidence checks pass')


if __name__ == '__main__':
    main()
