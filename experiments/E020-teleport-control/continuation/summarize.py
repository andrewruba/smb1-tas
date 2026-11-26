#!/usr/bin/env python3
"""Collect only completed, hash-checked continuation batches; never run games."""
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
LOCAL = ROOT / 'local/experiments/E020'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def csv_rows(path):
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def position(row):
    return int(row['x_page']) * 256 + int(row['x']) + int(row['x_sub']) / 256


def main():
    summaries, checkpoints, runs = [], [], []
    for directory in sorted(LOCAL.glob('continuation-*-001')):
        manifest_path = directory / 'run.json'
        if not manifest_path.exists():
            continue
        manifest = json.loads(manifest_path.read_text())
        assert manifest['status'] == 'complete'
        assert (directory / 'complete.txt').read_text() == 'ok\n'
        config_path = LOCAL / (directory.name.removesuffix('-001') + '.json')
        config = json.loads(config_path.read_text())
        assert manifest['hashes']['config'] == sha(config_path)
        assert manifest['hashes']['movie'] == sha(Path(manifest['movie']))
        assert manifest['trace_sha256'] == sha(directory / 'trace.csv')
        assert manifest['results_sha256'] == sha(directory / 'results.csv')
        result = {row['id']: row for row in csv_rows(directory / 'results.csv')}
        assert result['noop']['ram_hex'] == result['baseline']['ram_hex']
        assert sha(directory / 'candidates/noop.fm2') == manifest['hashes']['movie']
        groups = defaultdict(list)
        for row in csv_rows(directory / 'trace.csv'):
            groups[row['id']].append(row)
        assert list(groups) == ['baseline'] + [trial['id'] for trial in config['trials']]
        for name, rows in groups.items():
            assert [int(row['frame']) for row in rows] == list(range(config['branch_frame'] + 1, config['end_frame'] + 1))
            final = rows[-1]
            digest = manifest['hashes']['movie'] if name == 'baseline' else sha(directory / 'candidates' / (name + '.fm2'))
            record = dict(batch=directory.name, id=name, movie_sha256=digest)
            chosen_frames = {int(rows[0]['frame']), int(final['frame'])}
            for threshold in [600, 640, 700, 720, 784, 800, 864, 928]:
                match = next((row for row in rows if position(row) >= threshold and row['world'] == '3' and row['level'] == '1' and row['engine'] == '8'), None)
                record['first_x' + str(threshold)] = match['frame'] if match else ''
                if match:
                    chosen_frames.add(int(match['frame']))
            ready = next((row for row in rows if all(row[key] == value for key, value in
                dict(world='7', level='0', engine='8', mode='1', task='3',
                     area_type='1', destination='48', entrance='0').items())), None)
            record['first_8_1_ready'] = ready['frame'] if ready else ''
            if ready:
                chosen_frames.add(int(ready['frame']))
            record.update(final_world=final['world'], final_level=final['level'],
                          final_engine=final['engine'], final_x=position(final),
                          final_y=final['y'], final_state=final['state'],
                          final_camera=int(final['camera_page'])*256+int(final['camera_x']),
                          final_ram_sha256=hashlib.sha256(bytes.fromhex(result[name]['ram_hex'])).hexdigest())
            summaries.append(record)
            for previous, row in zip(rows, rows[1:]):
                if previous['engine'] != row['engine'] or (previous['state'] != '0' and row['state'] == '0'):
                    chosen_frames.add(int(row['frame']))
            for row in rows:
                if int(row['frame']) in chosen_frames:
                    checkpoints.append(dict(batch=directory.name, **row))
        runs.append(dict(batch=directory.name, manifest=manifest, config=config,
                         controls='Restored baseline and explicit no-op match direct baseline.'))
    (HERE / 'evidence').mkdir(exist_ok=True)
    for path, rows in [(HERE / 'results.csv', summaries), (HERE / 'evidence/checkpoints.csv', checkpoints)]:
        with path.open('w', newline='') as output:
            writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    summary = dict(status='native_screening', explicit_entries=sum(run['manifest']['explicit_trials'] for run in runs),
                   distinct_explicit_movie_hashes=len({row['movie_sha256'] for row in summaries if row['id'] != 'baseline'}),
                   runs=runs, summarizer_sha256=sha(Path(__file__)),
                   limitations='After-frame native evidence; independent FCEUX verification and full-run timing are separate.')
    (HERE / 'evidence/native-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({key: summary[key] for key in ['status', 'explicit_entries', 'distinct_explicit_movie_hashes']}))


if __name__ == '__main__':
    main()
