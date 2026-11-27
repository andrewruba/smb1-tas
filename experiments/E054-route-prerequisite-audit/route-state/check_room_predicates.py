#!/usr/bin/env python3
"""Rescore existing CSV/RAM artifacts only; no emulator imports or launches."""
import collections
import sys
import csv
import sys
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
inputs = set()

def rows(name):
    inputs.add(name)
    with (ROOT/name).open() as stream:
        yield from csv.DictReader(stream)

def sha(name):
    return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()

COMMON = dict(world=7, level=3, mode=1, task=3, engine=8)

def compare(name, broad, destination):
    by_trial = {}
    mismatch_count = 0
    first_mismatch = None
    row_count = 0
    for row in rows(name):
        row_count += 1
        trial = row.get('trial_id', 'baseline')
        item = by_trial.setdefault(trial, {'first_without_destination':None,
                                          'first_original_predicate':None})
        if not all(int(row[k]) == v for k,v in {**COMMON, **broad}.items()):
            continue
        frame = int(row['frame'])
        if item['first_without_destination'] is None:
            item['first_without_destination'] = frame
        if all(int(row[k]) == v for k,v in destination.items()):
            if item['first_original_predicate'] is None:
                item['first_original_predicate'] = frame
        else:
            mismatch_count += 1
            if first_mismatch is None:
                first_mismatch = dict(trial=trial, frame=frame,
                    destination={k:int(row[k]) for k in destination})
    changes = {n:r for n,r in by_trial.items()
               if r['first_without_destination'] != r['first_original_predicate']}
    assert not changes, changes
    counts = collections.Counter((r['first_without_destination'],r['first_original_predicate'])
                                 for r in by_trial.values())
    return dict(path=name, rows=row_count, histories=len(by_trial),
        first_hit_distribution=[dict(without=a, original=b, count=n) for (a,b),n in counts.items()],
        changed_first_hits=changes, later_destination_mismatch_rows=mismatch_count,
        first_later_mismatch=first_mismatch, by_trial=by_trial)

checks = {}
for case in ['baseline-a','baseline-b','trim-neutral','pad-neutral','remove-final-jump']:
    checks['E001/'+case] = compare(
        f'local/experiments/E001/calibration-001/{case}/trace.csv',
        dict(area_type=0),dict(area_pointer=2,entrance_page=0))
checks['E034'] = compare('local/experiments/E034/observed-001/checkpoints.csv',
    dict(area_type=3,xpage=7), dict(pointer=229,entrance=7))
checks['E032'] = compare('local/experiments/E032/validation-observed-001/checkpoints.csv',
    dict(area_type=3,xpage=16),dict(pointer=229,entrance=1))

continuations = {}
for eid, folder, experiment in [
    ('E038','approach-001','E038-raised-pipe-input-beam'),
    ('E039','joint-001','E039-turnback-input-beam')]:
    plan_path = f'experiments/{experiment}/plan.json'; inputs.add(plan_path)
    plan = json.loads((ROOT/plan_path).read_text())
    predicate = {int(a,16):v for a,v in plan['room_predicate'].items()}
    controls_path = f'local/experiments/{eid}/{folder}/controls.csv'
    control_rows = list(rows(controls_path))
    baseline_memory = bytes.fromhex(control_rows[0]['terminal_ram_hex'])
    path = f'local/experiments/{eid}/{folder}/continuations.csv'
    result = []
    for row in rows(path):
        memory = bytes.fromhex(row['terminal_ram_hex'])
        entry, ready = int(row['entry_frame']),int(row['room_ready'])
        assert len(memory) == 2048 and ready-entry == 170
        assert memory[0xe7:0xeb] == baseline_memory[0xe7:0xeb]
        result.append(dict(entry_id=int(row['entry_id']),entry_frame=entry,
            original_ready=ready,ready_minus_entry=ready-entry,
            terminal_engine=memory[14],terminal_type=memory[0x74e],
            terminal_pointer=memory[0x750],terminal_entrance=memory[0x751],
            terminal_xpage=memory[0x6d],
            loaded_area_data=memory[0xe7]+256*memory[0xe8],
            loaded_enemy_data=memory[0xe9]+256*memory[0xea],
            terminal_matches_original=all(memory[a]==v for a,v in predicate.items())))
    assert len(result) == 64
    continuations[eid] = dict(path=path, count=len(result),
        ready_distribution=dict(collections.Counter(r['original_ready'] for r in result)),
        all_ready_minus_entry=170,
        loaded_area_data_values=sorted({r['loaded_area_data'] for r in result}),
        loaded_enemy_data_values=sorted({r['loaded_enemy_data'] for r in result}),
        scope='Saved terminals and already-scored milestones; no full per-frame continuation traces.',
        rows=result)

initializations = []
for row in rows('local/experiments/E025/fresh-r000-001/events.csv'):
    if row['site']=='initialize_area' and 14 <= int(row['visit']) <= 18:
        initializations.append({k:int(row[k]) for k in
            ['frame','visit','area_pointer','entrance','engine','camera_page','camera_x']})

for path in ['scripts/measure_timing.py','scripts/measure_timing.lua',
    'experiments/E001-timing-calibration/calibration.json',
    'experiments/E032-water-prefix-bound/catalog.py',
    'experiments/E034-first-room-departure/generate.py',
    'experiments/E038-raised-pipe-input-beam/search.lua',
    'experiments/E039-turnback-input-beam/search.lua',
    'external/smb1-disassembly/src/prg.asm','external/smb1-disassembly/src/ram.asm']:
    inputs.add(path)
result = dict(scope='Offline audit only. No new controller histories or timing gain.',
    sha256={p:sha(p) for p in sorted(inputs)}, first_hit_checks=checks,
    selected_continuation_checks=continuations, baseline_initializations=initializations)
(OUT/'room-predicate-facts.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(pinned_inputs=len(inputs),
    full_trace_histories=sum(c['histories'] for c in checks.values()),
    full_trace_rows=sum(c['rows'] for c in checks.values()),
    changed_first_hits=0,selected_continuations=128,
    all_selected_ready_minus_entry=170),indent=2))
