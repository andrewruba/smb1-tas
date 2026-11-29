#!/usr/bin/env python3
"""Read pinned 8-3 observations and calculate ordinary stock actor reach."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
SOURCE = 'external/smb1-disassembly/src/prg.asm'
ENEMIES = 'external/smb1-disassembly/src/levels/enemies.asm'
BASELINE = 'local/experiments/E025/fresh-r000-001'
TRACE = f'{BASELINE}/trace.csv'
COLUMNS = f'{BASELINE}/columns.csv'
ENDING = 'experiments/E268-eight-three-no-firework-return/evidence.json'
PINS = {
    SOURCE: '01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137',
    ENEMIES: '6757f4541c62467555302e26135faad42ef2ecc4ae6a267b29ad20c52615efe2',
    TRACE: '558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c',
    COLUMNS: '4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477',
    ENDING: '7451584fce4674086f07b2d987b19c7f9bc778bb5e4859217e97314212726fa6',
}
START, GRAB, TIMER = 13122, 14658, 14929
SIXTEENTHS = 16
RUN, WALK, SHELL, BRO = 40, 8, 48, 4


def records():
    block = (ROOT / ENEMIES).read_text().split('E_GroundArea2:', 1)[1]
    block = block.split('$ff', 1)[0]
    bytes_ = [int(value, 16) for value in re.findall(r'\$([0-9a-f]{2})', block)]
    page = 0
    page_selected = False
    actors = []
    offset = 0
    while offset < len(bytes_):
        position, data = bytes_[offset:offset + 2]
        row = position & 15
        if data & 128 and not page_selected:
            page += 1
            page_selected = True
        if row == 15 and not page_selected:
            page = data & 63
            page_selected = True
        elif row < 14:
            actors.append(dict(id=data & 63, x=page * 256 + (position & 240),
                               encoded_y=row * 16, offset=offset))
        if row != 15:
            page_selected = False
        offset += 3 if row == 14 else 2
    return actors


def world_x(row, page, position):
    return 256 * int(row[page]) + int(row[position])


def player(row):
    return dict(x=world_x(row, 'x_page', 'x') + int(row['x_sub']) / 256,
                y=int(row['y']), raw_x=int(row['speed']),
                y_speed=(int(row['y_speed']) + 128) % 256 - 128,
                force=int(row['force']), facing=int(row['facing']), state=int(row['state']),
                camera=world_x(row, 'camera_page', 'camera_x'))


def actor(row, slot):
    return dict(id=int(row[f'enemy_id{slot}']), active=int(row[f'enemy_flag{slot}']),
                x=world_x(row, f'enemy_page{slot}', f'enemy_x{slot}'),
                y=int(row[f'enemy_y{slot}']), state=int(row[f'enemy_state{slot}']))


def checkpoints():
    with (ROOT / TRACE).open(newline='') as stream:
        rows = {int(row['frame']): row for row in csv.DictReader(stream)
                if START <= int(row['frame']) <= GRAB}
    assert len(rows) == GRAB - START + 1
    assert player(rows[START])['x'] == 40 and player(rows[START])['camera'] == 0
    assert all(int(row['visit']) == 13 for row in rows.values())
    assert not any(actor(row, slot)['active'] and actor(row, slot)['id'] == 2
                   for row in rows.values() for slot in range(6))
    assert actor(rows[13925], 1) == dict(id=0, active=1, x=2192, y=184, state=0)
    assert int(rows[13926]['enemy_speed1']) == 248
    assert actor(rows[13983], 1)['state'] == 0
    assert player(rows[13984])['y_speed'] == -4
    shell = dict(id=0, active=1, x=2163, y=184, state=4)
    assert all(actor(rows[frame], 1) == shell for frame in range(13984, 14063))
    assert actor(rows[14063], 1)['active'] == 0
    assert actor(rows[14231], 2) == dict(id=5, active=1, x=2960, y=184, state=0)
    assert actor(rows[14300], 2)['x'] == 2975
    assert actor(rows[14310], 2)['state'] == 32 and actor(rows[14340], 2)['active'] == 0
    assert actor(rows[14103], 0) == dict(id=13, active=1, x=2696, y=160, state=0)
    return {frame: dict(player=player(rows[frame]), slot=slot, actor=actor(rows[frame], slot))
            for frame, slot in ((13925, 1), (13984, 1), (14000, 1), (14062, 1),
                                (14063, 1), (14103, 0), (14231, 2), (14300, 2),
                                (14310, 2), (14340, 2))}


def floor_facts():
    with (ROOT / COLUMNS).open(newline='') as stream:
        tiles = {int(row['world_column']) * 16: bytes.fromhex(row['tiles_hex'])
                 for row in csv.DictReader(stream) if row['visit'] == '13'}
    assert all(tiles[x][-2:] == b'\x00\x00' for x in (2048, 2064))
    assert all(tiles[x][-2:] == b'\x54\x54' for x in range(2080, 3152, 16))
    assert all(tiles[x][:-2] == bytes(len(tiles[x]) - 2) for x in range(2080, 2688, 16))
    assert all(tiles[x][-2:] == b'\x00\x00' for x in range(3152, 3328, 16))
    assert tiles[3328][-2:] == b'\x54\x54'
    assert tiles[2016][7:11] == b'\x12\x14\x14\x14'
    assert tiles[2688][8:11] == b'\x12\x14\x14'
    assert tiles[2704][8:11] == b'\x13\x15\x15'
    assert tiles[3424][10] == 0x61
    return dict(earlier_gap=[2048, 2079], flat_floor=[2080, 2687],
                pipe=[2688, 2719], final_gap=[3152, 3327], shaft=[3414, 3417])


def ceil_div(n, d):
    return (n + d - 1) // d


def earliest_load(x):
    # Camera X + 303 can reach the record. Ordinary scrolling needs at least 80
    # pixels of player separation. Grant running cap from the entrance.
    return START + ceil_div((x - 303 + 80 - 40) * SIXTEENTHS, RUN)


def reach_bounds():
    koopa_birth = earliest_load(2192)
    bro_birth = earliest_load(2960)
    bro_max_x = 2960 + (BRO * (GRAB - bro_birth + 1) + 15) / SIXTEENTHS
    mario_bro_overlap = int(bro_max_x) + 12 - 3 + 15 / SIXTEENTHS

    # A westbound actor's X+8 underfoot probe first enters the gap at X2071.9375.
    gap_threshold = 2072 * SIXTEENTHS - 1
    walking_drop = koopa_birth + ceil_div(2192 * SIXTEENTHS - gap_threshold, WALK) - 1
    mario_overlap = 2071 + 14 - 3 + 15 / SIXTEENTHS
    # Grant Mario X2083 (above the exact overlap) and an instant low-state setup.
    walking_shaft = walking_drop + ceil_div((3414 - 2083) * SIXTEENTHS, RUN)

    # Grant an immediate kick when Mario can be east of the left-moving Koopa,
    # skipping the first stomp, separation and vertical feasibility. Waiting
    # to kick cannot improve this arrival because walking is slower than kicking.
    for frame in range(koopa_birth, GRAB + 1):
        koopa = 2192 * SIXTEENTHS - WALK * (frame - koopa_birth + 1)
        mario = 40 * SIXTEENTHS + RUN * (frame - START)
        if mario // SIXTEENTHS > koopa // SIXTEENTHS:
            break
    hypothetical_west_drop = frame + ceil_div(koopa - gap_threshold, SHELL) - 1

    # A stock Y184 shell checks its feet before its first falling update. With
    # zero initial Y motion, force 61 adds ten pixels by the tenth falling
    # update, before the vertical cap can affect the first low sample.
    first_low_age = next(age for age in range(1, 16) if 61 * age * (age - 1) // 512 >= 10)
    # The prior -3 step can first cross the foot threshold as far west as 2069.
    # Fall bit 6 then limits horizontal movement to 1.5 pixels per update.
    first_pipe_age = ceil_div((2069 - 2048) * SIXTEENTHS + 1, SHELL // 2)
    assert first_low_age < first_pipe_age

    # An east kick requires Mario at or left of the shell's integer X. Grant
    # equal integer X, every fractional pair and continuous max speed on both.
    # A shell's lead grows by half a pixel per update and leaves the inclusive
    # 11-integer-pixel overlap. With initial lead >= -15/16 and overlap <12,
    # no update at or beyond 26 can qualify.
    last_east_overlap = max(
        age for age in range(26) for shell_sub in range(SIXTEENTHS)
        for player_sub in range(SIXTEENTHS)
        if (shell_sub + SHELL * age) // SIXTEENTHS
        <= (player_sub + RUN * age) // SIXTEENTHS + 11
    )
    assert GRAB + 1 + 237 + 33 == TIMER
    return dict(
        theoretical_birth=dict(koopa=koopa_birth, hammer_bro=bro_birth),
        hammer_bro=dict(max_x_at_deadline=bro_max_x, max_mario_overlap_x=mario_bro_overlap,
                        max_ordinary_rise_updates=ceil_div(3 * 256, 30),
                        max_x_at_end_of_rise=mario_bro_overlap + ceil_div(3 * 256, 30) * 2.5),
        floor_shell=dict(greatest_integer_x_before_pipe_reversal=2674,
                         greatest_mario_overlap_x=2685.9375,
                         max_x_at_end_of_rise=2685.9375 + ceil_div(4 * 256, 30) * 2.5),
        west_walking=dict(first_gap=walking_drop, latest_possible_initial_mario_x=mario_overlap,
                          relaxed_mario_x_at_deadline=2083 + (GRAB - walking_drop) * 2.5,
                          earliest_shaft=walking_shaft),
        west_shell=dict(earliest_relaxed_kick=frame, earliest_relaxed_gap=hypothetical_west_drop,
                        falling_updates_to_y194=first_low_age,
                        earliest_west_pipe_probe_age=first_pipe_age,
                        max_uninterrupted_east_overlap_updates=last_east_overlap,
                        hypothetical_east_shell_only_updates_to_x3395=ceil_div(
                            (3395 - 2072) * SIXTEENTHS, SHELL)),
    )


def main():
    for name, expected in PINS.items():
        assert sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    inventory = records()
    assert [(item['id'], item['x']) for item in inventory if item['id'] != 5] == [
        (14, 480), (14, 1488), (0, 2192)]
    assert inventory[-1] == dict(id=5, x=2960, encoded_y=176, offset=26)
    evidence = dict(pins=PINS, start=START, last_conditional_grab=GRAB, timer_deadline=TIMER,
                    inventory=inventory, archive=checkpoints(), geometry=floor_facts(),
                    relaxed_bounds=reach_bounds(), new_emulator_runs=0)
    print(json.dumps(evidence, indent=2))


if __name__ == '__main__':
    main()
