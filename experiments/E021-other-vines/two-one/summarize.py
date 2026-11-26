#!/usr/bin/env python3
"""Check completed 2-1 observations and retain compact native evidence."""
import argparse
import csv
import hashlib
import io
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
LOCAL = ROOT / 'local/experiments/E021'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def x(row):
    return int(row['x_page'])*256+int(row['x'])+int(row['x_sub'])/256


def csv_text(data):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(data[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
    return stream.getvalue()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    runs, results, checkpoints = [], [], []
    explicit_hashes = set()
    for directory in sorted(LOCAL.glob('two-one-*-001')):
        if not (directory/'run.json').exists():
            continue
        manifest = json.loads((directory/'run.json').read_text())
        assert manifest['status'] == 'complete'
        assert (directory/'complete.txt').read_text() == 'ok\n'
        config_path = LOCAL/(directory.name.removesuffix('-001')+'.json')
        config = json.loads(config_path.read_text())
        assert sha(config_path) == manifest['hashes']['config']
        assert sha(Path(manifest['movie'])) == manifest['hashes']['movie']
        assert sha(directory/'trace.csv') == manifest['trace_sha256']
        assert sha(directory/'results.csv') == manifest['results_sha256']
        terminal = {row['id']:row for row in rows(directory/'results.csv')}
        assert terminal['noop']['ram_hex'] == terminal['baseline']['ram_hex']
        assert sha(directory/'candidates/noop.fm2') == manifest['hashes']['movie']
        groups = defaultdict(list)
        for row in rows(directory/'trace.csv'):
            groups[row['id']].append(row)
        assert list(groups) == ['baseline']+[trial['id'] for trial in config['trials']]
        for name, trace in groups.items():
            assert [int(row['frame']) for row in trace] == list(range(config['branch_frame']+1,config['end_frame']+1))
            digest = manifest['hashes']['movie'] if name == 'baseline' else sha(directory/'candidates'/(name+'.fm2'))
            if name != 'baseline':
                explicit_hashes.add(digest)
            main_rows = []
            for row in trace:
                if row['mode'] != '1' or row['task'] != '3':
                    break
                main_rows.append(row)
            rec = dict(batch=directory.name,id=name,movie_sha256=digest)
            events = dict(first_attach=lambda r:r['state']=='3',
                          first_x1466=lambda r:int(r['x_page'])*256+int(r['x'])==1466,
                          first_x1536=lambda r:x(r)>=1536 and int(r['y'])<200 and r['y_high']=='1' and r['engine']=='8',
                          first_x1664=lambda r:x(r)>=1664 and int(r['y'])<200 and r['y_high']=='1' and r['engine']=='8',
                          first_ending=lambda r:r['engine'] in ('4','5'))
            for event, predicate in events.items():
                match = next((row for row in main_rows if predicate(row)),None)
                rec[event] = match['frame'] if match else ''
                if match:
                    checkpoints.append(dict(batch=directory.name,id=name,event=event,
                        **{key:match[key] for key in ['frame','world','level','mode','task','engine','state','x_page','x','x_sub','y','y_high','facing','speed','camera_page','camera_x','climb_timer','destination','entrance','player_size','player_status']}))
            ready = next((row for row in trace if all(row[key]==value for key,value in
                dict(world='1',level='1',mode='1',task='3',engine='8',area_type='0').items())),None)
            rec['first_2_2_ready'] = ready['frame'] if ready else ''
            final = trace[-1]
            rec.update(final_x=x(final), final_y=final['y'], final_y_high=final['y_high'],
                       final_engine=final['engine'], final_state=final['state'],
                       final_world=final['world'], final_level=final['level'],
                       final_destination=final['destination'],final_entrance=final['entrance'],
                       final_ram_sha256=hashlib.sha256(bytes.fromhex(terminal[name]['ram_hex'])).hexdigest())
            results.append(rec)
        runs.append(dict(batch=directory.name,manifest=manifest,
                         config_path=str(config_path.relative_to(ROOT)),
                         config_sha256=sha(config_path),
                         explicit_ids=[trial['id'] for trial in config['trials']],
                         controls='Direct, restored and inherited-noop terminal RAM agree.'))
    summary = dict(status='native_bounded_evidence',
                   explicit_entries=sum(run['manifest']['explicit_trials'] for run in runs),
                   distinct_explicit_movies=len(explicit_hashes),runs=runs,
                   full_run_gain_claimed=False,
                   limitations='Native screening. Crossing coordinates alone do not establish obstacle traversal, '
                   'an optimal route, FCEUX compatibility, or an R000 saving.')
    files = {'results.csv':csv_text(results), 'checkpoints.csv':csv_text(checkpoints),
             'native-summary.json':json.dumps(summary,indent=2)+'\n'}
    (HERE/'evidence').mkdir(exist_ok=True)
    for name,content in files.items():
        path = HERE/'evidence'/name
        if args.write:
            path.write_text(content)
        else:
            assert path.read_text()==content,name
    print(json.dumps({key:summary[key] for key in ['status','explicit_entries','distinct_explicit_movies']}))


if __name__ == '__main__':
    main()
