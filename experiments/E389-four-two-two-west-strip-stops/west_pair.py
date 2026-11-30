#!/usr/bin/env python3
"""Bound an ordinary pair of westward camera stops on the X864 strip."""

from collections import Counter
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
E382 = EXPERIMENTS / "E382-four-two-second-strip-restart"
E383 = EXPERIMENTS / "E383-four-two-separate-strip-holds"
sys.path.insert(0, str(E382))
import restart


PIXEL, CAP = 16, 40
FIRST, BRIDGE = 6921, 6982
START, PACE_GOAL = 810 * PIXEL + 9, 911 * PIXEL + 10
MAX_PAIRS, MAX_CHECKS = 250_000, 2_000_000
FIRST_PROBE = 851 * PIXEL
LAST_RIGHT_SIDE = 862 * PIXEL - 1
FIRST_FOOT = 852 * PIXEL
LAST_FOOT = 909 * PIXEL - 1
WEST_CLEAR = FIRST_FOOT - 1


def project_displacement(updates):
    return restart.restart(0, updates)


def verified_gaps(prior):
    last_loss = prior["last_restart_loss_ticks"]
    max_loss = prior["maximum_pace_loss_ticks"]
    held = project_displacement(15)
    assert (last_loss, max_loss, held) == (418, 823, 221)
    gaps = []
    for n in range(1, 16):
        travel = project_displacement(n)
        offset = 113 * PIXEL - 1 - 2 * PIXEL + travel + held
        loss = n * CAP - travel + 2 * PIXEL + last_loss
        if offset >= 132 * PIXEL and loss <= max_loss:
            gaps.append(n)
    assert gaps == [11, 12, 13, 14]
    return gaps


def terrain_and_fresh_jump(tiles, gaps):
    reach = project_displacement(max(gaps))
    left = (FIRST_PROBE - PIXEL - reach) // PIXEL
    right = (LAST_RIGHT_SIDE - PIXEL + reach) // PIXEL
    head_columns = sorted({(x + 8) & ~15 for x in range(left, right + 1)})
    side_columns = sorted({(x + dx) & ~15 for x in range(left, right + 1) for dx in (2, 13)})
    assert 749 < left <= right < 739 + 239
    assert right < 909 and all(tiles[x, 128] == 0 for x in side_columns)

    checks = 0
    earliest_valid_y = None
    heads = []
    stand_foot = []
    for cls in (25, 16, 0):
        for held in range(1, 36):
            for age, (sample_y, speed, *_) in enumerate(restart.approach.arcade(cls, held), 1):
                if age >= max(gaps):
                    break
                # ProcJumping resets the vertical fraction. The short
                # dry prefix can be translated from Y176 to Y112.
                y = sample_y - 64
                checks += 1
                if y >= 117:
                    earliest_valid_y = min(age, earliest_valid_y or age)
                if speed >= 0 and 112 <= y <= 116:
                    stand_foot.append((cls, held, age, y))
                if speed < 0 and y >= 16 and y % 16 >= 4:
                    row = (y + 18) & ~15
                    for x in head_columns:
                        checks += 1
                        if tiles[x, row] != 0:
                            heads.append((cls, held, age, x, row))
    return dict(checked_x_interval=[left, right], head_columns=head_columns, side_columns=side_columns,
                fresh_jump_updates=max(gaps) - 1, checks=checks,
                earliest_fresh_jump_y117=earliest_valid_y, fresh_jump_head_candidates=heads,
                fresh_jump_shallow_candidates=stand_foot)


def west_probe(y, descending):
    if descending and 117 <= y <= 127:
        return "deep foot", FIRST_FOOT, LAST_FOOT
    if 120 <= y <= 135:
        return "right side", FIRST_PROBE, LAST_RIGHT_SIDE
    return None


def screen(gaps):
    counts = Counter()
    loose, dry_winners, shallow_winners = [], [], []
    shallow_best = None
    for cls, launch, arc, holds in restart.profiles():
        counts["profiles"] += 1
        approach_cap = CAP if cls == 25 else 24
        initial_limit = START + (launch - FIRST - 1) * CAP
        for i, (y, falling) in enumerate(arc):
            first_frame = launch + i
            if falling or not 120 <= y <= 135 or first_frame + gaps[0] > BRIDGE - 22:
                continue
            first_limit = min(LAST_RIGHT_SIDE, initial_limit + (i + 1) * approach_cap)
            if first_limit < FIRST_PROBE:
                continue
            for n in gaps:
                second_frame = first_frame + n
                if second_frame > BRIDGE - 22:
                    continue
                prior_feet, shallow_ages = [], []
                for age, (sample_y, sample_falling) in enumerate(arc[i + 1:i + n], 1):
                    counts["vertical_checks"] += 1
                    if sample_falling and 112 <= sample_y <= 127:
                        prior_feet.append(age)
                        if sample_y <= 116:
                            shallow_ages.append(age)
                vertical_probe = None
                if i + n < len(arc):
                    recontact_y, recontact_falling = arc[i + n]
                    vertical_probe = west_probe(recontact_y, recontact_falling)
                for camera in range(739, first_limit // PIXEL - 112 + 1):
                    counts["pair_checks"] += 1
                    assert counts["pair_checks"] <= MAX_PAIRS and counts["vertical_checks"] <= MAX_CHECKS
                    first_x = min(first_limit, (camera + 113) * PIXEL - 1) - PIXEL
                    gate = max((camera + 133) * PIXEL - project_displacement(15),
                               PACE_GOAL + PIXEL - project_displacement(BRIDGE - second_frame))
                    assert gate >= FIRST_FOOT
                    context = dict(launch_class=cls, launch=launch, hold=holds, first_stop=first_frame,
                                   first_y=y, camera=camera, second_stop=second_frame, gap=n,
                                   largest_first_stop_x=first_x / PIXEL, minimum_second_pre_x=gate / PIXEL)
                    if vertical_probe is not None:
                        name, minimum, maximum = vertical_probe
                        pre_x = min(maximum, first_x + project_displacement(n))
                        if prior_feet:
                            last_foot = prior_feet[-1]
                            loose_x = min(pre_x, WEST_CLEAR + CAP * (n - last_foot))
                            tight_x = min(pre_x, WEST_CLEAR + project_displacement(n)
                                          - project_displacement(last_foot))
                        else:
                            last_foot = None
                            loose_x = tight_x = pre_x
                        if loose_x >= max(gate, minimum):
                            row = dict(**context, probe=name, second_y=recontact_y,
                                       last_earlier_foot=None if last_foot is None else first_frame + last_foot,
                                       cap_second_pre_x=loose_x / PIXEL, stock_second_pre_x=tight_x / PIXEL)
                            loose.append(row)
                            if tight_x >= max(gate, minimum):
                                dry_winners.append(row)
                    for age in shallow_ages:
                        counts["vertical_checks"] += 1
                        if first_x + project_displacement(age) < FIRST_FOOT:
                            continue
                        # Leaving the west edge takes another update.
                        # Grant zero raw and no need for vertical fall.
                        west_x = WEST_CLEAR + project_displacement(n - age - 1)
                        row = dict(**context, shallow=first_frame + age,
                                   earliest_departure=first_frame + age + 1,
                                   west_runoff_pre_x=west_x / PIXEL, margin_ticks=west_x - gate)
                        if shallow_best is None or row["margin_ticks"] > shallow_best["margin_ticks"]:
                            shallow_best = row
                        if west_x >= gate:
                            shallow_winners.append(row)
    assert counts["profiles"] == 693 and counts["vertical_checks"] <= MAX_CHECKS
    return dict(**counts, admissible_gaps=gaps, cap_recovery_rows=loose,
                same_arc_qualifiers=dry_winners, shallow_west_best=shallow_best,
                shallow_west_qualifiers=shallow_winners)


def report():
    controls, tiles = restart.controls_and_terrain()
    geometry = restart.approach.geometry
    e383 = restart.read_json(E383 / "evidence.json")
    local_prg = restart.ROOT / "external/smb1-disassembly/src/prg.asm"
    assert e383["controls"]["prg_sha256"] == geometry.digest(local_prg)
    assert e383["controls"]["west_stop"]["first_unlocked_frame"] == 6954
    gaps = verified_gaps(e383["pace"])
    standing = terrain_and_fresh_jump(tiles, gaps)
    result = screen(gaps)
    assert standing["checks"] + result["vertical_checks"] <= MAX_CHECKS
    return dict(controls=controls, e383_sha256=geometry.digest(E383 / "evidence.json"),
                standing=standing, screen=result)


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
