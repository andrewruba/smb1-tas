#!/usr/bin/env python3
"""Screen the fast 4-2 approach with ordered source-pipe probes."""

from collections import Counter
from functools import cache
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E320 = ROOT / 'experiments/E320-four-two-fast-release-source'
E222 = ROOT / 'experiments/E222-four-two-post-bridge-stop'
E317 = ROOT / 'experiments/E317-four-two-variable-corner-jump'
sys.path[:0] = [str(E320), str(E222), str(E317)]
import audit
import carry
from jump import gravity


FIRST, LAST = 7148, 7160
PIXEL, CAP, CAMERA = 16, 40, 1216
MOUTH = 1348 * PIXEL
MAX_ADVANCES = 2_000_000
VERTICAL = (0xCE, 0x9F, 0x433, 0x416, 0x709, 0x70A, 0x1D)
COLUMNS = range(1312, 1376, 16)
ROWS = range(32, 225, 16)


def terrain(ram):
    return {(x, y): audit.tile(ram, x, y) for x, y in product(COLUMNS, ROWS)}


def vstate(ram):
    y, y_speed, *rest = (ram[address] for address in VERTICAL)
    return y, carry.signed(y_speed), *rest


def state(ram):
    assert (ram[0x754], ram[0x3A1], ram[0x723]) == (1, 0, 0)
    assert ram[0x755] >= 112
    return (carry.x16(ram), carry.camera(ram), carry.signed(ram[0x57]),
            ram[0x45], ram[0x785], vstate(ram))


@cache
def vertical_options(vertical):
    if vertical[-1] == 0:
        y, _, _, dummy, ascent, descent, _ = vertical
        options = [(y, 0, 0, dummy, ascent, descent, 0)]
        for speed_class in (0, 16, 25):
            jump = y, *gravity.leap(speed_class)[1:]
            options.append(gravity.fall(jump, True))
        return tuple(options)
    # Grant an A hold or release independently. The recurrence itself keeps
    # the falling force once selected, and the falling state uses it directly.
    down = gravity.fall(vertical, False)
    up = gravity.fall(vertical, True) if vertical[-1] == 1 else down
    return (up, down) if up != down else (down,)


@cache
def horizontal_options(raw):
    options = set(range(max(-CAP, raw - 2), min(CAP, raw + 2) + 1))
    if raw > 24:
        options.update((22, 23, 24))
    elif raw < -24:
        options.update((-24, -23, -22))
    if abs(raw) <= 10:
        options.update((-2, -1, 0, 1, 2))
    return tuple(sorted(options))


def collision_model(tiles):
    def at(x, y):
        return tiles.get((x & ~15, y & ~15), 0)

    @cache
    def probes(x, y, speed_y, moving):
        if y >= 0xCF:
            return 0, False, False, False, 255
        head = speed_y < 0 and y >= 16 and y % 16 >= 4 and at(x + 8, y + 18)
        if head:
            speed_y = 1
        left_foot, right_foot = at(x + 3, y + 32), at(x + 12, y + 32)
        support = (left_foot or right_foot) and speed_y >= 0
        # Deep feet exit before checking either side. Positive movement uses
        # collision kind 1 for the west correction; kind 2 can push east.
        if support and y % 16 >= 5:
            return (-1 if moving == 1 else 1), False, False, head, 255 ^ moving
        pipe = support and (left_foot, right_foot) == (0x10, 0x11)
        if support:
            y &= ~15
        if 8 <= y < 208:
            if at(x + 2, y + 24):
                return 1, bool(support), pipe, head, 253
            if at(x + 13, y + 24):
                return -1, bool(support), pipe, head, 254
        return 0, bool(support), pipe, head, 255

    def resolve(x, raw, moving, vertical):
        y, speed_y, force, dummy, ascent, descent, player_state = vertical
        shove, ground, pipe, head, mask = probes(x // PIXEL, y, speed_y, moving)
        # A sign-incompatible side sample still clears the collision bit.
        if (shove == -1 and raw < 0) or (shove == 1 and raw > 0):
            shove = 0
        if ground:
            y, speed_y, force, player_state = y & ~15, 0, 0, 0
        elif head:
            speed_y = 1
        if not ground and player_state == 0:
            player_state = 2
        return shove, (y, speed_y, force, dummy, ascent, descent, player_state), pipe, mask

    return resolve


def check_pair(before, after, resolve):
    x, cam, _, moving, timer, vertical = state(before)
    new_x, new_cam, speed, new_moving, new_timer, new_v = state(after)
    potential_launch = bool(after[0x6FC] & 0x80 and not before[0x0D] & 0x80)
    options = vertical_options(vertical)
    if vertical[-1] == 0 and not potential_launch:
        options = options[:1]
    elif vertical[-1] == 0:
        options = options[1:]
    for raw in horizontal_options(carry.signed(before[0x57])):
        incoming = x + raw
        candidate_moving = 1 if raw > 0 else 2 if raw < 0 else moving
        if raw == 0 and vertical[-1] == 0 and abs(carry.signed(before[0x57])) <= 10:
            candidate_moving = new_moving  # grounded skid sets the facing-held direction
        if candidate_moving != new_moving:
            continue
        next_timer = max(0, timer - 1)
        next_camera = cam + (0 if next_timer else max(0, incoming // PIXEL - x // PIXEL))
        if next_camera != new_cam:
            continue
        for vertical in options:
            shove, candidate_v, pipe, mask = resolve(incoming, raw, candidate_moving, vertical)
            actual = (incoming + PIXEL * shove, 0 if shove else raw, 16 if shove else next_timer,
                      candidate_v, mask)
            expected = new_x, speed, new_timer, new_v, after[0x490]
            if actual == expected:
                return shove, pipe
    raise AssertionError((carry.pose(0, before), carry.pose(1, after), vstate(before), vstate(after)))


def controls():
    for name, checksum in audit.GAME_SOURCE.items():
        assert carry.digest(audit.GAME_DIR / name) == checksum
    receipt = carry.load(E320 / 'evidence.json')
    controls = {}
    for label, (stem, stamp) in {
        'nearest': ('closest-camera', 'closest-camera'),
        'earliest': ('earliest-distinct-entry', 'earliest-distinct-entry'),
    }.items():
        movie = E320 / 'candidates' / f'{stem}.fm2'
        samples, sha = carry.pin_samples(movie, carry.LOCAL / 'E320' / f'fceux-{stamp}-001')
        controls[label] = movie, samples, sha
    tiles = terrain(controls['nearest'][1][FIRST])
    assert all(tiles[(x, 144)] == 0 for x in COLUMNS)
    assert [tiles[(x, 160)] for x in COLUMNS] == [0, 0, 0x10, 0x11]
    assert [tiles[(x, 176)] for x in COLUMNS] == [0, 0, 0x14, 0x15]
    assert [tiles[(x, 192)] for x in COLUMNS] == [0, 0, 0x14, 0x15]
    assert [tiles[(x, 208)] for x in COLUMNS] == [0x54] * 4
    resolve = collision_model(tiles)
    report = {}
    for label, (movie, samples, sha) in controls.items():
        frames = [frame for frame in range(FIRST + 1, LAST + 1) if carry.live(samples[frame])]
        assert all(terrain(samples[frame]) == tiles for frame in frames)
        for frame in frames:
            check_pair(samples[frame - 1], samples[frame], resolve)
        latch_checks = [frame for frame in range(FIRST + 1, LAST + 1)
                        if carry.live(samples[frame - 1]) and samples[frame][0x0E] == 3]
        for frame in latch_checks:
            assert check_pair(samples[frame - 1], samples[frame], resolve) == (0, True)
        report[label] = dict(checked=len(frames), latch_checks=latch_checks,
                             movie_sha256=carry.digest(movie), trace_sha256=sha)
    for index, parent in enumerate(receipt['pipes']['selected'], 1):
        folder = carry.LOCAL / 'E320' / f'entry-{index:02d}'
        saved = carry.load(folder / 'run.json')
        trace = folder / 'trace.csv'
        assert carry.digest(trace) == saved['outputs_sha256'][trace.name]
        assert saved['hashes_sha256']['movie'] == parent['sha256']
        last, bins, count = {}, Counter(), 0
        for name, frame, ram in carry.observed(folder):
            previous = last.get(name)
            last[name] = frame, ram
            if not FIRST < frame <= LAST or previous is None or not carry.live(ram):
                continue
            # Check all archived actual west/east corrections while small.
            if ram[0x785] != 16:
                continue
            assert previous[0] == frame - 1 and terrain(ram) == tiles
            shove, pipe = check_pair(previous[1], ram, resolve)
            assert shove
            assert not pipe
            bins[shove] += 1
            count += 1
        report[f'entry-{index:02d}'] = dict(checked=count, corrections=dict(sorted(bins.items())),
                                           trace_sha256=carry.digest(trace))
    return resolve, tiles, report


def archive_roots(tiles):
    receipts = carry.load(E320 / 'evidence.json')['pipes']['batches']
    roots, reports = {}, []
    for index, expected in enumerate(receipts, 1):
        folder = carry.LOCAL / 'E320' / f'pipes-{index:02d}'
        receipt = carry.load(folder / 'run.json')
        trace = folder / 'trace.csv'
        digest = carry.digest(trace)
        assert digest == receipt['outputs_sha256'][trace.name] == expected['trace_sha256']
        parent = ROOT / expected['parent']
        assert carry.digest(parent) == receipt['hashes_sha256']['movie']
        total, viable = 0, 0
        for name, frame, ram in carry.observed(folder):
            if frame != FIRST or name == 'baseline':
                continue
            total += 1
            x, camera = carry.x16(ram), carry.camera(ram)
            if not (carry.live(ram) and x + CAP * (LAST - FIRST) >= MOUTH and camera <= CAMERA
                    and ram[0x750:0x752] == bytes((47, 0))):
                continue
            assert terrain(ram) == tiles
            viable += 1
            movie = folder / 'candidates' / f'{name}.fm2'
            assert carry.digest(movie) == receipt['candidate_sha256'][movie.name]
            roots.setdefault(state(ram), str(movie.relative_to(ROOT)))
        assert total == expected['trials']
        reports.append(dict(batch=folder.name, checked=total, viable=viable, trace_sha256=digest))
    return roots, reports


@cache
def future_reach(raw, remaining):
    if not remaining:
        return 0
    speed = min(CAP, raw + 2)
    # Positive running speed can at most increase by two. Grant a free
    # east correction every frame as the alternative, with its speed reset.
    return max(speed + future_reach(speed, remaining - 1),
               PIXEL + future_reach(0, remaining - 1))


def screen(roots, resolve):
    states = dict(roots)
    counts, first_pushes, qualifying = [], Counter(), []
    closest, advances = None, 0
    for frame in range(FIRST + 1, LAST + 1):
        outgoing, remaining = {}, LAST - frame
        for (x, camera, raw, moving, timer, vertical), parent in states.items():
            next_timer = max(0, timer - 1)
            verticals = vertical_options(vertical)
            for step in horizontal_options(raw):
                incoming = x + step
                next_camera = camera + (0 if next_timer else max(0, incoming // PIXEL - x // PIXEL))
                if next_camera > CAMERA:
                    continue
                directions = (1,) if step > 0 else (2,) if step < 0 else (moving,)
                if step == 0 and vertical[-1] == 0 and abs(raw) <= 10:
                    directions = (1, 2)  # Grant either facing at a low-speed skid.
                for sample, direction in product(verticals, directions):
                    advances += 1
                    if advances > MAX_ADVANCES:
                        return dict(complete=False, exceeded_on=frame, advances=MAX_ADVANCES, layers=counts,
                                    first_pushes=sorted(first_pushes.items()), qualifying=qualifying,
                                    closest_top_support=closest)
                    shove, next_v, pipe, _ = resolve(incoming, step, direction, sample)
                    if next_v[0] == 128 and next_v[-1] == 0:
                        pose = incoming, -next_camera
                        if closest is None or pose > (closest['x_ticks'], -closest['camera']):
                            closest = dict(frame=frame, x_ticks=incoming, camera=next_camera,
                                           y=sample[0], speed=step, parent=parent)
                    if pipe:
                        qualifying.append(dict(frame=frame, x_ticks=incoming, camera=next_camera,
                                               y=sample[0], speed=step, edited_parent=parent))
                    after = incoming + shove * PIXEL
                    speed = step if shove == 0 else 0
                    if shove and not timer:
                        first_pushes[frame, shove] += 1
                    if remaining and after + future_reach(max(0, speed), remaining) >= MOUTH:
                        key = after, next_camera, speed, direction, 16 if shove else next_timer, next_v
                        outgoing.setdefault(key, parent)
        counts.append(dict(frame=frame, positions=len(outgoing), cumulative_advances=advances))
        states = outgoing
    return dict(complete=True, advances=advances, layers=counts, qualifying=qualifying,
                closest_top_support=closest,
                first_pushes=[dict(frame=frame, direction=direction, attempts=n)
                              for (frame, direction), n in sorted(first_pushes.items())])


def main():
    resolve, tiles, controls_report = controls()
    roots, sources = archive_roots(tiles)
    result = dict(controls=controls_report, source_hashes=audit.GAME_SOURCE,
                  source_batches=sources, distinct_origins=len(roots),
                  roots=[dict(x_ticks=x, camera=camera, speed=raw, moving=moving, timer=timer,
                              vertical=vertical, parent=parent)
                         for (x, camera, raw, moving, timer, vertical), parent in roots.items()],
                  screen=screen(roots, resolve))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
