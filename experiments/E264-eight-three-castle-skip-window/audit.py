#!/usr/bin/env python3
"""Reconstruct E264 from archived FCEUX observations, with no playback."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CLIP = ROOT / 'local/experiments/E028/verify-clip243-001'
DONOR = ROOT / 'local/experiments/E060/control197-001'
GATES = ROOT / 'experiments/E054-route-prerequisite-audit/ending-clock/ending-gates.csv'
SOURCE = ROOT / 'external/smb1-disassembly/src'
BASELINE_NEXT_CONTROL = 15223


def rows(path):
    with path.open(newline='') as stream:
        yield from csv.DictReader(stream)


def trace(path, first):
    return {int(row['frame']): bytes.fromhex(row['ram_hex'])
            for row in rows(path) if int(row['frame']) >= first}


def signed(value):
    return value - 256 if value >= 128 else value


def player(ram):
    return {'x': 256 * ram[0x6d] + ram[0x86] + ram[0x400] / 256,
            'y': ram[0xce], 'raw_x_speed': signed(ram[0x57]),
            'cached_x_speed': ram[0x700], 'x_force': ram[0x705],
            'raw_y_speed': signed(ram[0x9f]), 'state': ram[0x1d],
            'moving_direction': ram[0x45], 'facing': ram[0x33],
            'collision_bits': ram[0x490], 'engine': ram[0x0e]}


def tile(ram, x, y):
    buffer_start = (0x500, 0x5d0)[(x >> 8) & 1]
    return ram[buffer_start + (x >> 4 & 0x0f) + (y & 0xf0) - 0x20]


def ending(samples, next_world, next_level):
    event = {'first_engine_5': next(f for f, r in samples.items() if r[0x0e] == 5)}
    for task in (2, 3, 4, 5):
        event[f'star{task}'] = next(f for f, r in samples.items() if r[0x746] == task)
    starting = samples[event['star2']]
    event['clock'] = int(''.join(map(str, starting[0x7f8:0x7fb])))
    event['fireworks'] = starting[0x6d7]
    event['firework_frames'] = [f for f in range(event['star3'] + 1, event['star4'])
                                if samples[f][0x6d7] < samples[f - 1][0x6d7]]
    event['ending_music_start'] = next(f for f, r in samples.items() if r[0x7b1] == 0x20)
    event['ending_music_clear'] = next(f for f in range(event['ending_music_start'], event['star5'] + 1)
                                       if samples[f][0x7b1] == 0)
    event['next_playable'] = next(f for f, r in samples.items()
                                  if (r[0x75f], r[0x75c], r[0x772], r[0x0e])
                                  == (next_world, next_level, 3, 8))
    return event


def collect():
    clip_trace = trace(CLIP / 'trace.csv', 14489)
    donor_trace = trace(DONOR / 'trace.csv', 4398)
    clip = ending(clip_trace, 7, 3)
    donor = ending(donor_trace, 0, 1)
    baseline = next(row for row in rows(GATES) if row['level'] == '8-3')
    deadline = int(baseline['earlier_star4_deadline'])

    selected = {(14494, 'side_check'), (14495, 'flag_contact'), (14496, 'ground_land')}
    hooks = {(int(row['frame']), row['site']): row for row in rows(CLIP / 'hooks.csv')
             if (int(row['frame']), row['site']) in selected}
    probes = []
    for frame, site, dx, dy in ((14494, 'side_check', 13, 24),
                                (14495, 'flag_contact', 13, 24),
                                (14496, 'ground_land', 12, 32)):
        row = hooks[(frame, site)]
        x = 256 * int(row['x_page']) + int(row['x'])
        y = int(row['y'])
        metatile = tile(clip_trace[frame], x + dx, y + dy)
        assert int(row['cpu_a']) == metatile
        probes.append({'frame': frame, 'hook': site, 'x': x + int(row['x_sub']) / 256,
                       'y': y, 'probe_x': x + dx, 'probe_y': y + dy,
                       'metatile': f'${metatile:02X}'})
    assert [probe['metatile'] for probe in probes] == ['$61', '$25', '$61']
    assert int(hooks[(14496, 'ground_land')]['cpu_y']) == 4
    assert clip_trace[14496][0x490] & 1 and clip_trace[14496][0x746] == 0
    # Engine 5 starts at Y162. The side must sample the shaft, and the
    # subsequent stationary foot sample must take the impedance branch.
    low_grab_heights = [y for y in range(162, 169)
                        if tile(clip_trace[14492], 3427, y + 24) == 0x25
                        and tile(clip_trace[14492], 3429, y + 32) == 0x61
                        and (y & 0x0f) >= 5]
    assert low_grab_heights == [165, 166, 167]

    donor_hooks = {(int(row['frame']), row['site']): bytes.fromhex(row['ram_hex'])
                   for row in rows(DONOR / 'hooks.csv') if 4401 <= int(row['frame']) <= 4402}
    donor_pose = player(donor_hooks[(4401, 'flag_collision')])
    assert donor_pose['y'] == 166 and donor_pose['raw_y_speed'] == -1
    assert donor_hooks[(4402, 'impede')][0x45] == 1
    assert not (donor_trace[4402][0x490] & 1)

    star4_delay = clip['star4'] - clip['star2']
    fireworks_cost = (clip['star4'] - clip['star3']) - (donor['star4'] - donor['star3'])
    first_baseline_tick = int(baseline['star4']) + int(baseline['interval_at_star4']) + 1
    load_delay = clip['next_playable'] - clip['star5']
    assert load_delay == BASELINE_NEXT_CONTROL - int(baseline['star5'])
    assert star4_delay == clip['clock'] + 33 + fireworks_cost
    assert clip_trace[14490][0x787] == 24 and clip_trace[14489][0x787] == 1
    last_clock_243_grab = 14490 + clip_trace[14490][0x787]

    def project(grab):
        star2 = grab + donor['star2'] - donor['first_engine_5']
        star4 = star2 + star4_delay
        first_tick = first_baseline_tick + 21 * ((star4 - first_baseline_tick) // 21 + 1)
        star5 = first_tick + 5 * 21
        return {'grab': grab, 'star2': star2, 'star4': star4, 'star5': star5,
                'next_playable': star5 + load_delay,
                'frames_earlier_than_r000': BASELINE_NEXT_CONTROL - star5 - load_delay}

    files = [CLIP / 'trace.csv', CLIP / 'hooks.csv', DONOR / 'trace.csv', DONOR / 'hooks.csv',
             GATES, SOURCE / 'prg.asm', SOURCE / 'ram.asm']
    return {
        'sha256': {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                   for path in files},
        'observed': {'e028_8_3': clip, 'e060_1_1': donor, 'e060_flag_hook': donor_pose,
                     'e028_player': {str(f): player(clip_trace[f]) for f in range(14492, 14497)},
                     'e028_tile_probes': probes},
        'source_requirements': {'low_grab_heights': low_grab_heights,
                                'left_shaft_integer_x': [3414, 3417],
                                'rightward_moving_direction_for_foot_impedance': 1,
                                'minimum_jump_cache_for_second_update_y166': 25},
        'timing_projection': {
            'scope': 'Conditional on next-update task 2, measured E028 task lengths, R000 interval phase and load duration, and music clear by expiry',
            'earlier_star4_deadline': deadline, 'baseline_next_playable': BASELINE_NEXT_CONTROL,
            'observed_fireworks_overhead': fireworks_cost,
            'observed_clock_243_star2_to_star4': star4_delay,
            'at_e028_grab': project(clip['first_engine_5']),
            'last_clock_243_grab': project(last_clock_243_grab),
            'fixed_clock_243_timing_only_cutoff': project(deadline - star4_delay - 1),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare with committed evidence.json')
    args = parser.parse_args()
    evidence = collect()
    if args.check:
        if evidence != json.loads((HERE / 'evidence.json').read_text()):
            raise SystemExit('E264 evidence differs from the pinned archive or timing calculation')
        print('E264 archived traces, collision hooks and timing projections match.')
    else:
        print(json.dumps(evidence, indent=2))


if __name__ == '__main__':
    main()
