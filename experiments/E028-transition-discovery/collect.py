#!/usr/bin/env python3
"""Collect compact completed E028 evidence without running any inputs."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / 'local/experiments/E028'
FAMILIES = [
    ('flag', 'flag-pilot.json', 32, 'initial'),
    ('flag-clip', 'flag-clip.json', 49, 'conditional'),
    ('bonus', 'bonus-pilot.json', 73, 'initial'),
    ('flag-fraction', 'flag-fraction.json', 41, 'conditional'),
    ('flag-force', 'flag-force.json', 17, 'conditional'),
    ('flag-clock', 'flag-clock.json', 38, 'conditional'),
]
REPLAYS = {'deep-contact': 'verify-deep-001', 'bonus-forward': 'verify-bonus-001',
           'base-clip-243': 'verify-clip243-001'}

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def readrows(p):
    with p.open() as f:
        return list(csv.DictReader(f))

def writecsv(p, fields, rows):
    with p.open('w') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def main():
    summaries = []
    trials = []
    states = {}
    for name, config_name, expected, budget in FAMILIES:
        run = LOCAL / (name + '-001')
        obs = LOCAL / (name + '-observed-001')
        manifest = json.loads((run / 'run.json').read_text())
        observation = json.loads((obs / 'observation.json').read_text())
        config = json.loads((HERE / config_name).read_text())
        assert manifest['status'] == observation['status'] == 'complete'
        assert manifest['hashes_sha256']['config'] == sha(HERE / config_name)
        assert manifest['config'] == config and len(config['trials']) == expected
        assert observation['source_run_sha256'] == sha(run / 'run.json')
        for file, digest in observation['outputs_sha256'].items():
            assert sha(obs / file) == digest
        results = {r['trial_id']: r for r in readrows(run / 'results.csv')}
        checkpoints = {}
        for r in readrows(obs / 'checkpoints.csv'):
            checkpoints.setdefault(r['trial_id'], []).append(r)
        states[run.name] = checkpoints
        target_histogram = Counter()
        movie_hashes = []
        for t in config['trials']:
            row = results[t['id']]
            target = row['target_frame'] or 'not_by_horizon'
            target_histogram[target] += 1
            movie = run / row['candidate_path']
            digest = sha(movie)
            movie_hashes.append(digest)
            phase = checkpoints[t['id']]
            first4 = next((r for r in phase if name != 'bonus' and r['world'] == '7' and r['level'] == '2' and r['engine'] == '4'), None)
            first5 = next((r for r in phase if name != 'bonus' and r['world'] == '7' and r['level'] == '2' and r['engine'] == '5'), None)
            contact = first4 or first5
            trials.append(dict(family=name, trial_id=t['id'], target_frame=row['target_frame'],
                               target_frames_earlier=row['target_frames_earlier'],
                               first_engine4=first4['frame'] if first4 else '',
                               first_engine5=first5['frame'] if first5 else '',
                               contact_y=contact['y'] if contact else '',
                               contact_clock=''.join(contact[k] for k in ('clock0','clock1','clock2')) if contact else '',
                               movie_sha256=digest))
        summaries.append(dict(family=name, budget=budget, entries=expected,
                              distinct_movies=len(set(movie_hashes)), branch=config['branch_frame'], end=config['end_frame'],
                              target_histogram=dict(target_histogram), source_commit=manifest['source']['commit'],
                              hashes=dict(config=sha(HERE / config_name), run=sha(run / 'run.json'),
                                          results=sha(run / 'results.csv'), observation=sha(obs / 'observation.json'),
                                          checkpoints=sha(obs / 'checkpoints.csv'))))
    selections = json.loads((HERE / 'selected.json').read_text())
    comparisons = []
    evidence = []
    hook_evidence = []
    rename = {'x_page':'xpage', 'x_sub':'xsub', 'y_high':'yhigh', 'y_speed':'yspeed'}
    for name, selected in selections.items():
        movie = HERE / 'candidates' / (name + '.fm2')
        assert sha(movie) == selected['sha256']
        source = LOCAL / selected['run'] / 'candidates' / (selected['trial'] + '.fm2')
        assert movie.read_bytes() == source.read_bytes()
        native = {int(r['frame']): r for r in states[selected['run']][selected['trial']]}
        verification = LOCAL / REPLAYS[name]
        manifest = json.loads((verification / 'validation.json').read_text())
        assert manifest['status'] == 'complete' and manifest['original_start']
        assert manifest['hashes']['movie'] == selected['sha256']
        for file, digest in manifest['output_sha256'].items():
            assert sha(verification / file) == digest
        verified = readrows(verification / 'trace.csv')
        common = set()
        for r in verified:
            n = native[int(r['frame'])]
            for key, value in r.items():
                other = rename.get(key, key)
                if other in n:
                    common.add(key)
                    assert value == n[other], (name, r['frame'], key, value, n[other])
        comparisons.append(dict(candidate=name, frames=len(verified), shared_fields=sorted(common),
                                equality=True, verification_sha256=sha(verification / 'validation.json'),
                                trace_sha256=sha(verification / 'trace.csv'), hooks_sha256=sha(verification / 'hooks.csv')))
        for row in readrows(verification / 'hooks.csv'):
            frame = int(row['frame'])
            if ((name == 'deep-contact' and frame in (14489,14492,14493)) or
                (name == 'base-clip-243' and frame in (14489,14492,14493,14495,14643)) or
                (name == 'bonus-forward' and 688 <= frame <= 706)) and row['site'] in (
                    'foot_check','ground_land','impede','friction','flag_contact','flag_finish','timer_fireworks'):
                hook_evidence.append(dict(candidate=name, **row))
        previous = None
        for frame, row in native.items():
            if frame < selected['first'] or frame > selected['last']:
                continue
            event = tuple(row[k] for k in ('world','level','mode','task','engine','star_task','fireworks','clock0','clock1','clock2'))
            if frame <= selected['first'] + 45 or event != previous or frame == selected['last']:
                fields = ['frame','world','level','mode','task','engine','xpage','x','xsub','speed','force','y','yhigh','yspeed','state','facing','moving','collision','side_timer','clock0','clock1','clock2','clock_timer','interval','star_task','fireworks','flag_y','saved_pad']
                evidence.append(dict(candidate=name, **{k:row[k] for k in fields}))
            previous = event
    writecsv(HERE / 'trial-outcomes.csv', list(trials[0]), trials)
    writecsv(HERE / 'evidence.csv', list(evidence[0]), evidence)
    writecsv(HERE / 'instruction-evidence.csv', list(hook_evidence[0]), hook_evidence)
    report = dict(status='complete',
                  distinct_movies_across_families=len({t['movie_sha256'] for t in trials}),
                  baseline_input_entries=sum(t['movie_sha256'] == '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b' for t in trials),
                  source_sha256=sha(ROOT / 'external/smb1-disassembly/src/prg.asm'),
                  toolchain_sha256=sha(ROOT / 'toolchain.json'), explicit_entries=sum(f['entries'] for f in summaries),
                  initial_entries=sum(f['entries'] for f in summaries if f['budget']=='initial'),
                  conditional_entries=sum(f['entries'] for f in summaries if f['budget']=='conditional'),
                  families=summaries, selected_verification=comparisons,
                  note='Native complete-state branch restores and full baseline trace/RAM repeat passed; FCEUX original-start cross-core comparisons are selected witnesses only. No full-run gain or record promotion.',
                  artifacts_sha256={p.name:sha(p) for p in [HERE/'trial-outcomes.csv', HERE/'evidence.csv', HERE/'instruction-evidence.csv', HERE/'selected.json']})
    (HERE / 'findings.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k:report[k] for k in ('explicit_entries','initial_entries','conditional_entries')}))

if __name__ == '__main__':
    main()
