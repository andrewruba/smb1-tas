#!/usr/bin/env python3
"""Check the post-search water audit from existing files; never run gameplay."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRACE = ROOT/'local/experiments/E025/fresh-r000-001/trace.csv'
COLUMNS = ROOT/'local/experiments/E025/fresh-r000-001/columns.csv'
BRANCH = ROOT/'local/experiments/E032/fceux-left-001/trace.csv'
SOURCE = ROOT/'external/smb1-disassembly/src/prg.asm'
OBJECTS = ROOT/'external/smb1-disassembly/src/levels/objects.asm'
PARENT = ROOT/'movies/reference/happylee-smb-warps-1715M.fm2'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def source_range(first, last):
    lines = SOURCE.read_text().splitlines()
    content = '\n'.join(lines[first-1:last])+'\n'
    return dict(path=str(SOURCE.relative_to(ROOT)), first_line=first,
                last_line=last, sha256=hashlib.sha256(content.encode()).hexdigest())


def build():
    assert sha(TRACE) == '558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c'
    assert sha(COLUMNS) == '4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477'
    assert sha(SOURCE) == '01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137'
    assert sha(PARENT) == '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
    all_rows = {int(row['frame']):{k:int(v) for k,v in row.items()} for row in read_rows(TRACE)}
    x_ticks = lambda row:(row['x_page']*256+row['x'])*256+row['x_sub']
    frames = list(range(16749,17415))
    observations = [all_rows[f] for f in frames]
    deltas = [x_ticks(all_rows[f])-x_ticks(all_rows[f-1]) for f in frames]
    assert len(frames) == 666 and set(deltas) == {384}
    assert all(all(row[k] == v for k,v in dict(world=7,level=3,mode=1,task=3,engine=8,
        area_type=0,speed=24,collision=255,side_timer=0,player_size=1,player_status=0).items())
        for row in observations)
    assert x_ticks(all_rows[17414]) == 1074*256+208
    assert all_rows[17415]['engine'] == 2
    checkpoints = [{k:all_rows[f][k] for k in ('frame','x_page','x','x_sub','y','state','speed',
        'force','facing','collision','side_timer','engine','camera_page','camera_x')}
        for f in (16748,16801,16802,17054,17055,17414,17415)]

    columns = [row for row in read_rows(COLUMNS) if row['visit'] == '17']
    assert len(columns) == 80 and {int(row['world_column']) for row in columns} == set(range(80))
    tile_values = sorted({value for row in columns for value in bytes.fromhex(row['tiles_hex'])})
    assert tile_values == [0,18,19,20,21,98,107,108]
    # Hole_Empty is selected by the row-$0c object table. This actual area has no row-$0c records.
    area = OBJECTS.read_text().split('L_WaterArea3:',1)[1]
    values = bytes(int(v,16) for v in re.findall(r'\$([0-9a-f]{2})',area))
    assert values[:2] == bytes([0x49,0x0f]) and values[-1] == 0xfd
    body = values[2:-1]
    assert len(body) % 2 == 0 and all(body[i] & 15 != 12 for i in range(0,len(body),2))
    initial = next(row for row in read_rows(BRANCH) if row['frame'] == '16719')
    memory = bytes.fromhex(initial['ram_hex'])
    assert len(memory) == 2048 and memory[0x46a:0x47e] == bytes(20)
    assert all(memory[a] == v for a,v in {0x75f:7,0x75c:3,0x770:1,0x772:3,0xe:8,0x74e:0}.items())
    validation_path = BRANCH.parent/'validation.json'
    validation = json.loads(validation_path.read_text())
    assert validation['status'] == 'complete' and validation['original_start'] is True
    branch_movie = ROOT/validation['movie']
    parent_inputs = [line for line in PARENT.read_bytes().splitlines() if line.startswith(b'|')]
    branch_inputs = [line for line in branch_movie.read_bytes().splitlines() if line.startswith(b'|')]
    assert branch_inputs[:16719] == parent_inputs[:16719]
    active_enemy_ids = sorted({row[f'enemy_id{i}'] for row in observations for i in range(6)
                              if row[f'enemy_flag{i}']})
    assert active_enemy_ids == [7,13,27,29]
    provenance_paths = [TRACE,COLUMNS,TRACE.parent/'validation.json',BRANCH,validation_path,
        branch_movie,PARENT,SOURCE,OBJECTS,ROOT/'external/smb1-disassembly/src/ram.asm',
        ROOT/'external/smb1-disassembly/src/levels/enemies.asm']
    return dict(kind='Post-search read-only source and existing-evidence audit',new_input_trials=0,
        new_emulator_replays=0,model_scope_unchanged=True,
        provenance={str(path.relative_to(ROOT)):sha(path) for path in provenance_paths},
        trace_observation=dict(preceding_frame=16748,first_update=16749,last_update=17414,
            updates=666,delta_x_ticks=384,ticks_per_pixel=256,raw_speed=24,collision_bits=255,
            side_timer=0,small_mario=True,checkpoints=checkpoints,
            first_pipe_engine2=17415,prior_x=1074.8125,side_probe_x_adder=13,
            required_player_integer_x=1075,shortfall_ticks=48,
            active_enemy_ids=active_enemy_ids),
        route_geometry=dict(visit=17,loaded_columns=80,world_columns=[0,79],
            tile_values_hex=[f'{v:02x}' for v in tile_values],
            coin_tiles_present=False,climb_or_spring_tiles_present=False,
            water_area3_bytes=values.hex(),row_0c_object_records=0,
            original_start_frame=16719,whirlpool_addresses='0x046a..0x047d inclusive',
            whirlpool_bytes=memory[0x46a:0x47e].hex(),
            original_start_ram_sha256=hashlib.sha256(memory).hexdigest()),
        source_facts=[
            dict(name='single background ejection',source=source_range(11547,11589),
                conclusion='RImpd permits +1 X only at post-physics signed speed <=0, then clears speed. Positive speed skips that push or takes -1. With no additional position writer, the +1 branch advances at most 1 pixel including horizontal motion, below the observed 1.5-pixel update.'),
            dict(name='vertical collision responses',source=source_range(11153,11235),
                conclusion='NYSpd sets vertical speed1; LandPlyr aligns Y and clears vertical speed/force. These writes do not add X. Foot ejection returns directly through ImpedePlayerMove; side handling likewise stops at its first collision.'),
            dict(name='coin early return',source=source_range(11153,11199),
                conclusion='Head or feet coin contact skips remaining background checks, but no c2/c3 coin metatile occurs in these 80 loaded columns.'),
            dict(name='whirlpool creation and displacement',source=source_range(3804,3831),
                displacement_source=source_range(5375,5456),
                conclusion='Hole_Empty installs whirlpool records; the actual water-area3 stream has no row0c object. Records begin zero. ProcessWhirlpools skips zero-page records, so the +/-1 alternating-frame pull lacks a route trigger.'),
            dict(name='water enemy contact',source=source_range(10505,10619),
                conclusion='The observed enemies are squid, piranha and firebars, not carrying platforms. Ordinary underwater contact reaches injury before the land-stomp branch; small Mario reaches KillPlayer. No useful player horizontal boost is identified.')],
        exclusions=['The E032 finite model still covers only its declared noncolliding horizontal startup relaxation.',
            'The trace proves the stated R000 observations, not that every controller history has the same geometry.',
            'The ejection inequality is a source argument for one background update without another position writer; it is not a new exhaustive collision model.',
            'A different entrance, earlier collision/input coupling, power-up route, unshown object-state mechanism, or a different actual position writer is not globally excluded.'],
        conclusion='No new supported middle/late-water trial gate emerged: there is no observed horizontal loss to recover and no matching affordable source trigger for an extra positive displacement. No global optimality or new finish result is claimed.')


def check(write=False):
    result = build()
    data = (json.dumps(result,indent=2)+'\n').encode()
    path = HERE/'evidence/downstream-audit.json'
    if write:
        path.write_bytes(data)
    else:
        assert path.read_bytes() == data, 'downstream-audit.json'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    check(parser.parse_args().write)
    print('E032 downstream audit: 666 existing capped updates; no new emulator trials.')
