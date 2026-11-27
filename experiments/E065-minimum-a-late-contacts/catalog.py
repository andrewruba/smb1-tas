"""Reduce the bounded donor replay to controller-relevant contacts and timing."""
from collections import Counter

BULLETS = (0x08, 0x33)
CHEEP = 0x14
CONTROL_FIELDS = (0x75f, 0x75c, 0x770, 0x772, 0x0e, 0x74e)
R000 = {
    '8-2-control': 10979, '8-3-control': 13122, '8-4-control': 15223,
    'fish-room-control': 16354, 'water-control': 16719, 'internal-axe': 17867,
}


def signed(number):
    return number if number < 128 else number - 256


def state_bits(ram):
    return [ram[address] for address in CONTROL_FIELDS]


def player(frame, ram):
    x = ram[0x6d] * 256 + ram[0x86] + ram[0x400] / 256
    camera = ram[0x71a] * 256 + ram[0x71c]
    return {
        'frame': frame, 'state': state_bits(ram), 'x': x, 'y': ram[0xce],
        'y_high': ram[0xb5], 'camera': camera, 'separation': x - camera,
        'x_speed': signed(ram[0x57]), 'x_force': ram[0x705],
        'y_speed': signed(ram[0x9f]), 'y_pos_fraction': ram[0x416],
        'y_speed_fraction': ram[0x433], 'gravity': ram[0x709],
        'fall_gravity': ram[0x70a], 'pose': ram[0x1d], 'size': ram[0x754],
        'status': ram[0x756], 'facing': ram[0x33], 'moving': ram[0x45],
        'side_timer': ram[0x785], 'collision': ram[0x490],
        'frame_counter': ram[0x09], 'interval': ram[0x77f], 'pad': ram[0x6fc],
        'clock_digits': list(ram[0x7f8:0x7fb]), 'star_task': ram[0x746],
        'fireworks': ram[0x6d7], 'pointer': ram[0x750], 'entrance': ram[0x751],
        'enemy_data_offset': ram[0x739], 'area_data_address': ram[0xe7] + 256 * ram[0xe8],
        'enemy_data_address': ram[0xe9] + 256 * ram[0xea],
        'frenzy_timer': ram[0x78f], 'bbox': list(ram[0x4ac:0x4b0]),
    }


def enemy(ram, slot):
    assert 0 <= slot <= 5
    return {
        'slot': slot, 'flag': ram[0x0f + slot], 'id': ram[0x16 + slot],
        'state': ram[0x1e + slot], 'moving': ram[0x46 + slot],
        'x': ram[0x87 + slot] + 256 * ram[0x6e + slot] + ram[0x401 + slot] / 256,
        'y': ram[0xcf + slot], 'y_high': ram[0xb6 + slot],
        'x_speed': signed(ram[0x58 + slot]), 'y_speed': signed(ram[0xa0 + slot]),
        'y_force': ram[0x434 + slot], 'offscreen': ram[0x3d8 + slot],
        'collision': ram[0x491 + slot],
        'bbox': list(ram[0x4b0 + 4 * slot:0x4b4 + 4 * slot]),
    }


def elapsed(first, start, end):
    if start in first and end in first:
        return first[end]['frame'] - first[start]['frame']
    return None


def summarize(trace, hooks, assigned):
    first = {}
    stages = []
    ending = []
    trace_states = {}
    previous = None
    previous_ending = None
    for row in trace:
        frame = int(row['frame'])
        ram = bytes.fromhex(row['ram_hex'])
        trace_states[frame] = ram
        state = state_bits(ram)
        world, level, mode, task, engine, area = state
        assert world == 7 and level in (1, 2, 3)
        signature = state + [ram[0x750], ram[0x751]]
        if signature != previous:
            stages.append(player(frame, ram))
        previous = signature
        if mode == 1 and task == 3 and engine == 8:
            name = f'8-{level + 1}-control'
            first.setdefault(name, player(frame, ram))
            x = ram[0x6d] * 256 + ram[0x86]
            if level == 3 and area == 3 and 3072 <= x < 3296:
                first.setdefault('fish-room-control', player(frame, ram))
            if level == 3 and area == 0 and ram[0x750:0x752] == bytes((2, 0)):
                first.setdefault('water-control', player(frame, ram))
        if level == 3 and mode == 2 and task == 0:
            first.setdefault('internal-axe', player(frame, ram))
        ending_signature = (engine, ram[0x746], ram[0x6d7])
        if level == 1 and (engine in (4, 5) or ram[0x746] != 0):
            if previous_ending != ending_signature:
                ending.append(player(frame, ram))
            previous_ending = ending_signature
    records = []
    counts = Counter()
    unowned_by_site = Counter()
    for index, row in enumerate(hooks, 1):
        site = row['site']
        frame = assigned.get(int(row['owner']))
        ram = bytes.fromhex(row['ram_hex'])
        point = player(frame, ram)
        point.update(site=site, hook_order=index, emulator_counter=int(row['emulator_counter']))
        counts[site] += 1
        if frame is None:
            unowned_by_site[site] += 1
        point['cpu'] = {reg: int(row[f'cpu_{reg}']) for reg in ('a', 'x', 'y', 'p')}
        if site in ('enemy_stomped', 'bounce_applied', 'cannon_allocation',
                    'cannon_accept', 'flying_cheep_spawn'):
            point['enemy'] = enemy(ram, point['cpu']['x'])
        if site == 'cannon_allocation':
            cannon = point['cpu']['y']
            assert 0 <= cannon < 6
            point['cannon'] = {
                'record': cannon, 'x': 256 * ram[0x46b+cannon] + ram[0x471+cannon],
                'y': ram[0x477+cannon], 'timer': ram[0x47d+cannon],
            }
        if site in ('land', 'impede', 'pipe_entry_accepted', 'flag_attach'):
            point['collision_scratch'] = list(ram[:8])
        if site in ('cannon_allocation', 'cannon_accept', 'flying_cheep_spawn', 'flag_attach'):
            point['rng'] = ram[0x7a7:0x7ae].hex()
        if site in ('flag_attach', 'cannon_accept'):
            point['enemy_slots'] = [enemy(ram, slot) for slot in range(6)]
        records.append(point)

    def collect(*sites):
        return [point for point in records if point['site'] in sites]

    def stomp_family(kind, level):
        return [
            point for point in collect('enemy_stomped', 'bounce_applied')
            if point['state'][1] == level and point['enemy']['id'] in kind
        ]

    bill = stomp_family(BULLETS, 1)
    fish = stomp_family((CHEEP,), 3)
    flag = collect('flag_attach')
    pipes = collect('pipe_entry_accepted')
    # Crop successful-event neighborhoods without changing the saved raw trace.
    focus = [(point['frame'], point['state'][1]) for point in bill + fish + flag + pipes
             if point['frame'] is not None]
    terrain = [
        point for point in collect('land', 'impede')
        if point['frame'] is not None and any(
            level == point['state'][1] and abs(frame - point['frame']) <= 4
            for frame, level in focus
        )
    ]
    sample_frames = sorted(set(
        frame + offset for frame, _ in focus for offset in (-1, 0, 1)
        if frame + offset in trace_states
    ))
    samples = []
    for frame in sample_frames:
        ram = trace_states[frame]
        point = player(frame, ram)
        point['enemy_slots'] = [enemy(ram, slot) for slot in range(6)]
        samples.append(point)
    axe = collect('axe')
    result = {
        'first_after_frame_events': first,
        'mode_room_or_destination_changes': stages,
        'eight_two_flag_attachments': flag,
        'eight_two_ending_phases': ending,
        'eight_two_cannon_allocation_or_acceptance': collect('cannon_allocation', 'cannon_accept'),
        'eight_two_bill_stomp_or_applied_bounce': bill,
        'fish_room_cheep_spawns': collect('flying_cheep_spawn'),
        'fish_room_cheep_stomp_or_applied_bounce': fish,
        'pipe_entry_hooks': pipes,
        'area_transition_hooks': collect('initialize_area', 'area_resources_set', 'parse_destination'),
        'third_room_and_ending_nearby_terrain': terrain,
        'after_frame_contact_neighborhood': samples,
        'axe_handler_hooks': axe,
        'hook_counts': dict(sorted(counts.items())),
        'unowned_hook_counts': dict(sorted(unowned_by_site.items())),
        'r000_after_frame_reference': R000,
        'donor_elapsed_frames': {
            '8-2-control_to_8-3-control': elapsed(first, '8-2-control', '8-3-control'),
            'fish-room-control_to_water-control': elapsed(first, 'fish-room-control', 'water-control'),
        },
    }
    return result
