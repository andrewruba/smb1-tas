#!/usr/bin/env python3
"""Compact evidence for E015 shell creation and terrain continuation."""
import csv
import hashlib
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / 'local/experiments/E015'
RUNS = ['shell-create-001', 'shell-create-002', 'shell-second-001',
        'shell-second-002', 'shell-second-003', 'shell-follow-001']
SELECTED = {
    'slot2-right-shell': ('shell-second-002', 'second-j12039-h1-b12050-r12080-rb'),
    'slot3-right-shell': ('shell-second-002', 'second-j12039-h8-b12066-r12096-rb'),
}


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


def main():
    records, screening, checkpoints, selected_events = [], [], [], []
    movie_hashes = set()
    for name in RUNS:
        run, obs = LOCAL / name, LOCAL / (name + '-observed')
        meta = json.loads((run / 'run.json').read_text())
        observer = json.loads((obs / 'observation.json').read_text())
        assert meta['status'] == observer['status'] == 'complete'
        assert observer['source_run_sha256'] == sha(run / 'run.json')
        for file, digest in observer['outputs_sha256'].items():
            assert sha(obs / file) == digest
        results = read(run / 'results.csv')
        assert results[0]['trial_id'] == 'baseline'
        assert results[0]['ram_sha256'] == next(r for r in results if r['trial_id'] == 'noop')['ram_sha256']
        assert meta['candidate_sha256']['noop.fm2'] == meta['hashes_sha256']['movie']
        movie_hashes.update(meta['candidate_sha256'].values())
        summaries = {r['trial_id']: r for r in read(obs / 'summary.csv')}
        events = read(obs / 'shell-events.csv')
        assert not any(r['event'] == 'goomba_defeated' for r in events)
        for result in results[1:]:
            ident = result['trial_id']
            own = [r for r in events if r['trial_id'] == ident]
            right = [r for r in own if r['event'] == 'kicked' and r['direction'] == '1']
            first = right[0] if right else {}
            summary = summaries[ident]
            screening.append(dict(batch=name, trial_id=ident,
                movie_sha256=meta['candidate_sha256'][ident + '.fm2'],
                ram_sha256=result['ram_sha256'],
                shell_observed=int(bool(own)),
                first_observed_right=first.get('frame', ''),
                first_right_slot=first.get('slot', ''),
                first_right_x=first.get('x', ''), first_right_y=first.get('y', ''),
                end_x=summary['end_x'], end_y=summary['end_y'],
                end_y_high=summary['end_y_high'],
                below_playfield_frame=summary['below_playfield_frame'],
                death_frame=summary['death_frame'],
                first_lower_right=summary['first_lower_right']))
        ids = [ident for batch, ident in SELECTED.values() if batch == name]
        if name == 'shell-follow-001':
            ids += ['noop', 'run', 'follow-j12145-h24']
        if ids:
            ids.append('baseline')
            checkpoints.extend(dict(batch=name, **r) for r in read(obs / 'checkpoints.csv') if r['trial_id'] in ids)
            selected_events.extend(dict(batch=name, **r) for r in events if r['trial_id'] in ids)
        records.append(dict(name=name, entries=len(meta['config']['trials']),
            branch=meta['config']['branch_frame'], end=meta['config']['end_frame'],
            source=meta['source'], hashes=meta['hashes_sha256'],
            run_sha256=sha(run / 'run.json'), results_sha256=sha(run / 'results.csv'),
            observer=observer, restore_controls='passed'))
    total = sum(r['entries'] for r in records)
    assert total == 2941
    selected = {}
    for name, (batch, ident) in SELECTED.items():
        src = LOCAL / batch / 'candidates' / (ident + '.fm2')
        dst = HERE / 'candidates' / (name + '.fm2')
        shutil.copy2(src, dst)
        selected[name] = dict(batch=batch, trial_id=ident, sha256=sha(dst),
            row=next(r for r in screening if r['batch'] == batch and r['trial_id'] == ident))
    probes = {}
    for kind in ['baseline', 'seed']:
        path = LOCAL / ('shell-terrain-' + kind + '-001')
        meta = json.loads((path / 'probe.json').read_text())
        assert sha(path / 'trace.csv') == meta['trace_sha256']
        for file, digest in meta['screenshots_sha256'].items():
            assert sha(path / file) == digest
        probes[kind] = meta
        # Commit a compact, all-six-slot terrain trace; screenshots remain local.
        rows = read(path / 'trace.csv')
        keep = {12089, 12095, 12105, 12120, 12121, 12125, 12128,
                12130, 12140, 12145, 12150, 12151, 12152, 12153, 12155}
        write(HERE / ('terrain-' + kind + '-checkpoints.csv'),
              [r for r in rows if int(r['frame']) in keep])
    summary = dict(explicit_entries=total, distinct_movie_hashes=len(movie_hashes),
        runs=records, selected=selected, terrain_probes=probes,
        goomba_defeat_events=0, promoted=False,
        conclusion='Created rightward shells in slots2 and3. The selected slot3 shell falls into the pre-Goomba cannon gap; no tested shell hits either Goomba. No comparable next-level or full-run timing gain measured.',
        observation_limits='Shell events are observed state changes, not CPU hooks. A shell present at the branch is recorded on the first observed frame; that is not a fresh kick. Baseline restore checks cover established summary/checkpoints/Bill events/RAM; shell events are read-only additions and hash-verified, not separately compared by the observer restore check.',
        scripts_sha256={p.name: sha(p) for p in HERE.iterdir() if p.suffix in ['.py', '.lua']})
    (HERE / 'run-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    write(HERE / 'screening.csv', screening)
    write(HERE / 'selected-checkpoints.csv', checkpoints)
    write(HERE / 'selected-shell-events.csv', selected_events)
    print(total, 'entries;', len(movie_hashes), 'distinct movies; controls and evidence hashes passed')


if __name__ == '__main__':
    main()
