#!/usr/bin/env python3
"""Check the retained E049 measurements offline; no emulator or input changes."""
import csv
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def player_x(row):
    return int(row['x_page'])*256+int(row['x'])+int(row['x_sub'])/256


def enemy_x(row, slot):
    return int(row['enemy_page'+slot])*256+int(row['enemy_x'+slot])


def main():
    inventory = HERE/'prerequisite-review'
    facts = json.loads((inventory/'facts.json').read_text())
    damage = json.loads((HERE/'damage-source-review/evidence.json').read_text())
    pins = dict(facts['evidence_sha256'])
    for name, digest in damage['paths_sha256'].items():
        assert name not in pins or pins[name] == digest
        pins[name] = digest
    source_review=(HERE/'source-review/shell-flag-prerequisites.md').read_text()
    for name,digest in re.findall(r'\| `([^`]+)` \| `([0-9a-f]{64})` \|',source_review):
        assert name not in pins or pins[name] == digest
        pins[name]=digest
    for name, digest in pins.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name
    trace = {int(r['frame']):r for r in rows(ROOT/'local/experiments/E025/fresh-r000-001/trace.csv')}
    comparisons = 0
    for row in damage['measured_rows']:
        original = trace[int(row['frame'])]
        for key,value in row.items():
            assert original[key] == value, (row['frame'],key)
            comparisons += 1
    first,last = damage['no_active_damaging_enemy_frames']
    for frame in range(first,last+1):
        row = trace[frame]
        assert all(not int(row[f'enemy_flag{s}']) or int(row[f'enemy_id{s}']) in (48,49) for s in range(6))

    lifetimes = rows(inventory/'enemy-inventory.csv')
    for item in lifetimes:
        slot=item['slot']; a=int(item['first_frame']); b=int(item['last_active_frame'])
        history=[trace[f] for f in range(a,b+1)]
        assert all(int(r['enemy_flag'+slot]) and r['enemy_id'+slot] == item['id'] for r in history)
        for tag,row in [('first',history[0]),('last',history[-1])]:
            assert player_x(row) == float(item[tag+'_player_x'])
            assert enemy_x(row,slot) == int(item[tag+'_enemy_x'])
            assert row['enemy_y'+slot] == item[tag+'_enemy_y']
        for field,key in [('directions','enemy_dir'),('states','enemy_state'),('speeds_raw','enemy_speed')]:
            assert {int(r[key+slot]) for r in history} == {int(v) for v in item[field].split(',')}
    transitions = rows(inventory/'late-enemy-transitions.csv')
    for item in transitions:
        original=trace[int(item['frame'])];s=item['slot']
        for field,key in [('flag','enemy_flag'),('id','enemy_id'),('state','enemy_state'),
                          ('direction','enemy_dir'),('enemy_y','enemy_y'),('enemy_speed_raw','enemy_speed')]:
            assert original[key+s] == item[field]
        assert player_x(original) == float(item['player_x'])
        assert enemy_x(original,s) == int(item['enemy_x'])
        assert original['y'] == item['player_y'] and original['state'] == item['player_state']
        assert int(original['camera_page'])*256+int(original['camera_x']) == int(item['camera'])
    columns = {}
    for row in rows(ROOT/'local/experiments/E025/fresh-r000-001/columns.csv'):
        if int(row['visit']) == 11:
            columns.setdefault(int(row['world_column']),row)
    terrain=rows(inventory/'terrain.csv')
    for item in terrain:
        col=int(item['world_column']);original=columns[col]
        assert original['frame'] == item['first_recorded_frame']
        assert col*16 == int(item['x']) and original['tiles_hex'] == item['tiles_hex']
        tiles=bytes.fromhex(item['tiles_hex'])
        assert item['nonzero_y_hex'] == ','.join(f'{32+16*i}:{v:02x}' for i,v in enumerate(tiles) if v)
    assert len(lifetimes) == 22 and len(transitions) == 15 and len(terrain) == 55
    print(f'E049: {len(pins)} source/evidence hashes, {comparisons} damage-state values, '
          '22 enemy spans, 15 transitions and 55 terrain columns match; no emulator started.')


if __name__ == '__main__':
    main()
