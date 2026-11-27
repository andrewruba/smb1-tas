#!/usr/bin/env python3
"""Read-only verification of the E062 archived contact-prerequisite audit."""

import csv
import hashlib
import json
import math
import re
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def code_between(source, start, end):
    block = source.split(start + ':\n', 1)[1].split(end + ':\n', 1)[0]
    return '\n'.join(line.split(';', 1)[0].strip()
                     for line in block.splitlines()
                     if line.split(';', 1)[0].strip())


def table(source, label):
    values = []
    for line in source.split(label + ':\n', 1)[1].splitlines():
        line = line.split(';', 1)[0].strip()
        if not line.startswith('.db '):
            break
        values.extend(int(word.strip().removeprefix('$'), 16)
                      for word in line[4:].split(','))
    assert values, label
    return values


def check_source(evidence):
    source = (ROOT / 'external/smb1-disassembly/src/prg.asm').read_text()
    lines = source.splitlines()
    for anchor in evidence['source_anchors']:
        assert lines[anchor['line'] - 1] == anchor['label'] + ':', anchor
    direction = code_between(source, 'ChkMoveDir', 'PlayerSubs')
    assert ('LDA #$01\nLDY Player_X_Speed\nBEQ PlayerSubs\n'
            'BPL SetMoveDir\nASL\nSetMoveDir:\nSTA Player_MovingDir') in direction
    player_subs = code_between(source, 'PlayerSubs', 'PlayerHole')
    assert 'JSR PlayerBGCollision' in player_subs
    foot = code_between(source, 'ChkFootMTile', 'LandPlyr')
    assert ('CPY #$05\nBCC LandPlyr\nLDA Player_MovingDir\n'
            'STA $00\nJMP ImpedePlayerMove') in foot
    impede = code_between(source, 'ImpedePlayerMove', 'SolidMTileUpperExt')
    assert ('CPY #$00\nBMI ExIPM\nLDA #$ff\nJMP NXSpd\n'
            'RImpd:\nLDX #$02\nCPY #$01\nBPL ExIPM\nLDA #$01') in impede
    assert 'STY Player_X_Speed' in impede
    ground = code_between(source, 'OnGroundStateSub', 'FallingSub')
    assert 'GndMove:\nJSR ImposeFriction' in ground
    air = code_between(source, 'LRAir', 'ClimbAdderLow')
    assert 'BEQ JSMove\nJSR ImposeFriction' in air
    physics = code_between(source, 'X_Physics', 'PlayerAnimTmrData')
    assert 'CMP #$19\nBCS GetXPhy\nBCC ChkRFast' in physics
    vertical = code_between(source, 'MovePlayerVertically', 'MoveD_EnemyVertically')
    assert 'LDA #$04\nJMP ImposeGravitySprObj' in vertical
    move = code_between(source, 'MoveObjectHorizontally', 'SaveXSpd')
    shift_count = move.split('STA $01', 1)[0].splitlines().count('ASL')
    assert shift_count == 4
    offsets = table(source, 'BlockBuffer_X_Adder')
    base = table(source, 'BlockBufferAdderData')[2]
    probes = dict(head_x=offsets[base], right_foot_x=offsets[base + 2],
                  right_side_x=offsets[base + 5], left_side_x=offsets[base + 3])
    assert probes == evidence['conditional_bound']['small_probe_offsets']
    y_offsets = table(source, 'BlockBuffer_Y_Adder')
    assert y_offsets[base:base + 7] == [18, 32, 32, 24, 24, 24, 24]
    limits = table(source, 'MaxRightXSpdData')
    assert limits[:2] == [40, 24]
    return probes, limits, 1 << shift_count


def check_archives(evidence):
    addresses = [int(field['address'], 16) for field in evidence['ram_layout']]
    columns = ['frame', 'x_fixed256', 'y', 'x_speed_raw', 'y_speed_raw',
               'state', 'moving', 'collision_bits', 'input_raw',
               'selected_ram_hex', 'full_ram_sha256']
    assert evidence['state_columns'] == columns
    decoded = {}
    count = 0
    for archive in evidence['archives']:
        path = ROOT / archive['path']
        run = json.loads((path / 'run.json').read_text())
        assert run['status'] == 'complete'
        commit = run.get('commit') or run['source']['commit']
        assert commit == archive['run_source_commit']
        expected = {state[0]: state for state in archive['states']}
        start, end = archive['frame_range_inclusive']
        assert set(expected) == set(range(start, end + 1))
        matched = set()
        decoded[archive['name']] = {}
        with (path / 'trace.csv').open() as stream:
            for row in csv.DictReader(stream):
                if (archive['episode_id'] is not None
                        and row['episode_id'] != archive['episode_id']):
                    continue
                frame = int(row['frame'])
                if frame not in expected:
                    continue
                assert frame not in matched
                ram = bytes.fromhex(row['ram_hex'])
                assert len(ram) == 2048
                actual = [frame, (ram[0x6d] * 256 + ram[0x86]) * 256 + ram[0x400],
                          ram[0xce], ram[0x57], ram[0x9f], ram[0x1d], ram[0x45],
                          ram[0x490], ram[0x6fc],
                          bytes(ram[address] for address in addresses).hex(),
                          hashlib.sha256(ram).hexdigest()]
                assert actual == expected[frame], (archive['name'], frame)
                assert ram[0xb5] == 1 and ram[0x754] == 1
                decoded[archive['name']][frame] = ram
                matched.add(frame)
        assert matched == set(expected)
        count += len(matched)
    return decoded, count


def x(ram):
    return Fraction((ram[0x6d] * 256 + ram[0x86]) * 256 + ram[0x400], 256)


def check_observations(evidence, decoded):
    donor = decoded['adapted_donor']
    assert donor[4060][0xce] == 207 and donor[4060][0x9f] == 252
    slow = [donor[frame] for frame in range(4070, 4075)]
    assert [ram[0xce] for ram in slow] == [187, 187, 188, 189, 190]
    assert all(ram[0x45] == 2 and ram[0x490] == 253 for ram in slow)
    assert x(donor[4069]) == Fraction('2468.3125')
    assert x(donor[4074]) == Fraction('2473.25')
    assert x(donor[4075]) == Fraction('2472.25') >= 2480 - 8
    assert donor[4075][0xce] == 192 and donor[4075][0x1d] == 0
    for frame in (4076, 4080, 4084):
        assert donor[frame][0xce] == 188 and donor[frame][0x9f] == 1
        assert donor[frame][0x6fc] & 128 and not donor[frame - 1][0x6fc] & 128
    assert x(donor[4087]) == Fraction('2479.3125')
    assert donor[4087][0xce] == 192 and donor[4087][0x1d] == 0
    island = decoded['r000_island']
    incoming = island[12317][0x700]
    pre = x(island[12316]) - Fraction(incoming, 16)
    post = x(island[12317])
    expected = evidence['island_landing_reconstruction']
    assert float(x(island[12316])) == expected['previous_x']
    assert incoming == expected['incoming_left_speed_raw_magnitude'] == 21
    assert float(pre) == expected['pre_ejection_x']
    assert post == pre + expected['left_ejection']
    assert float(post) == expected['post_ejection_x']
    assert math.floor(pre) + 3 == expected['pre_left_foot_pixel'] == 3263
    assert math.floor(post) + 3 == expected['post_left_foot_pixel'] == 3264
    assert math.floor(post) + 8 == expected['post_head_pixel'] == 3269
    assert expected['island_last_pixel'] == 3263
    assert expected['post_frame_foot_overlap'] is False
    assert island[12317][0xce] == 192 and island[12317][0x1d] == 0
    assert island[12317][0x57] == 0 and island[12317][0x45] == 2
    assert island[12317][0x490] == 253
    assert island[12318][0x1d] == 1 and island[12318][0x57] == 1


def check_terrain(evidence):
    terrain = evidence['terrain']
    expected = {row['x']: row['tiles_hex'] for row in terrain['columns']}
    found = {}
    with (ROOT / terrain['source']).open() as stream:
        for row in csv.DictReader(stream):
            column_x = int(row['world_column']) * 16
            if (int(row['world']) == terrain['world_zero_based']
                    and int(row['level']) == terrain['level_zero_based']
                    and column_x in expected):
                if column_x in found:
                    assert found[column_x] == row['tiles_hex']
                found[column_x] = row['tiles_hex']
    assert found == expected
    assert bytes.fromhex(found[3248])[6:] == bytes([0x61] * 5 + [0x54] * 2)
    assert bytes.fromhex(found[3296])[3:] == bytes([0x61] * 8 + [0x54] * 2)
    assert all(not any(bytes.fromhex(found[column])) for column in (3232, 3264, 3280))


def check_bound(evidence, probes, limits, divisor):
    bound = evidence['conditional_bound']
    wall = bound['wall_left']
    side, foot, head = (wall - probes[name]
                        for name in ('right_side_x', 'right_foot_x', 'head_x'))
    assert (side, foot, head) == (3283, 3284, 3288)
    assert side == bound['right_side_threshold']
    assert foot == bound['right_foot_threshold']
    assert head == bound['head_threshold']
    assert limits[0] == bound['max_x_speed_raw']
    assert divisor == bound['x_speed_divisor']
    assert bound['first_correction'] == -1
    first = side + Fraction(limits[0], divisor) - 1
    assert float(first) == bound['first_corrected_x_upper_exclusive']
    residues = list(range(5, 16))
    assert residues == bound['invalid_y_residues']
    assert bound['terminal_fall'] == 4
    contacts = max(len(range(residue, 16, bound['terminal_fall']))
                   for residue in residues)
    assert contacts == bound['maximum_invalid_contacts'] == 3
    remaining = contacts - 1
    assert remaining == bound['remaining_optimistic_corrections']
    optimistic = first + remaining
    assert float(optimistic) == bound['optimistic_x_upper_exclusive_before_landing']
    assert optimistic < head and bound['head_threshold_reached'] is False
    assert limits[1] == bound['zero_speed_island_jump_air_cap_raw']
    slow = side + Fraction(limits[1], divisor) - 1
    assert float(slow) == bound['island_jump_first_corrected_x_upper_exclusive']
    assert slow < foot


def main():
    evidence = json.loads((HERE / 'evidence.json').read_text())
    for name, expected in evidence['hashes_sha256'].items():
        assert sha(ROOT / name) == expected, name
    probes, limits, divisor = check_source(evidence)
    decoded, count = check_archives(evidence)
    check_observations(evidence, decoded)
    check_terrain(evidence)
    check_bound(evidence, probes, limits, divisor)
    print(f'E062/contact: {len(evidence["hashes_sha256"])} hashes, {count} archived states, '
          'terrain and conditional contact arithmetic verified; no gameplay run.')


if __name__ == '__main__':
    main()
