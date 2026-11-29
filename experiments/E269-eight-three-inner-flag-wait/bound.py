#!/usr/bin/env python3
"""Bound the remaining clock-242 waits on the continuous inner floor."""

from itertools import product
import json
import re

import inside


SOURCE = inside.ROOT / "external/smb1-disassembly/src/prg.asm"
SHAFT = 3414 * 16
MAX_CHANGE = 2


def tile(x, y):
    return inside.physics.tile(x - inside.OFFSET, y)


def travel_to_speed(speed):
    return sum(range(speed, 0, -MAX_CHANGE))


def height_profiles(caches):
    heights, speeds = [set() for _ in range(4)], [set() for _ in range(4)]
    for cache in caches:
        for suffix in product((False, True), repeat=3):
            y, force, fraction, previous_a = 176, 0, 0, False
            speed, gravity, falling = inside.physics.jump_profile(cache)
            for index, held in enumerate((True, *suffix)):
                if speed >= 0 or not (held and previous_a) and (176 - y) % 256 >= 1:
                    gravity = falling
                y, speed, force, fraction = inside.physics.move_y(y, speed, force, fraction, gravity)
                heights[index].add(y)
                speeds[index].add(speed)
                previous_a = held
    return list(map(sorted, heights)), list(map(sorted, speeds))


def check_tiles():
    for x in range(3411, 3416):
        assert (tile(x + 3, 208), tile(x + 12, 208)) == (0x54, 0x54)
        assert (tile(x + 2, 200), tile(x + 13, 200)) == (0, 0x61)
    # A westward path can leave the wait corridor during its bounded jump.
    # There is no terrain that can bump the head or correct to the east.
    for x, y in product(range(3406, 3414), (172, 168, 164)):
        assert tile(x + 8, y + 18) == tile(x + 2, y + 24) == 0
    for x in range(3406, 3414):
        assert tile(x + 13, 164 + 24) in (0, 0x25)
        assert not 6 <= x % 16 < 10
    assert tile(3414 + 13, 164 + 24) == 0x25


def bound():
    text = SOURCE.read_text()
    match = re.search(r"^FrictionData:\s*\.db ([^\n]*)", text, re.MULTILINE)
    assert match
    maximum_adder = 2 * max(int(value, 16) for value in re.findall(r"\$([0-9a-f]+)", match[1]))
    assert (maximum_adder + 255) // 256 == MAX_CHANGE
    check_tiles()
    first_pass = json.loads((inside.HERE / "first-pass.json").read_text())
    roots = {}
    for name in inside.CASES:
        _, start, checks = inside.control(name)
        assert start.movement.speed == 0 and start.movement.cache == 1
        x = start.movement.x16 + inside.OFFSET * 16
        available = x - 3411 * 16
        maximum_cache = max(speed for speed in range(41) if travel_to_speed(speed) <= available)
        assert maximum_cache == 13
        heights, speeds = height_profiles(range(maximum_cache + 1))
        assert heights == [[172], [168], [164], [160, 161]]
        assert max(max(s) for s in speeds) < 0

        # As long as the post-wait root is retained, a raw nonpositive
        # speed loses at least one tick on every grounded update.
        waited = inside.FIRST_JUMP - inside.BRANCH - 1
        before_jump = x - waited
        through_grab = before_jump + sum(MAX_CHANGE * step for step in range(1, 4))
        assert through_grab < SHAFT
        assert all(layer["max_wait_cache"] is None or layer["max_wait_cache"] <= maximum_cache
                   for layer in first_pass[name]["layers"])
        roots[name] = dict(archive=checks, start_x=x / 16, inside_ticks=available,
                           max_cache=maximum_cache, first_launch=inside.FIRST_JUMP,
                           prior_waits=waited, best_x_at_y164=through_grab / 16,
                           short_pixels=(SHAFT - through_grab) / 16,
                           rising_y_by_update=heights, rising_speed_by_update=speeds,
                           first_pass_advances=first_pass[name]["layers"][-1]["advances"])
    return dict(source_sha256=inside.physics.digest(SOURCE),
                first_pass_sha256=inside.physics.digest(inside.HERE / "first-pass.json"),
                maximum_raw_change=MAX_CHANGE, friction_adder=maximum_adder,
                minimum_wait_displacement_ticks=1, roots=roots, direct_grab_possible=False)


if __name__ == "__main__":
    print(json.dumps(bound(), indent=2))
