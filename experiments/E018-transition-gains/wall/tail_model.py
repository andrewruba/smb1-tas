#!/usr/bin/env python3
"""Validate and enumerate finite final ground tails from measured E018 prefixes."""
import argparse
import csv
import hashlib
import importlib.util
import itertools
import json
import sys
from pathlib import Path
from common import ROOT, sha
PRIOR = ROOT / 'experiments/E017-acceleration-physics/wall'
sys.path.insert(0, str(PRIOR))
spec = importlib.util.spec_from_file_location('e017_ground_model', PRIOR / 'ground_model.py')
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)
LOCAL = ROOT / 'local/experiments/E018'
MASKS = ['........','R.......','RL......','......B.','R.....B.','RL....B.']
FIXED = ['RL......','R.....B.','R.....B.','R.....B.','..D.....']

def domain(row):
    return all(int(row[k]) == value for k, value in [('state',0),('y',64),('collision',255),('engine',8)])
def write_csv(path, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        w.writeheader(); w.writerows(rows)

def run(out):
    out.mkdir(exist_ok=False, parents=True)
    prior_report = json.loads((PRIOR / 'evidence/model-report.json').read_text())
    assert sha(PRIOR / 'ground_model.py') == prior_report['model_sha256']
    sources = {}; states = {}; members = []; total = 0; eligible = 0; compared = 0
    for part in range(1, 6):
        name = f'wall-early-ground-{part:03}'
        run_dir = LOCAL / name
        meta = json.loads((run_dir / 'run.json').read_text())
        path = LOCAL / (name + '-observed') / 'checkpoints.csv'
        sources[str(path.relative_to(ROOT))] = sha(path)
        traces = {}
        for row in csv.DictReader(path.open()):
            if row['trial_id'].startswith('early-') and 16178 <= int(row['frame']) <= 16183:
                traces.setdefault(row['trial_id'], {})[int(row['frame'])] = row
        for tid, trace in traces.items():
            total += 1
            if not all(domain(trace[f]) for f in range(16178,16184)):
                continue
            state = model.fromrow(trace[16178]); actual_state = state.copy()
            for f, pad in zip(range(16179,16184), FIXED):
                actual_state = model.step(actual_state, pad)
                expected = model.fromrow(trace[f])
                assert actual_state == expected, (name,tid,f,actual_state,expected)
                compared += 1
            eligible += 1
            key = tuple(state[k] for k in model.FIELDS)
            if key not in states:
                states[key] = dict(id=f's{len(states):04}', state=state,
                    run=name, trial_id=tid, movie_sha256=meta['candidate_sha256'][tid+'.fm2'])
            members.append(dict(seed_id=states[key]['id'], run=name, trial_id=tid,
                movie_sha256=meta['candidate_sha256'][tid+'.fm2']))
    assert total == 4096 and compared == eligible * 5
    expected_cases = len(states) * 1296
    print(f'Validated {compared} frames from {eligible}/{total} eligible prefixes; {len(states)} model states, {expected_cases} finite cases.', flush=True)
    ranking = []; leaders = []; cases = 0
    for seed in states.values():
        best = None; exceeding = 0; seen_leaders = set()
        for codes in itertools.product(range(6),repeat=4):
            state = seed['state']
            for pad in [MASKS[c] for c in codes] + ['..D.....']:
                state = model.step(state,pad)
            cases += 1
            if best is None or state['x256'] > best[0]:
                best = (state['x256'],codes,state)
            if state['x256'] > 2435.9375 * 256:
                exceeding += 1
                key = tuple(state[k] for k in model.FIELDS)
                if key not in seen_leaders:
                    seen_leaders.add(key)
                    leaders.append(dict(seed_id=seed['id'],run=seed['run'],trial_id=seed['trial_id'],prefix_movie_sha256=seed['movie_sha256'],codes='-'.join(map(str,codes)),**state))
        ranking.append(dict(seed_id=seed['id'],run=seed['run'],trial_id=seed['trial_id'],prefix_movie_sha256=seed['movie_sha256'],best_x=best[0]/256,best_codes='-'.join(map(str,best[1])),paths_above_previous_near=exceeding,**{f'start_{k}':v for k,v in seed['state'].items()}))
    assert cases == expected_cases and cases <= 5308416
    write_csv(out/'ranking.csv',ranking);write_csv(out/'seed-members.csv',members)
    if leaders:write_csv(out/'predicted-leaders.csv',leaders)
    report = dict(status='validated',observed_prefixes=total,eligible_prefixes=eligible,
        excluded_nonflat_prefixes=total-eligible,compared_frames=compared,
        distinct_model_states=len(states),model_cases=cases,
        best_predicted_x=max(r['best_x'] for r in ranking),
        predicted_distinct_endstate_leaders=len(leaders),
        predicted_paths_above_previous_near=sum(r['paths_above_previous_near'] for r in ranking),
        executed_emulator_entries=0,shared_reserve_used=0,
        source_hashes_sha256=sources,prior_model_sha256=sha(PRIOR/'ground_model.py'),
        driver_sha256=sha(Path(__file__)),
        outputs_sha256={p.name:sha(p) for p in out.glob('*.csv')},
        note='Only fixed-tail flat-ground states were eligible. Model-state merging does not establish full game-state equivalence; all real-prefix members are preserved. Other tails may encounter unmodeled collisions; predicted gains require actual room verification. No new emulator trials were executed.')
    (out/'model-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    run(p.parse_args().out)
