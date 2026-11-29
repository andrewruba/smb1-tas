#!/usr/bin/env python3
"""Extract the minimum-A 8-3 route from the existing original-start replay."""

import csv
from importlib.util import module_from_spec, spec_from_file_location
import json
from math import ceil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
E065 = 'local/experiments/E065/official-001'
E282 = 'local/experiments/E282/fceux-early-west-kick-001'
PINS = {
    f'{E065}/trace.csv': 'aba13acaaf12e0857368092cd316977b13f3fce27630e96099674d11c51aca6a',
    f'{E065}/hooks.csv': '4530b4e874e65e803058268a9151dd60b10ded3a01c4fb369788cd3b9c8cb692',
    f'{E065}/movie.fm2': '6af3ac15b09ac6117d5e1517cb5c8a5c9721104a0941acaccd2212837ecda3be',
    f'{E065}/run.json': 'a15492663ec8fb5a45ce016b57c9493a4e14151ff0e1b8308cb46d8292ead519',
    f'{E282}/trace.csv': '219ee5f067da1f19f6f1e372f014f3269e7126f4aa1d06032ae3adf01f93ea3d',
    f'{E282}/validation.json': '730a146a977ea01e864e1cd276da9f4788bdc0fd36c868ac4dee41f991a88e50',
    'external/smb1-disassembly/src/prg.asm': '01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137',
    'experiments/E065-minimum-a-late-contacts/observe.lua': '018123674515a9147acf85c0e2af2b474e06f0ef732e87236089c3b845c6ca18',
}
SOURCE = ROOT / 'experiments/E272-no-walk-donor-eight-three/survey.py'
SPEC = spec_from_file_location('e272_survey', SOURCE)
survey = module_from_spec(SPEC)
SPEC.loader.exec_module(survey)


def x(ram, index):
    return ram[0x6D + index] * 256 + ram[0x86 + index] + ram[0x400 + index] / 256


def actor(ram, slot):
    result = next(row for row in survey.enemies(ram) if row['slot'] == slot)
    box = 0x4B0 + slot * 4
    return dict(result, x=x(ram, slot + 1), offscreen_mask=ram[0x3D8 + slot],
                box=list(ram[box:box + 4]))


def pose(frame, ram):
    raw = survey.state(frame, ram)
    keys = ('frame', 'x', 'y', 'speed', 'y_speed', 'player_state', 'facing',
            'moving', 'side_bits', 'clock', 'engine', 'star_task')
    return dict({key: raw[key] for key in keys}, camera=ram[0x71A] * 256 + ram[0x71C],
                controller=ram[0x6FC], x_force=ram[0x705], y_frac=ram[0x416],
                y_velocity_frac=ram[0x433], fall_force=ram[0x70A], size=ram[0x754],
                power=ram[0x756], crouching=ram[0x714], box_control=ram[0x499])


def sample(rows, frame, slot=None):
    ram = rows[frame]
    row = pose(frame, ram)
    if slot is not None:
        row['actor'] = actor(ram, slot)
    return row


def start(rows, level):
    return next(frame for frame, ram in rows.items() if ram[0x75F] == 7
                and ram[0x75C] == level and survey.playing(ram) and ram[0x0E] == 8)


def stomp(rows, frame, slot):
    before, after = rows[frame - 1], rows[frame]
    first = actor(before, slot)
    stopped = actor(after, slot)
    assert first['contact'] == 0 and stopped['contact'] == 1
    assert first['id'] == stopped['id'] == 0 and first['state'] != stopped['state'] == 4
    assert (first['x'], first['y']) == (stopped['x'], stopped['y'])
    assert survey.signed(before[0x9F]) > 0 and survey.signed(after[0x9F]) == -4
    return [sample(rows, frame - 1, slot), sample(rows, frame, slot)]


def donor():
    data = {frame: ram for frame, ram in survey.rows(ROOT / E065 / 'trace.csv')
            if 24966 <= frame <= 31559}
    first, end = start(data, 2), start(data, 3)
    assert (first, end) == (25132, 31559)
    assert all(frame in data for frame in range(first, end + 1))
    first_low = next(frame for frame in range(first, end)
                     if data[frame][0x1D] == 0 and data[frame][0xCE] >= 192)
    assert first_low == 26265
    assert actor(data[26219], 0)['id'] == 14 and actor(data[26220], 0)['id'] == 0
    upstream = stomp(data, 26246, 0)
    before, after = stomp(data, 28178, 1)
    born = actor(data[27926], 1)
    assert (born['id'], born['x'], born['y'], born['speed']) == (0, 2192, 184, -8)
    assert not data[27925][0x10]
    assert all(data[frame][0x10] and data[frame][0x17] == 0
               and data[frame][0x59] == 248 and not data[frame][0x1F] & 128
               for frame in range(27926, 28179))
    assert (actor(data[28167], 1)['state'], actor(data[28168], 1)['state']) == (0, 1)
    assert (after['x'], after['y'], after['speed'], after['camera']) == (2056, 204, 21, 1959)
    assert (after['y_frac'], after['y_velocity_frac'], after['fall_force'], after['size']) == (172, 0, 96, 0)
    upright = (25132, 26220, 26246, 26265, 28080, *range(28177, 28198))
    assert all(tuple(data[frame][address] for address in (0x754, 0x756, 0x714, 0x499))
               == (0, 2, 0, 0) for frame in upright)
    retained = sample(data, 28197, 1)
    assert (retained['x'], retained['y'], retained['player_state']) == (2078.4375, 192, 0)
    assert retained['side_bits'] == 253
    assert all(data[frame][0x1D] == 0 and data[frame][0xCE] == 192
               for frame in range(28197, 30602))

    fm2 = (ROOT / E065 / 'movie.fm2').read_text().splitlines()
    inputs = [line.split('|')[2] for line in fm2 if line.startswith('|')]
    blocks = [(28178, 28189, 'R.......'), (28190, 28190, '.L......'),
              (28191, 28196, '........'), (28197, 28197, 'RL......')]
    for low, high, bits in blocks:
        assert inputs[low - 1:high] == [bits] * (high - low + 1)
    assert inputs[28163:28177] == ['R.......'] * 14
    assert all(bits[-1] != 'A' for bits in inputs[28163:30601])
    assert inputs[30601][-1] == 'A'
    assert (sample(data, 30934)['x'], data[30934][0xCE], data[30934][0x1D]) == (3331.0625, 176, 0)
    assert (data[30969][0x0E], data[30969][0x70F]) == (4, 95)
    assert all((data[frame][0x714], data[frame][0x499]) == (4, 2)
               for frame in (30890, 30906, 30969))
    return dict(playable_start=first, playable_next=end, elapsed=end - first,
                r000_elapsed=15223 - 13122, elapsed_deficit=end - first - (15223 - 13122),
                demotion=[sample(data, frame, 0) for frame in (26219, 26220)],
                first_low_stomp=upstream, first_lower_support=sample(data, first_low, 0),
                west_pipe_stomp=stomp(data, 28080, 0),
                middle_preparation=[sample(data, frame) for frame in (28095, 28163, 28164)],
                middle_actor_birth=sample(data, 27926, 1),
                middle_fall=sample(data, 28168, 1), middle_stomp=[before, after],
                middle_inputs=blocks, middle_steps=[sample(data, frame) for frame in
                    (28185, 28187, 28189, 28190, 28196)], middle_interior=retained,
                last_lower_floor=sample(data, 30601),
                late_stomps=[stomp(data, 30890, 0), stomp(data, 30906, 1)],
                late_ground=sample(data, 30934), flag=sample(data, 30969))


def west_kick():
    rows = dict(survey.rows(ROOT / E282 / 'trace.csv'))
    before = sample(rows, 13995, 1)
    kick = sample(rows, 13996, 1)
    low = sample(rows, 14036, 1)
    deeper = sample(rows, 14039, 1)
    assert before['actor']['state'] == 4
    assert (kick['actor']['state'], kick['actor']['speed'], kick['camera']) == (132, -48, 2062)
    assert (low['actor']['x'], low['actor']['y'], low['camera']) == (2055.5, 195, 2075)
    assert low['actor']['box'] == [255] * 4 and low['actor']['offscreen_mask']
    assert low['size'] == 1 and low['box_control'] == 1
    assert (deeper['actor']['x'], deeper['actor']['y'], deeper['camera']) == (2051, 203, 2075)
    max_camera_for_overlap = int(low['actor']['x']) + 14 - 3
    return dict(kick=kick, low=low, deeper=deeper,
                behind_camera=low['camera'] - low['actor']['x'],
                max_camera_for_horizontal_overlap=max_camera_for_overlap,
                max_camera_at_deeper_shell=int(deeper['actor']['x']) + 14 - 3)


def main():
    for name, expected in PINS.items():
        assert survey.digest(ROOT / name) == expected, name
    with (ROOT / E065 / 'hooks.csv').open(newline='') as stream:
        level_hooks = sum(bytes.fromhex(row['ram_hex'])[0x75C] == 2 for row in csv.DictReader(stream))
    assert level_hooks == 0
    archived = donor()
    comparison = west_kick()
    bounce_updates = archived['middle_interior']['frame'] - archived['middle_stomp'][-1]['frame']
    running_updates = ceil((3414 - archived['middle_interior']['x']) / 2.5)
    latest = 14658 - bounce_updates - running_updates
    y = archived['middle_stomp'][-1]['y']
    # Small Mario uses vertical box offsets +20/+32. A Green Koopa uses +9/+21.
    small_overlap = [y + 20 - 21, y + 32 - 9]
    assert small_overlap == [203, 227]
    print(json.dumps(dict(pins=PINS, original_start_hooks_in_eight_three=level_hooks,
                          donor=archived, e282=comparison, small_mario_shell_y_at_donor_y=small_overlap,
                          timing=dict(bounce_updates=bounce_updates,
                              relaxed_run_updates=running_updates, latest_conditional_catch=latest,
                              slack_from_e282_low=latest - comparison['low']['frame']),
                          new_emulator_runs=0), indent=2))


if __name__ == '__main__':
    main()
