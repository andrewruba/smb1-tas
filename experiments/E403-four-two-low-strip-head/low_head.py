#!/usr/bin/env python3
"""Bound lower first head contacts at the second stock 4-2 strip."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E399-four-two-second-strip-head"))
import head
import recover


TICKS, CAP = 16, 40
FIRST, LAST_RESET = head.FIRST, head.LAST_RESET
MIN_HEAD, MAX_HEAD = 856 * TICKS, 904 * TICKS - 1
LOW = (126, 127, 132)
MAX_MOVES, MAX_LAYER = 12_000_000, 175_000


def profiles():
    completed, count = {}, 0
    for launch, cls, held in product(head.LAUNCHES, (25, 16, 0), range(1, 36)):
        count += 1
        samples = []
        for age, vertical in enumerate(head.setup.arcade(cls, held)):
            y, vy, *_ = vertical
            date = launch + age
            if vy >= 0 or y < min(LOW) or date > LAST_RESET:
                break
            if y <= 141:
                samples.append((date, vertical))
        eligible = [index for index, (date, vertical) in enumerate(samples)
                    if vertical[0] in LOW and head.setup.START_X + CAP * (date - FIRST) >= MIN_HEAD]
        if eligible:
            interval = tuple(samples[:eligible[-1] + 1])
            completed.setdefault(interval, dict(launch=launch, speed_class=cls, hold=held))
    return count, completed


def terrain_check(tiles):
    # A dry first jump from Y176 has no second-strip head or side sample
    # above Y141 in numerical coordinates. Row 208 is its initial floor.
    assert all(tiles[x, y] == 0 for x in head.COLUMNS for y in (160, 176, 192))
    assert all(tiles[x, 208] == 0x54 for x in range(800, 897, 16))
    assert [tiles[x, 144] for x in range(848, 929, 16)] == [0, 0xC0, 0xC1, 0xC0, 0, 0]


def motion_step(prior, speed):
    x, _, moving, camera, timer = prior
    next_x = x + speed
    moving = (1 if speed > 0 else -1) if speed else moving
    scroll, relative = next_x // TICKS - x // TICKS, x // TICKS - camera
    timer = max(0, timer - 1)
    if timer == 0 and scroll > 0 and relative >= 80:
        camera += scroll if relative >= 112 else max(1, scroll - 1)
    return next_x, speed, moving, camera, timer


def side_response(px, y, tiles, moving, foot):
    def solid(x, y):
        return tiles[x & ~15, y & ~15] != 0

    if foot and y <= 127 and (solid(px + 3, y + 32) or solid(px + 12, y + 32)):
        return moving
    if solid(px + 2, y + 24):
        return -1
    if solid(px + 13, y + 24):
        return 1
    return 0


def reset(motion, response):
    x, speed, moving, camera, timer = motion
    if response and response * speed >= 0:
        return x - response * TICKS, 0, moving, camera, 16
    return motion


def heads(tiles, skip, move_limit):
    profile_count, candidates = profiles()
    counts, roots, by_height, caps = Counter(), {}, Counter(), []

    def receipt():
        return dict(profiles=profile_count, distinct_intervals=len(candidates), counts=counts,
                    caps=caps, by_height=by_height, distinct_heads=len(roots))

    ordered = sorted(candidates.items(), key=lambda item: (item[0][-1][0], item[0][-1][1][0]))
    for samples, context in ordered[skip:]:
        counts["started_profiles"] += 1
        start, end = samples[0][0] - 1, samples[-1][0]
        lower = MIN_HEAD - CAP * (end - start)
        upper = head.setup.START_X + CAP * (start - FIRST)
        active = {(x, raw, moving, max(698, x // TICKS - 112), 0)
                  for x in range(lower, upper + 1) for raw in range(-CAP, CAP + 1)
                  for moving in ((1 if raw > 0 else -1,) if raw else (-1, 1))}
        counts["highest_layer"] = max(counts["highest_layer"], len(active))
        for date, vertical in samples:
            y, _, force, fraction, up, down, player = vertical
            following = set()
            min_x = MIN_HEAD - CAP * (end - date)
            for prior in sorted(active):
                raw = prior[1]
                for speed in range(max(-CAP, raw - 2), min(CAP, raw + 2) + 1):
                    if counts["moves"] == move_limit:
                        caps.append(dict(context, date=date, reason="movement"))
                        return roots, receipt()
                    counts["moves"] += 1
                    before = motion_step(prior, speed)
                    x, _, moving, _, _ = before
                    if x < min_x:
                        continue
                    px = x // TICKS
                    tile = tiles[(px + 8) & ~15, (y + 18) & ~15]
                    if tile and y % 16 >= 4:
                        if y not in LOW or not MIN_HEAD <= x <= MAX_HEAD:
                            counts["earlier_or_other_head"] += 1
                            continue
                        corrected = reset(before, side_response(px, y, tiles, moving, foot=True))
                        counts["head_transitions"] += 1
                        for bumped_vy in (0, 1):
                            v = y, bumped_vy, force, fraction, up, down, player
                            key = date, corrected, v
                            if key not in roots:
                                by_height[y] += 1
                                roots[key] = dict(context, head_frame=date, pre_x=x / TICKS, pre_raw=speed,
                                                  pre_timer=prior[4], camera=corrected[3], head_y=y,
                                                  post_x=corrected[0] / TICKS, post_raw=corrected[1],
                                                  post_timer=corrected[4], bumped_vy=bumped_vy)
                        continue
                    corrected = reset(before, side_response(px, y, tiles, moving, foot=False))
                    if corrected[0] >= min_x and date < end:
                        following.add(corrected)
            counts["highest_layer"] = max(counts["highest_layer"], len(following))
            if len(following) > MAX_LAYER:
                caps.append(dict(context, date=date, reason="width"))
                return roots, receipt()
            active = following
            if not active:
                break
        counts["completed_profiles"] += 1
    return roots, receipt()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--remaining", action="store_true")
    args = parser.parse_args()
    controls, tiles = head.controls_and_tiles()
    terrain_check(tiles)
    native, witnessed, _, observed, observation = recover.observe()
    pinned = recover.pin_receipts(native, witnessed)
    assert min(row["after"]["vertical"][0] for row in observed.values()) == 133
    skip, move_limit, reference = 0, MAX_MOVES, {}
    if args.remaining:
        path = Path(__file__).with_name("evidence-first.json")
        prior = json.loads(path.read_text())
        assert prior["checked_controls"] == json.loads(json.dumps(controls)) and prior["E399_pins"] == pinned
        first = prior["first"]
        assert first["counts"]["moves"] == MAX_MOVES and not first["distinct_heads"] and first["caps"]
        skip, move_limit = first["counts"]["completed_profiles"], 52_000_000
        assert (skip, first["distinct_intervals"]) == (105, 392)
        reference = dict(first_receipt_sha256=head.geo.digest(path), previously_completed=skip)
    roots, first = heads(tiles, skip, move_limit)
    print(f"First head comparison: {len(roots):,} states, {first['counts']['moves']:,} moves", file=sys.stderr, flush=True)
    context = {str(index): row for index, row in enumerate(roots.values())}
    result = recover.screen({key: str(index) for index, key in enumerate(roots)}, tiles) if roots else None
    if result:
        result["best"]["head"] = context[result["best"].pop("episode")]
    print(json.dumps(dict(checked_controls=controls, E399_pins=pinned, E399_observed_heads=observation["observed_heads"],
                          first=first, continuation=result, **reference), indent=2))


if __name__ == "__main__":
    main()
