#!/usr/bin/env python3
"""Check the first low strip head geometry without requiring a camera state."""

from collections import Counter, defaultdict
from functools import cache
import json
from pathlib import Path

from low_head import CAP, FIRST, LOW, MAX_HEAD, MIN_HEAD, TICKS, head, profiles, terrain_check


WEST, EAST = 800 * TICKS, 928 * TICKS - 1
MAX_TRANSITIONS, MAX_TILE_CHECKS = 1_500_000, 4_000_000


def interval(low, high):
    assert WEST <= low <= high + 1 <= EAST + 1
    return ((1 << (high - WEST + 1)) - 1) ^ ((1 << (low - WEST)) - 1)


def window():
    current = Path(__file__).resolve().parent
    first, second = (current / f"evidence-{label}.json" for label in ("first", "second"))
    initial, next_pass = (json.loads(path.read_text()) for path in (first, second))
    assert next_pass["first_receipt_sha256"] == head.geo.digest(first)
    assert not initial["first"]["distinct_heads"] and not next_pass["first"]["distinct_heads"]
    assert initial["checked_controls"] == next_pass["checked_controls"]
    total = next_pass["previously_completed"] + next_pass["first"]["counts"]["completed_profiles"]
    assert total == 238
    return total, dict(first=head.geo.digest(first), second=head.geo.digest(second))


def compare(tiles, earlier):
    count, samples = profiles()
    ordered = sorted(samples.items(), key=lambda item: (item[0][-1][0], item[0][-1][1][0]))
    tallies, possible = Counter(), []
    physical_head = interval(MIN_HEAD, MAX_HEAD)

    @cache
    def masks(y):
        ceiling, left_side, right_side = 0, 0, 0
        for px in range(WEST // TICKS, (EAST + 1) // TICKS):
            bits = interval(px * TICKS, px * TICKS + TICKS - 1)
            tallies["terrain_checks"] += 3
            assert tallies["terrain_checks"] <= MAX_TILE_CHECKS
            if y % 16 >= 4 and tiles[(px + 8) & ~15, (y + 18) & ~15]:
                ceiling |= bits
            if tiles[(px + 2) & ~15, (y + 24) & ~15]:
                left_side |= bits
            elif tiles[(px + 13) & ~15, (y + 24) & ~15]:
                right_side |= bits
        return ceiling, left_side, right_side

    for index, (vertical, context) in enumerate(ordered):
        start, end = vertical[0][0] - 1, vertical[-1][0]
        low, high = MIN_HEAD - CAP * (end - start), head.setup.START_X + CAP * (start - FIRST)
        if low > high:
            tallies["complete_intervals"] += 1
            continue
        seed = interval(low, high)
        active = {(raw, -1 if raw < 0 else 1): seed for raw in range(-CAP, CAP + 1)}
        active[0, -1] = seed
        for date, pose in vertical:
            y = pose[0]
            at_least = MIN_HEAD - CAP * (end - date)
            accepted = interval(at_least, EAST)
            moved = defaultdict(int)
            for (raw, moving), positions in active.items():
                for speed in range(max(-CAP, raw - 2), min(CAP, raw + 2) + 1):
                    tallies["position_transitions"] += 1
                    assert tallies["position_transitions"] <= MAX_TRANSITIONS
                    direction = (1 if speed > 0 else -1) if speed else moving
                    motion = positions << speed if speed >= 0 else positions >> -speed
                    moved[speed, direction] |= motion & accepted
            mask_head, mask_left, mask_right = masks(y)
            following = defaultdict(int)
            for (speed, moving), positions in moved.items():
                if y in LOW:
                    contact = positions & mask_head & physical_head
                    if contact:
                        assert index >= earlier
                        tallies["low_head_position_signs"] += contact.bit_count()
                        possible.append(dict(context, interval=index + 1, frame=date, y=y, raw=speed, moving=moving,
                                             pre_x_range=[(WEST + (contact & -contact).bit_length() - 1) / TICKS,
                                                          (WEST + contact.bit_length() - 1) / TICKS]))
                continuing = positions & ~mask_head
                east = continuing & mask_left if speed <= 0 else 0
                west = continuing & mask_right if speed >= 0 else 0
                if east or west:
                    corrected = ((east << TICKS) | (west >> TICKS)) & accepted
                    following[0, moving] |= corrected
                following[speed, moving] |= continuing & ~(east | west)
            active = {key: positions for key, positions in following.items() if positions}
            if not active:
                break
        tallies["complete_intervals"] += 1
    return dict(profiles=count, intervals=len(ordered), checked_previous=earlier, counts=tallies, possible=possible)


def main():
    earlier, receipts = window()
    _, tiles = head.controls_and_tiles()
    terrain_check(tiles)
    print(json.dumps(dict(prior_receipts=receipts, **compare(tiles, earlier)), indent=2))


if __name__ == "__main__":
    main()
