#!/usr/bin/env python3
"""Offline final-room source/retained-trace audit. No emulator or input writes."""
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'toolchain.json').is_file())
OUT = Path(__file__).resolve().parent
PATHS = [
    'external/smb1-disassembly/src/prg.asm',
    'external/smb1-disassembly/src/ram.asm',
    'external/smb1-disassembly/src/levels/enemies.asm',
    'external/smb1-disassembly/src/levels/objects.asm',
    'local/experiments/E025/fresh-r000-001/trace.csv',
    'local/experiments/E025/fresh-r000-001/columns.csv',
    'experiments/E035-grounded-final-startup/README.md',
    'experiments/E033-position-geometry-audit/README.md',
    'experiments/E053-powered-route-prerequisites/RESULTS.md',
    'experiments/E054-route-prerequisite-audit/RESULTS.md',
    'experiments/E055-alternate-contact-routes/RESULTS.md',
    'experiments/E056-five-enemy-retreat/RESULTS.md',
    'docs/NEXT_RESEARCH.md',
]

def rows(path):
    with (ROOT / path).open() as stream:
        yield from csv.DictReader(stream)

def data(path, label):
    section = (ROOT / path).read_text().split(label + ':', 1)[1].split('\n;', 1)[0]
    return [int(x, 16) for x in re.findall(r'\$([0-9a-fA-F]{2})', section)]

pins = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in PATHS}
assert pins[PATHS[0]] == '01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137'
assert pins[PATHS[4]] == '558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c'
assert pins[PATHS[5]] == '4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477'

# Enemy explicit page controls retain their page-selection latch for the next
# record; this matters for the destination at4336 after page16's control.
raw = data(PATHS[2], 'E_CastleArea6')
enemy_records, offset, page, selected = [], 0, 0, False
while raw[offset] != 255:
    a, b = raw[offset:offset+2]
    row = a & 15
    if b & 128 and not selected:
        page += 1
        selected = True
    if row == 15 and not selected:
        page, selected = b & 63, True
        offset += 2
        continue
    x = page*256+(a & 240)
    if x >= 4096:
        item = dict(offset=offset, encoded_x=x, row=row, id=b & 63)
        if row == 14:
            item['third'] = raw[offset+2]
        enemy_records.append(item)
    offset += 3 if row == 14 else 2
    selected = False
assert [(r['encoded_x'], r['row'], r['id']) for r in enemy_records] == [
    (4336, 14, 37), (4368, 11, 5), (4464, 11, 12),
    (4688, 11, 21), (4720, 8, 45), (5008, 0, 53)]

raw = data(PATHS[3], 'L_CastleArea6')
area_records, frenzy_records, page = [], [], 0
for offset in range(2, len(raw)-1, 2):
    a, b = raw[offset:offset+2]
    row = a & 15
    if b & 128:
        page += 1
    if row == 13 and not b & 64:
        if not b & 128:
            page = b & 31
        continue
    x = page*256+(a & 240)
    item = dict(offset=offset, encoded_x=x, row=row, raw_second=b)
    if x >= 4096:
        area_records.append(item)
    if row == 13 and 0x48 <= (b & 127) <= 0x4a:
        frenzy_records.append(item)
assert [(r['encoded_x'], r['raw_second'] & 127) for r in frenzy_records] == [(3536, 72), (3744, 74)]
assert all(r['encoded_x'] < 4096 for r in frenzy_records)

trace = {int(r['frame']): r for r in rows(PATHS[4])
         if r['visit'] == '18' and 17589 <= int(r['frame']) <= 17867}
assert all(r['area_type'] == '3' for r in trace.values())
def xpos(r):
    return 256*int(r['x_page'])+int(r['x'])+int(r['x_sub'])/256

motion = list(range(17627, 17868))
assert all(xpos(trace[f])-xpos(trace[f-1]) == 2.5 for f in motion)
assert all(r['enemy_flag5'] == '0' for r in trace.values())
active_ids = sorted({int(r[f'enemy_id{i}']) for r in trace.values()
                     for i in range(6) if int(r[f'enemy_flag{i}'])})
assert active_ids == [5, 12, 13, 21, 45]

selected_rows = []
for frame in [17589, 17626, 17658, 17703, 17725, 17744, 17756, 17757, 17758, 17773, 17866, 17867]:
    r = trace[frame]
    selected_rows.append(dict(frame=frame, mario_x=xpos(r), mario_y=int(r['y']),
        speed=int(r['speed']), engine=int(r['engine']), mode=int(r['mode']),
        camera=256*int(r['camera_page'])+int(r['camera_x']),
        slots=[dict(slot=i, flag=int(r[f'enemy_flag{i}']), id=int(r[f'enemy_id{i}']),
                    state=int(r[f'enemy_state{i}']),
                    x=256*int(r[f'enemy_page{i}'])+int(r[f'enemy_x{i}']),
                    y=int(r[f'enemy_y{i}'])) for i in range(6)]))
before, load, next_frame = trace[17756], trace[17757], trace[17758]
assert [int(before[f'enemy_flag{i}']) for i in range(6)] == [1, 0, 1, 0, 0, 0]
assert (load['enemy_flag1'], load['enemy_id1'], load['enemy_flag3'], load['enemy_id3']) == ('1', '45', '129', '21')
assert (next_frame['enemy_flag3'], next_frame['enemy_id3']) == ('129', '45')
hammer_stomp = next(f for f, r in trace.items()
                    if r['enemy_id4'] == '5' and r['enemy_state4'] == '32')

columns = [r for r in rows(PATHS[5]) if r['visit'] == '18']
tiles = sorted({tile for r in columns for tile in bytes.fromhex(r['tiles_hex'])})
assert tiles == [0, 16, 17, 18, 19, 20, 21, 98, 137, 197]
axes = [r for r in columns if 197 in bytes.fromhex(r['tiles_hex'])]
assert len(axes) == 1 and axes[0]['world_column'] == '301'
assert xpos(trace[17866]) == 4802.5625 and xpos(trace[17867]) == 4805.0625

facts = dict(
    new_histories=0, new_emulator_runs=0, proposed_new_conditions=0,
    input_sha256=pins, final_room_enemy_records=enemy_records,
    final_room_area_records=area_records, earlier_frenzy_records=frenzy_records,
    selected_states=selected_rows, full_cap_steps=len(motion),
    full_cap_after_frames=[17626, 17867], active_enemy_ids=active_ids,
    final_room_observed_rows=len(trace), slot5_always_empty=True,
    hammer_stomp_frame=hammer_stomp, loaded_tiles=tiles, axe_column=axes[0],
    earlier_axe_required_extra_x=1.4375,
    limitations=['Retained trace does not include Enemy_CollisionBits; no actual inherited collision bit is claimed.',
                 'Slot5 invariant concerns normal page16 final-room initialization and the pending Bowser record.',
                 'No global route-optimality claim; altered initialization/new object source lies outside this audit.'])
import argparse
p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');args=p.parse_args()
rendered=json.dumps(facts,indent=2)+'\n'
if args.write: (OUT/'facts.json').write_text(rendered)
else: assert (OUT/'facts.json').read_text()==rendered
print(json.dumps(dict(pins=len(pins), full_cap_steps=len(motion),
                      observed_rows=len(trace), stale_rear_id_frame=17757,
                      proposed_new_conditions=0, emulator_runs=0)))
