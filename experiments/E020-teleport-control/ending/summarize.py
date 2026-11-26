#!/usr/bin/env python3
"""Catalog the fixed ending-input batches; no emulator launch or RAM writes."""
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
LOCAL = ROOT / 'local/experiments/E020'
SELECTIONS = {'one': 'pole-f1288-m03', 'eight': 'pole-f14489-m03'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def main():
    evidence = HERE / 'evidence'
    candidates = HERE / 'candidates'
    outputs = [evidence / name for name in ['native-summary.json', 'checkpoints.csv']]
    outputs += [HERE / 'results.csv']
    outputs += [candidates / f'{window}-LR-contact.fm2' for window in SELECTIONS]
    assert not any(path.exists() for path in outputs), 'Refusing to replace existing evidence'
    screening, checkpoints, runs, selected, copies = [], [], [], [], []
    hashes = set()
    fields = ['frame', 'world', 'level', 'mode', 'task', 'engine', 'state', 'facing',
              'moving', 'saved_pad', 'x_page', 'x', 'x_sub', 'y', 'y_high', 'speed',
              'camera_page', 'camera_x', 'destination', 'entrance', 'scroll_lock']
    for window, trial_id in SELECTIONS.items():
        directory = LOCAL / f'ending-{window}-001'
        manifest = json.loads((directory / 'run.json').read_text())
        config_path = LOCAL / f'ending-{window}.json'
        config = json.loads(config_path.read_text())
        assert manifest['status'] == 'complete'
        assert (directory / 'complete.txt').read_text() == 'ok\n'
        assert manifest['explicit_trials'] == len(config['trials']) == 193
        assert sha(config_path) == manifest['hashes']['config']
        assert sha(Path(manifest['movie'])) == manifest['hashes']['movie']
        assert sha(directory / 'results.csv') == manifest['results_sha256']
        assert sha(directory / 'trace.csv') == manifest['trace_sha256']
        result = {row['id']: row for row in read_csv(directory / 'results.csv')}
        assert result['noop']['ram_hex'] == result['baseline']['ram_hex']
        assert sha(directory / 'candidates/noop.fm2') == manifest['hashes']['movie']
        trace = defaultdict(list)
        for row in read_csv(directory / 'trace.csv'):
            trace[row['id']].append(row)
        expected_ids = ['baseline'] + [trial['id'] for trial in config['trials']]
        assert list(trace) == expected_ids
        reached, invalid, window_hashes = 0, 0, set()
        for name in expected_ids:
            rows = trace[name]
            assert [int(row['frame']) for row in rows] == list(range(config['branch_frame'] + 1, config['end_frame'] + 1))
            end = next((row for row in rows if row['engine'] in ('4', '5')), None)
            engine5 = next((row for row in rows if row['engine'] == '5'), None)
            bad = sum(int(row['facing']) not in (1, 2) for row in rows)
            digest = manifest['hashes']['movie'] if name == 'baseline' else sha(directory / 'candidates' / (name + '.fm2'))
            if name != 'baseline':
                reached += end is not None
                invalid += bad > 0
                hashes.add(digest)
                window_hashes.add(digest)
            positions = [int(row['x_page']) * 256 + int(row['x']) + int(row['x_sub']) / 256 for row in rows]
            screening.append(dict(window=window, id=name,
                kind='automatic_direct_baseline' if name == 'baseline' else 'explicit',
                movie_sha256=digest, first_ending_engine=end['engine'] if end else '',
                first_ending_frame=end['frame'] if end else '',
                facing_at_first_ending=end['facing'] if end else '',
                first_engine5=engine5['frame'] if engine5 else '',
                sampled_invalid_facing_frames=bad,
                max_step_between_logged_frames=max(abs(b-a) for a,b in zip(positions,positions[1:])),
                final_engine=rows[-1]['engine'], final_x=positions[-1],
                final_y=rows[-1]['y'], final_state=rows[-1]['state'],
                final_ram_sha256=hashlib.sha256(bytes.fromhex(result[name]['ram_hex'])).hexdigest()))
            if name in ('baseline', trial_id):
                frames = set(range(config['branch_frame'] + 1, config['branch_frame'] + 7))
                frames.add(config['end_frame'])
                if engine5:
                    frame = int(engine5['frame'])
                    frames.update((frame-1,frame,frame+1))
                for row in rows:
                    if int(row['frame']) in frames:
                        checkpoints.append(dict(window=window,id=name,**{key:row[key] for key in fields}))
        runs.append(dict(window=window,local_output=str(directory.relative_to(ROOT)),
            manifest=manifest,config=config,explicit_entries=193,
            distinct_explicit_movies=len(window_hashes),
            explicit_entries_reaching_ending_engine=reached,
            explicit_entries_with_invalid_facing_after_frame=invalid,
            control_checks={'full_savestate_restore_worker_assertions':'passed',
                            'automatic_restored_baseline_final_ram':'passed',
                            'explicit_noop_final_ram':'matches direct baseline',
                            'explicit_noop_movie':'matches parent'}))
        source = directory / 'candidates' / (trial_id + '.fm2')
        dest = candidates / f'{window}-LR-contact.fm2'
        copies.append((source,dest))
        selected.append(dict(window=window,trial=trial_id,source=str(source.relative_to(ROOT)),
                             retained=str(dest.relative_to(ROOT)),sha256=sha(source)))

    assert len(screening) == 388
    assert [run['explicit_entries_reaching_ending_engine'] for run in runs] == [177,193]
    assert not any(run['explicit_entries_with_invalid_facing_after_frame'] for run in runs)
    evidence.mkdir(parents=True,exist_ok=True)
    candidates.mkdir(exist_ok=True)
    for source,dest in copies:
        with dest.open('xb') as output:
            output.write(source.read_bytes())
    for path, rows in [(HERE/'results.csv',screening),(evidence/'checkpoints.csv',checkpoints)]:
        with path.open('x',newline='') as output:
            writer=csv.DictWriter(output,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    summary=dict(status='native_complete',explicit_entries=386,
        distinct_explicit_movie_hashes=len(hashes),automatic_direct_baselines=2,
        automatic_restoration_repeats=2,explicit_inherited_noops=2,
        source_model='Initial flag contact normalizes facing; scripted ending input overrides user mask.',
        findings='370 explicit entries reached ending engine4/5 at the baseline contact frame; all had facing1. Sixteen 1-1 entries did not enter an ending routine by1386. No sampled invalid facing or earlier contact.',
        limitations='After-frame native evidence. No next-level target, instruction-hook proof, full-run timing or global impossibility claim. FCEUX is coordinated by root.',
        runs=runs,selected_movies=selected,summarizer_sha256=sha(Path(__file__)))
    with (evidence/'native-summary.json').open('x') as output:
        output.write(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({key:summary[key] for key in ['status','explicit_entries','distinct_explicit_movie_hashes']}))


if __name__=='__main__':
    main()
