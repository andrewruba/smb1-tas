#!/usr/bin/env python3
"""Source/retained-evidence audit only. Does not load a ROM or run an emulator."""
import csv
import sys
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
PATHS = [
    'external/smb1-disassembly/src/prg.asm',
    'external/smb1-disassembly/src/ram.asm',
    'external/smb1-disassembly/src/levels/enemies.asm',
    'external/smb1-disassembly/src/levels/objects.asm',
    'external/smb1-disassembly/src/levels/levels.asm',
    'local/experiments/E025/fresh-r000-001/trace.csv',
    'experiments/E033-position-geometry-audit/entrance-prerequisites.md',
    'experiments/E048-tied-entry-phase/flag-entry-phase-audit.md',
    'experiments/E051-castle-star-slot-overwrite/initial-source-audit/README.md',
    'experiments/E053-powered-route-prerequisites/transition-followup/README.md',
]

def data(path, label):
    text = (ROOT / path).read_text().split(label + ':', 1)[1]
    text = re.split(r'^\w+:', text, maxsplit=1, flags=re.M)[0]
    return [int(x, 16) for line in text.splitlines() if '.db' in line
            for x in re.findall(r'\$([0-9a-fA-F]{2})', line.split(';')[0])]

def records(raw, kind):
    """Decode sequential source page controls, not emulator parser scheduling."""
    offset = 2 if kind == 'area' else 0
    page = 0
    page_select = False
    out = []
    while raw[offset] != (0xfd if kind == 'area' else 0xff):
        a, b = raw[offset:offset+2]
        row = a & 15
        length = 3 if kind == 'enemy' and row == 14 else 2
        increment = bool(b & 128)
        if increment and not page_select:
            page += 1
            page_select = True
        control = ((kind == 'area' and row == 13 and not b & 64)
                   or (kind == 'enemy' and row == 15))
        if control and not page_select:
            page = b & (31 if kind == 'area' else 63)
            page_select = True
        out.append({'offset': offset - (2 if kind == 'area' else 0),
                    'bytes': raw[offset:offset+length], 'page': page,
                    'world_x': page*256 + (a & 240), 'row': row,
                    'page_control': control})
        offset += length
        if kind == 'area' or not control:
            page_select = False
    return out

area = records(data(PATHS[3], 'L_CastleArea6'), 'area')
enemy = records(data(PATHS[2], 'E_CastleArea6'), 'enemy')
water_enemy = records(data(PATHS[2], 'E_WaterArea3'), 'enemy')
destinations = [dict(r, destination=r['bytes'][1], entrance=r['bytes'][2] & 31,
                     world=r['bytes'][2] >> 5)
                for r in enemy if r['row'] == 14]
assert [(r['world_x'], r['destination'], r['entrance']) for r in destinations] == [
    (896, 101, 1), (1328, 229, 7), (2128, 101, 1),
    (2544, 101, 12), (3392, 101, 1), (3648, 2, 0), (4336, 229, 1)]
small = [r for r in area if r['row'] < 12 and not r['bytes'][1] & 112]
assert [(r['world_x'], r['bytes'][1] & 15) for r in small] == [(2400, 2)]
loop_objects = [r for r in area if r['row'] == 13 and r['bytes'][1] & 127 == 75]
frenzy_objects = [r for r in area if r['row'] == 13 and r['bytes'][1] & 127 in (72, 73, 74)]
selected = []
inventory = {}
with (ROOT / PATHS[5]).open() as stream:
    for r in csv.DictReader(stream):
        frame = int(r['frame'])
        if frame in [15740, 15741, 15747, 15917, 16184, 16300, 16354,
                     16437, 16483, 16525, 16549, 16719, 17415, 17467,
                     17589, 17867]:
            keys = ['frame','visit','world','level','mode','task','engine','state',
                    'area_type','area_pointer','entrance','y','y_high',
                    'current_page','current_column','parser_task','enemy_offset']
            item = {k: int(r[k]) for k in keys}
            item['x'] = 256*int(r['x_page'])+int(r['x'])+int(r['x_sub'])/256
            item['camera'] = 256*int(r['camera_page'])+int(r['camera_x'])
            item['enemies'] = [dict(slot=i, id=int(r[f'enemy_id{i}']),
                x=256*int(r[f'enemy_page{i}'])+int(r[f'enemy_x{i}']),
                y=int(r[f'enemy_y{i}'])) for i in range(6) if int(r[f'enemy_flag{i}'])]
            selected.append(item)
        # Exclude pre-initialization rows belonging to the preceding room.
        if 15223 <= frame <= 17867 and int(r['engine']) == 8:
            visit = int(r['visit'])
            stat = inventory.setdefault(visit, {'max_active':0, 'slot5_ids':set(), 'low_ground_rows':0})
            active = [i for i in range(6) if int(r[f'enemy_flag{i}'])]
            stat['max_active'] = max(stat['max_active'], len(active))
            if 5 in active:
                stat['slot5_ids'].add(int(r['enemy_id5']))
            if int(r['state']) == 0 and int(r['y']) >= 207:
                stat['low_ground_rows'] += 1
for stat in inventory.values():
    stat['slot5_ids'] = sorted(stat['slot5_ids'])

result = {'scope': 'source and retained R000 evidence; zero new gameplay',
          'sha256': {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in PATHS},
          'castle_header': data(PATHS[3], 'L_CastleArea6')[:2],
          'castle_destinations': destinations,
          'water_destinations': [r for r in water_enemy if r['row'] == 14],
          'castle_loop_objects': loop_objects, 'castle_frenzy_objects': frenzy_objects,
          'castle_small_objects': small,
          'castle_enemy_records': enemy, 'selected_trace_rows': selected,
          'normal_engine8_inventory': inventory}
(OUT/'facts.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({'pinned_inputs':len(PATHS),'selected_rows':len(selected),
                  'castle_loop_objects':loop_objects,'frenzy_objects':frenzy_objects,
                  'normal_inventory':inventory}, indent=2))
