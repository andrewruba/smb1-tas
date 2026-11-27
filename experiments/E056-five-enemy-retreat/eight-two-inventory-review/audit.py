#!/usr/bin/env python3
"""Offline inventory extraction; reads retained evidence and never emulates."""
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'toolchain.json').is_file())
OUT = Path(__file__).resolve().parent
PATHS = [
    'external/smb1-disassembly/src/prg.asm',
    'external/smb1-disassembly/src/levels/enemies.asm',
    'external/smb1-disassembly/src/levels/objects.asm',
    'local/experiments/E025/fresh-r000-001/trace.csv',
    'local/experiments/E025/fresh-r000-001/columns.csv',
    'local/experiments/E016/fceux-upstream-tie-001/trace.csv',
    'experiments/E051-castle-star-slot-overwrite/slot-pressure-review/README.md',
    'experiments/E051-castle-star-slot-overwrite/slot-pressure-review/facts.json',
    'experiments/E051-castle-star-slot-overwrite/slot-pressure-review/slot3-route.csv',
    'experiments/E051-castle-star-slot-overwrite/nofp-payoff-review/README.md',
    'experiments/E050-eight-two-screen-edge/README.md',
    'experiments/E015-bill-route-rebuild/shell/README.md',
]

def rows(path):
    with (ROOT / path).open() as stream:
        yield from csv.DictReader(stream)

def data(path, label):
    text = (ROOT / path).read_text().split(label + ':', 1)[1].split('\n;', 1)[0]
    return [int(x, 16) for x in re.findall(r'\$([0-9a-fA-F]{2})', text)]

pins = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in PATHS}
prior = json.loads((ROOT / PATHS[7]).read_text())['input_sha256']
for path in PATHS[:6]:
    assert pins[path] == prior[path], path

# Decode encoded coordinates, not actual spawned/moved positions. Enemy row E
# is a three-byte area destination; row F is page control.
enemies = data(PATHS[1], 'E_GroundArea19')
inventory, i, page = [], 0, 0
while enemies[i] != 255:
    a, b = enemies[i:i+2]
    row = a & 15
    if b & 128:
        page += 1
    if row == 15 and not b & 128:
        page = b & 63
    elif row != 14:
        inventory.append(dict(offset=i, encoded_x=page*256+(a & 240),
                              row=row, id=b & 63))
    i += 3 if row == 14 else 2
assert inventory[-4:] == [
    {'offset': 35, 'encoded_x': 2800, 'row': 9, 'id': 14},
    {'offset': 37, 'encoded_x': 2944, 'row': 8, 'id': 6},
    {'offset': 39, 'encoded_x': 2976, 'row': 6, 'id': 6},
    {'offset': 41, 'encoded_x': 3024, 'row': 11, 'id': 2},
][-3:] + [{'offset': 43, 'encoded_x': 3248, 'row': 6, 'id': 14}]

objects = data(PATHS[2], 'L_GroundArea19')
special, page = [], 0
for i in range(2, len(objects)-1, 2):
    a, b = objects[i:i+2]
    row = a & 15
    if b & 128:
        page += 1
    if row == 13 and not b & 64:
        if not b & 128:
            page = b & 31
        continue
    if row == 13:
        special.append(dict(offset=i, encoded_x=page*256+(a & 240), code=b & 127))
frenzy = [x for x in special if 0x48 <= x['code'] <= 0x4a]
assert frenzy == [{'offset': 40, 'encoded_x': 992, 'code': 74}]

lakitu = []
for row in rows(PATHS[3]):
    frame = int(row['frame'])
    if not 10900 <= frame <= 11400:
        continue
    if row['enemy_flag1'] == '1' and row['enemy_id1'] == '17':
        lakitu.append(dict(frame=frame, x=256*int(row['enemy_page1'])+int(row['enemy_x1']),
                           y=int(row['enemy_y1']), state=int(row['enemy_state1']),
                           camera=256*int(row['camera_page'])+int(row['camera_x'])))
lakitu_summary = dict(first=lakitu[0], last=lakitu[-1],
                       first_defeated=next(r for r in lakitu if r['state'] == 32))
assert [lakitu_summary[k]['frame'] for k in ['first', 'first_defeated', 'last']] == [11035, 11191, 11265]

buzzy = []
for row in rows(PATHS[5]):
    if row['frame'] in ['12270', '12271']:
        buzzy.append(dict(frame=int(row['frame']), camera=256*int(row['camera_page'])+int(row['camera_x']),
                          flag=int(row['flag4']), id=int(row['id4']), state=int(row['state4']),
                          x=256*int(row['page4'])+int(row['x4']), y=int(row['y4'])))
assert [(r['camera'], r['flag'], r['x'], r['y']) for r in buzzy] == [(3103, 1, 3030, 184), (3105, 0, 3030, 184)]
terrain = [r for r in rows(PATHS[4]) if r['visit'] == '12' and r['world_column'] == '191']
assert terrain
tiles = bytes.fromhex(terrain[0]['tiles_hex'])
assert list(tiles[8:12]) == [0x64, 0x65, 0x64, 0x54]

facts = dict(
    new_histories=0, new_emulator_runs=0, input_sha256=pins,
    status='Previously covered formation; no new pilot justified.',
    enemy_records=inventory, row13_area_records=special, area_frenzy_records=frenzy,
    r000_lakitu=lakitu_summary, retained_e016_buzzy=buzzy,
    barrier=dict(x=3056, tiles_at_y160_176_192_208=list(tiles[8:12]),
                 minimum_buzzy_x_at_star_camera3200=3127),
    formation=dict(cannon_slots=[0, 1, 2], last_paratroopa_slot=3,
                   required_fifth_occupant='Unestablished; Buzzy/grounded Goombas blocked before X3127.'),
    conditional_payoff=dict(ideal_contact=12427, clock=340, task4_lower_bound=12824,
                            required_task4=12828, optimistic_margin=4,
                            latest_clean_contact=12431),
    scope='Retained routes and source inventory only. No universal bound on arbitrary changed early input histories.'
)
import argparse
p = argparse.ArgumentParser(); p.add_argument('--write', action='store_true'); args = p.parse_args()
rendered = json.dumps(facts, indent=2) + '\n'
if args.write: (OUT / 'facts.json').write_text(rendered)
else: assert (OUT / 'facts.json').read_text() == rendered
print(json.dumps(dict(pins=len(pins), enemy_records=len(inventory),
                      area_frenzy_records=len(frenzy), buzzy_clear=12271,
                      new_histories=0, emulator_runs=0)))
