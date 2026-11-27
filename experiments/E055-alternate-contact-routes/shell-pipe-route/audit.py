#!/usr/bin/env python3
"""Offline source arithmetic and retained-state audit. No emulator launches."""
import sys
import collections
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
PATHS = [
    'external/smb1-disassembly/src/prg.asm',
    'external/smb1-disassembly/src/ram.asm',
    'external/smb1-disassembly/src/levels/objects.asm',
    'external/smb1-disassembly/src/levels/enemies.asm',
    'local/experiments/E044/observed-001/checkpoints.csv',
    'local/experiments/E046/pilot-001/trace.csv',
    'local/experiments/E025/fresh-r000-001/columns.csv',
    'experiments/E044-upstream-paratroopa/RESULTS.md',
    'experiments/E046-retimed-paratroopa/RESULTS.md',
    'experiments/E038-raised-pipe-input-beam/README.md',
    'local/experiments/E044/fceux-hold5-001/trace.csv',
]

def rows(name):
    with (ROOT / name).open() as stream:
        yield from csv.DictReader(stream)

def step(y, speed, force, dummy, *, floor):
    # EnemyJump checks the floor before MoveJ_EnemyVertically. These narrow
    # calls cover flat Y208 ground, normal jumping-Koopa state and no collision.
    if floor and ((y + 62) & 255) >= 68 and ((speed + 2) & 255) >= 3 and y + 24 >= 208:
        y, speed, force = (y & 240) | 8, 253, 0
    total = dummy + force
    dummy = total & 255
    y = (y + speed + (total >> 8)) & 255
    total = force + 28
    force = total & 255
    speed = (speed + (total >> 8)) & 255
    if 0 <= speed - 3 < 128 and force >= 128:
        speed, force = 3, 0
    return y, speed, force, dummy

by = collections.defaultdict(dict)
for row in rows(PATHS[4]):
    by[row['trial_id']][int(row['frame'])] = row

gravity_pairs = 0
for trial, frames in by.items():
    for frame, before in frames.items():
        if frame + 1 not in frames:
            continue
        after = frames[frame + 1]
        if before['engine'] != '8' or after['engine'] != '8' or before['timer_control'] != '0':
            continue
        for slot in [0, 1]:
            if any(r[f'enemy_flag{slot}'] != '1' or r[f'enemy_id{slot}'] != '14'
                   for r in [before, after]):
                continue
            x = 256 * int(before[f'enemy_page{slot}']) + int(before[f'enemy_x{slot}'])
            if not 2144 <= x <= 2255:
                continue
            fields = ['y', 'yspeed', 'y_fraction', 'y_dummy']
            actual = tuple(int(after[f'enemy_{key}{slot}']) for key in fields)
            predicted = step(*(int(before[f'enemy_{key}{slot}']) for key in fields), floor=True)
            assert predicted == actual, (trial, frame, slot, predicted, actual)
            gravity_pairs += 1
assert gravity_pairs == 845

apex = collections.Counter()
for dummy in range(256):
    values = (184, 253, 0, dummy)
    minimum = 184
    for count in range(40):
        values = step(*values, floor=False)
        minimum = min(minimum, values[0])
        if values[1] < 128:
            break
    apex[minimum] += 1
assert dict(apex) == {141: 168, 142: 88}

selected = []
for trial in ['baseline', 'hold-5', 'hold-6', 'hold-7']:
    for frame in [16069, 16083, 16086, 16099]:
        row = by[trial][frame]
        item = {'trial': trial, 'frame': frame,
                'mario_x': 256*int(row['xpage'])+int(row['x'])+int(row['xsub'])/256,
                'mario_y': int(row['y']), 'speed': int(row['speed']),
                'gravity': int(row['vertical_force'])}
        for slot in [0, 1]:
            for field in ['id', 'state', 'y', 'yspeed', 'speed']:
                item[f'enemy{slot}_{field}'] = int(row[f'enemy_{field}{slot}'])
        selected.append(item)

low_gravity = []
for row in rows(PATHS[5]):
    frame = int(row['frame'])
    if frame not in [16069, 16083, 16099] or row['episode_id'] in ['baseline', 'noop']:
        continue
    b = bytes.fromhex(row['ram_hex'])
    low_gravity.append(dict(episode=row['episode_id'], frame=frame,
        mario_x=256*b[0x6d]+b[0x86]+b[0x400]/256, mario_y=b[0xce],
        speed=b[0x57], gravity=b[0x709],
        enemy0_id=b[0x16], enemy0_y=b[0xcf], enemy1_id=b[0x17], enemy1_y=b[0xd0],
        mario_bbox=list(b[0x4ac:0x4b0]), enemy1_bbox=list(b[0x4b4:0x4b8]),
        ram_sha256=hashlib.sha256(b).hexdigest()))
assert len(low_gravity) == 6
assert all(r['enemy0_id'] == 0 and r['enemy1_id'] == 14 and r['gravity'] == 40
           for r in low_gravity if r['frame'] == 16069)
assert sorted(r['enemy1_bbox'][1]-r['mario_bbox'][3]
              for r in low_gravity if r['frame'] == 16083) == [13,15]

terrain = [r for r in rows(PATHS[6]) if r['visit'] == '15'
           and int(r['world_column']) in list(range(132, 154))]
tiles = {int(r['world_column']): bytes.fromhex(r['tiles_hex']) for r in terrain}
assert tiles[142][8] == 0x12 and tiles[143][8] == 0x13  # Y160
assert all(tiles[c][i] in [0x14, 0x15] for c in [142,143] for i in range(9,13))
assert tiles[152][4] == 0x10 and tiles[153][4] == 0x11  # Y96
assert tiles[152][7] == 0x62 and tiles[153][7] == 0x62  # Y144 base

# Distinct later-pair route: grant capped progress from the existing16133
# state, then use the already loaded baseline enemy positions before its move.
# This preserves that spawn history; no altered earlier loading is claimed.
late = []
for frame in range(16134, 16184):
    prev = by['baseline'][frame - 1]
    if prev['enemy_flag2'] != '1' or prev['enemy_id2'] != '14':
        continue
    mario_x = 2346.0625 + 2.5*(frame - 16133)
    enemy_x = 256*int(prev['enemy_page2']) + int(prev['enemy_x2'])
    if int(mario_x) + 13 < enemy_x + 2:
        continue
    ey = int(prev['enemy_y2'])
    late.append(dict(frame=frame, optimistic_mario_x=mario_x,
        enemy_x_before_move=enemy_x, enemy_y_before_move=ey,
        earliest_overlap_y=ey+9-32,
        y_at16183_grant_constant_minus4=ey+9-32-4*(16183-frame)))
assert late[0]['frame'] == 16171
assert min(r['y_at16183_grant_constant_minus4'] for r in late) == 107
phase_relaxed_y = 141+9-32-4*(16183-late[0]['frame'])
assert phase_relaxed_y == 70

# Existing original-start FCEUX verifies the selected demotion/body positions;
# compare the relevant retained bytes without launching another replay.
fceux_checks = 0
watch_addrs = dict(y=0xce, speed=0x57, vertical_force=0x709,
                   enemy_id0=0x16, enemy_y0=0xcf, enemy_yspeed0=0xa0,
                   enemy_speed0=0x58, enemy_id1=0x17, enemy_y1=0xd0)
for row in rows(PATHS[10]):
    frame = int(row['frame'])
    if frame not in [16069,16083,16086,16099]:
        continue
    memory = bytes.fromhex(row['ram_hex'])
    for key, addr in watch_addrs.items():
        assert memory[addr] == int(by['hold-5'][frame][key])
        fceux_checks += 1
assert fceux_checks == 36

result = dict(scope='Source and retained observations only; no new gameplay',
    new_histories=0, emulator_runs=0,
    sha256={p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in PATHS},
    gravity_validation=dict(pairs=gravity_pairs, fields=gravity_pairs*4,
                            distinct_trial_labels=len(by), includes_repeated_control=True),
    source_apex_by_dummy_phase=dict(apex),
    shell_pipe_clearance=dict(pipe_x=[2272,2303], pipe_top_y=160,
        enemy_side_y_adder=20, maximum_clear_y=139, highest_ordinary_apex=141,
        minimum_clearance_deficit_px=2),
    selected_existing_states=selected, low_gravity_existing_states=low_gravity,
    retained_original_start_fceux_field_checks=fceux_checks,
    terrain=terrain, later_pair_optimistic_checks=late,
    later_pair_bound=dict(earliest_overlap=16171, earlier_entry_deadline=16183,
        required_mario_y=64, actual_phase_optimistic_y=107,
        grant_best_floor_jump_phase_y=phase_relaxed_y,
        best_phase_height_deficit=phase_relaxed_y-64,
        scope='Existing loaded enemy history, no new position/height writer, bounce-only rise; ignores gravity, reversal and obstructions'))
(OUT/'facts.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(pins=len(PATHS), gravity_fields=gravity_pairs*4,
    fceux_fields=fceux_checks, source_apex=sorted(apex),
    late_pair_first_overlap=16171, late_pair_best_phase_y=phase_relaxed_y,
    new_histories=0, emulator_runs=0)))
