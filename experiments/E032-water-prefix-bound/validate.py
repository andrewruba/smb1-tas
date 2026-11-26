#!/usr/bin/env python3
"""Check E032's byte model against completed real controller histories."""
import argparse
import collections
import csv
import importlib.util
import json
import re
from pathlib import Path

import model

HERE, ROOT = model.HERE, model.ROOT


def reverse(value):
    return int(f'{value:08b}'[::-1], 2)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run', type=Path, required=True)
    p.add_argument('--observed', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    manifest = json.loads((a.run/'run.json').read_text())
    obs = json.loads((a.observed/'observation.json').read_text())
    assert manifest['status'] == obs['status'] == 'complete'
    assert obs['source_run_sha256'] == model.sha(a.run/'run.json')
    assert model.sha(HERE/'observe.py') == obs['driver_sha256']
    assert model.sha(HERE/'observe.lua') == obs['worker_sha256']
    for name, digest in obs['outputs_sha256'].items():
        assert model.sha(a.observed/name) == digest
    watched = {name:int(addr,16) for name,addr in re.findall(
        r"\{'([^']+)',(0x[0-9a-f]+)\}", (HERE/'observe.lua').read_text())}
    branch = bytes.fromhex((a.observed/'branch-ram.hex').read_text().strip())
    initial = {k:branch[addr] for k,addr in watched.items()}
    spec = importlib.util.spec_from_file_location('h', ROOT/'scripts/try_inputs.py')
    h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
    rows = collections.defaultdict(list)
    with (a.observed/'checkpoints.csv').open() as f:
        for row in csv.DictReader(f):
            name = row.pop('trial_id')
            rows[name].append({k:int(v) for k,v in row.items()})
    assert rows['inherited-noop'] == rows['baseline']
    summaries, failures, coverage = [], [], collections.Counter()
    for name, observations in rows.items():
        movie = ROOT/'movies/reference/happylee-smb-warps-1715M.fm2' if name == 'baseline' else a.run/'candidates'/(name+'.fm2')
        _, _, _, inputs = h.read_movie(movie)
        previous, compared, excluded = initial, 0, 0
        for row in observations:
            frame = row['frame']
            if frame > model.LAST: break
            raw = reverse(inputs[frame-1][1])
            # The model intentionally receives the observed jump acceptance;
            # vertical physics is outside its domain. JumpSwimTimer is freshly
            # set to 32 only on InitJS, which precedes horizontal physics.
            fresh = bool(raw & 128 and not previous['previous_ab'] & 128)
            jumped = fresh and row['swim_timer'] == 32
            ground = previous['state'] == 0 and not jumped
            eligible = (previous['engine'] == row['engine'] == 8 and
                previous['mode'] == row['mode'] == 1 and previous['task'] == row['task'] == 3 and
                previous['state'] in (0,1) and previous['area_type'] == row['area_type'] == 0 and
                previous['yhigh'] == row['yhigh'] == 1 and previous['y'] < 208 and
                previous['collision'] == row['collision'] == 255 and
                previous['side_timer'] == row['side_timer'] == 0 and
                row['xpage']*256+row['x'] > row['camera_page']*256+row['camera_x']+1)
            if eligible:
                key = tuple(previous[k] for k in model.FIELDS)
                nxt, delta, detail = model.step(key,raw,previous['state']==0,ground)
                expected = dict(zip(model.FIELDS,nxt),**detail)
                oldx = (previous['xpage']*256+previous['x'])*256+previous['xsub']
                newx = (row['xpage']*256+row['x'])*256+row['xsub']
                disagreements = {k:[v,row[k]] for k,v in expected.items() if v != row[k]}
                if oldx+delta != newx: disagreements['position_ticks']=[oldx+delta,newx]
                if disagreements: failures.append(dict(trial=name,frame=frame,mismatches=disagreements))
                compared += 1
                coverage['ground' if ground else 'swimming'] += 1
                if model.signed(previous['speed']) < 0: coverage['negative_speed'] += 1
                if previous['state']==0 and raw&4 and raw&3: coverage['down_filter'] += 1
                if not (raw&3): coverage['neutral_direction'] += 1
                if raw&127 and raw&3 != previous['moving'] and previous['abs_speed']<11: coverage['low_speed_skid'] += 1
            else: excluded += 1
            previous = row
        summaries.append(dict(trial_id=name,compared=compared,excluded=excluded,movie_sha256=model.sha(movie)))
    report = dict(status='passed' if not failures else 'failed',model_sha256=model.sha(HERE/'model.py'),
        validator_sha256=model.sha(Path(__file__)),run_sha256=model.sha(a.run/'run.json'),
        observed_sha256=model.sha(a.observed/'observation.json'),
        fields=[*model.FIELDS,'friction_hi','friction_lo','max_left','max_right','position_ticks'],
        branch_ram_sha256=model.sha(a.observed/'branch-ram.hex'),coverage=dict(coverage),
        comparisons=summaries,failures=failures,
        scope='Per-frame horizontal update from real pre-frame state and observed jump acceptance; collision/left-clamp frames excluded explicitly. No vertical model claim.')
    a.out.parent.mkdir(parents=True,exist_ok=True)
    assert not a.out.exists()
    a.out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['status','coverage','failures']}))
    assert not failures


if __name__ == '__main__': main()
