#!/usr/bin/env python3
"""Offline retained-state inventory only; no emulator or new input generation."""
import csv
import sys
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
TRACE = ROOT / 'local/experiments/E025/fresh-r000-001/trace.csv'
INPUTS = [
    'external/smb1-disassembly/src/prg.asm',
    'external/smb1-disassembly/src/ram.asm',
    'external/smb1-disassembly/src/levels/enemies.asm',
    'external/smb1-disassembly/src/levels/objects.asm',
    'local/experiments/E025/fresh-r000-001/trace.csv',
    'local/experiments/E025/fresh-r000-001/columns.csv',
    'local/experiments/E017/physics-camera-nine-001/trace.csv',
    'experiments/E033-position-geometry-audit/README.md',
    'experiments/E042-top-clip-force-phase/README.md',
]


def write_csv(name, rows):
    with (OUT / name).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    rows = []
    events = []
    prior = {}
    keyframes = {6584, 6856, 6932, 6966, 6974, 6982, 7002, 7003,
                 7038, 7039, 7041, 7054, 7088, 7092, 7094, 7109,
                 7140, 7152, 7153, 7154, 7172, 7222}
    with TRACE.open() as f:
        for a in csv.DictReader(f):
            frame = int(a['frame'])
            if not 6584 <= frame <= 7238:
                continue
            camera = int(a['camera_page']) * 256 + int(a['camera_x'])
            x = int(a['x_page']) * 256 + int(a['x']) + int(a['x_sub']) / 256
            for slot in range(6):
                flag = int(a[f'enemy_flag{slot}'])
                eid = int(a[f'enemy_id{slot}'])
                item = dict(frame=frame, player_x=x, camera=camera,
                            enemy_offset=int(a['enemy_offset']), slot=slot,
                            flag=flag, enemy_id=eid,
                            x=int(a[f'enemy_page{slot}']) * 256 + int(a[f'enemy_x{slot}']),
                            y=int(a[f'enemy_y{slot}']),
                            state=int(a[f'enemy_state{slot}']),
                            raw_speed=int(a[f'enemy_speed{slot}']),
                            direction=int(a[f'enemy_dir{slot}']))
                signature = (bool(flag), eid if flag else None)
                if slot in prior and signature != prior[slot]:
                    events.append(item)
                prior[slot] = signature
                if frame in keyframes:
                    rows.append(item)
    assert len(rows) == len(keyframes) * 6
    assert any(a['frame'] == 7003 and a['slot'] == 0 and a['enemy_id'] == 13 and a['flag'] for a in events)
    assert any(a['frame'] == 7039 and a['slot'] == 1 and a['enemy_id'] == 47 and a['flag'] for a in events)
    assert any(a['frame'] == 7153 and a['slot'] == 0 and not a['flag'] for a in events)
    write_csv('selected-slots.csv', rows)
    write_csv('slot-events.csv', events)
    approach = []
    p = ROOT / INPUTS[6]
    with p.open() as f:
        for a in csv.DictReader(f):
            if 7020 <= int(a['frame']) <= 7031:
                approach.append({k: a[k] for k in ('frame', 'x_page', 'x', 'x_sub', 'y', 'y_speed', 'state', 'x_speed', 'camera_page', 'camera_x', 'saved_pad')})
    assert len(approach) == 12
    write_csv('e017-vine-approach.csv', approach)
    outputs = ['selected-slots.csv', 'slot-events.csv', 'e017-vine-approach.csv']
    report = dict(new_histories=0, emulator_runs=0, source='retained R000/E017 observations and verified source',
                  pins={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in INPUTS},
                  selected_slot_rows=len(rows), slot_transition_events=len(events), e017_approach_rows=len(approach),
                  outputs={p: hashlib.sha256((OUT / p).read_bytes()).hexdigest() for p in outputs},
                  inference='No input-reachable six-slot setup is established. The orphan-vine lifetime is source-supported only; spawn ordering can displace a needed Buzzy.')
    (OUT / 'facts.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('new_histories', 'emulator_runs', 'selected_slot_rows', 'slot_transition_events', 'e017_approach_rows')}))


if __name__ == '__main__':
    main()
