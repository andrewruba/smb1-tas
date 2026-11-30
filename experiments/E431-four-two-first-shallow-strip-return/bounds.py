#!/usr/bin/env python3
"""Check the shallow strip return with stock probes and favorable motion bounds."""

from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
sys.path.insert(0, str(EXPERIMENTS / "E416-four-two-first-deep-strip-reset"))
import exact


D, G = exact.deep, exact.G
PIXEL = 16
CAP = 40
FIRST, BRIDGE = 6921, 6982
FLOOR_X = 810 * PIXEL + 9
PACE = 911 * PIXEL + 10
CAMERA_GOAL = 132 * PIXEL
LAND_Y, STRIP_X, STRIP_END = 112, 864, 912
FOOT_LEFT, FOOT_RIGHT, SIDE_LEFT, SIDE_RIGHT, HEAD_X = 3, 12, 2, 13, 8
DEEP_Y, SIDE_Y = 117, 120
DRY_FALL_MAX, FRICTION_MAX, TIMER = 144, 456, 16
CLASSES = ((25, "running", 5, 40, 144), (16, "medium", 4, 30, 96),
           (0, "slow", 4, 32, 112))


def archived_controls(counts):
    names = "fast-descent", "fast-far-floor"
    movies = [EXPERIMENTS / "E130-four-two-shelf-descent/candidates" / f"{name}.fm2" for name in names]
    folders = [f"E130/fceux-{name}-001" for name in names]
    descent, upper = (exact.pinned(label, movie) for label, movie in zip(folders, movies))

    def sample(rows, frame):
        row = rows[frame]
        measured = G.observed(row)
        measured.update(state=row[0x1D], cache=row[0x700], y_dummy=row[0x416])
        counts["observations"] += 1
        return measured

    f6920, root = sample(descent, 6920), sample(descent, FIRST)
    assert (f6920["x"], f6920["y"], f6920["state"]) == (808.0625, 173, 1)
    assert (root["x"], root["y"], root["state"], root["speed"], root["cache"], root["camera"], root["timer"]) == (
        FLOOR_X / PIXEL, 176, 0, CAP, CAP, 698, 0)
    shallow, jump, bridge = (sample(upper, frame) for frame in (6939, 6960, BRIDGE))
    assert (shallow["x"], shallow["y"], shallow["state"], shallow["speed"], shallow["camera"], shallow["timer"]) == (
        855.5625, 112, 0, 40, 743, 0)
    assert (jump["x"], jump["y"], jump["state"]) == (908.0625, 107, 1)
    assert (bridge["x"], bridge["speed"], bridge["offset"]) == (963.0625, 40, 112)

    _, _, _, descent_inputs = G.h.read_movie(movies[0])
    _, _, _, high_inputs = G.h.read_movie(movies[1])
    assert descent_inputs[:FIRST] == high_inputs[:FIRST]
    a_mask = G.h.button_mask(".......A")
    a_rows = [f for f in range(FIRST + 1, 6964) if high_inputs[f - 1][1] & a_mask]
    launch = min(a_rows)
    first_hold = next(f - launch for f in range(launch, 6960) if f not in a_rows)
    assert launch == FIRST + 1
    assert a_rows == list(range(launch, launch + first_hold)) + list(range(6960, 6964))

    source = exact.ROOT / "external/smb1-disassembly/src/prg.asm"
    e423 = D.restart.read_json(EXPERIMENTS / "E423-four-two-late-first-deep-strip-reset/evidence.json")
    source_digest = G.digest(source)
    assert source_digest == e423["controls"]["prg_sha256"]
    indexes = tuple(product(range(784, 945, 16), range(32, 225, 16)))

    def tile(row, x, y):
        col = x // 16 % 32
        base = 0x500 if col < 16 else 0x5D0
        return row[base + col % 16 + y - 32]

    tiles = {key: tile(descent[FIRST], *key) for key in indexes}
    for frame in (6939, 6940, 6959, 6960):
        counts["terrain"] += len(tiles)
        assert all(tile(upper[frame], *key) == value for key, value in tiles.items())
    assert [tiles[x, 144] for x in range(832, 913, 16)] == [0, 0, 0xC0, 0xC1, 0xC0, 0]
    assert all(tiles[x, 128] == 0 for x in range(832, 945, 16))
    assert all(not any(tiles[x, y] for y in (64, 80, 96, 112, 128, 144, 160, 176, 192))
               for x in (832, 848))
    assert all(tiles[x, y] == 0xC0 for x, y in product((800, 816), (80, 144)))
    assert all(tiles[x, 208] == 0x54 for x in range(784, STRIP_END, 16))
    assert tiles[STRIP_END, 208] == 0
    assert (LAND_Y + 24) & ~15 == 128
    counts["terrain"] += len(indexes)

    return dict(source_sha256=source_digest,
                traces={label: G.digest(exact.LOCAL / label / "trace.csv") for label in folders},
                movies={name: G.digest(movie) for name, movie in zip(names, movies)},
                checkpoints={6920: f6920, FIRST: root, 6939: shallow, 6960: jump, BRIDGE: bridge},
                observed_first_launch=launch, observed_first_a_updates=first_hold,
                terrain_cells=len(tiles), stock_upper_bricks=[864, 880, 896])


def apex_envelope(counts):
    rows = {}
    for _, label, rise_speed, ascent, descent in CLASSES:
        possible = []
        for updates in range(1, 18):
            counts["apex"] += 1
            remaining = max(0, 256 * rise_speed - ascent * updates)
            if remaining > (descent - ascent) * updates:
                continue
            travel = -256 * rise_speed * updates + ascent * updates * (updates - 1) // 2
            for weight in range(updates):
                counts["apex"] += 1
                addition = min(remaining, descent - ascent)
                travel += weight * addition
                remaining -= addition
            assert remaining == 0
            possible.append((176 + travel // 256, updates, travel))
        minimum, updates, travel = min(possible)
        rows[label] = dict(minimum_y=minimum, updates=updates, vertical_displacement=travel / 256)
    assert {label: row["minimum_y"] for label, row in rows.items()} == {
        "running": 117, "medium": 130, "slow": 129}
    return rows


def profile_check(controls, counts):
    minimum_foot_x = (STRIP_X - FOOT_RIGHT) * PIXEL
    horizon = 6939
    hits = []
    for (cached, label, *_), launch, hold in product(CLASSES, range(FIRST + 1, horizon + 1), range(1, 36)):
        for age, (y, vy, *_) in enumerate(D.restart.approach.arcade(cached, hold), 1):
            frame = launch + age - 1
            if frame > horizon:
                break
            counts["stock_profiles"] += 1
            cap = FLOOR_X + CAP * (frame - FIRST)
            if LAND_Y <= y < DEEP_Y and vy >= 0 and cap >= minimum_foot_x:
                hits.append(dict(frame=frame, launch=launch, class_name=label, a_updates=hold, probe_y=y))
    assert hits and min(row["frame"] for row in hits) == horizon
    observed_launch = controls["observed_first_launch"]
    observed_hold = controls["observed_first_a_updates"]
    assert any((row["frame"], row["launch"], row["class_name"], row["a_updates"]) ==
               (horizon, observed_launch, "running", observed_hold) for row in hits)
    return dict(earliest_shallow=horizon, cap_first_reaches_foot=FIRST + steps(minimum_foot_x - FLOOR_X),
                hits=hits)


def steps(distance):
    return (distance + CAP - 1) // CAP


def restart_envelope(counts):
    updates = BRIDGE - FIRST
    widths = [[0] for _ in range(256)]
    for phase in range(256):
        for age in range(1, updates + 1):
            counts["restart"] += 1
            raw = min(CAP, (phase + FRICTION_MAX * age) // 256)
            widths[phase].append(widths[phase][-1] + raw)
    best = widths[-1]
    assert all(x <= y for positions in widths for x, y in zip(positions, best))
    runway = next(age for age in range(1, updates + 1) if best[age] - best[age - 1] == CAP)
    assert runway == 22
    loss = runway * CAP - best[runway]
    assert (loss, best[TIMER - 1]) == (418, 221)

    # Player rightward scroll uses the prior relative X, and emits all
    # integer carry at or above X112. Check the edge before that regime.
    for offset, moved in product(range(113), range(-3, 4)):
        counts["scroll"] += 1
        scroll = 0 if moved <= 0 or offset < 80 else moved - int(moved >= 2 and offset < 112)
        assert offset + moved - scroll <= 112

    minimum_gaps = {}
    for sign, correction in (("west", -PIXEL), ("east", PIXEL)):
        post = 113 * PIXEL - 1 + correction
        needed = CAMERA_GOAL - post - best[TIMER - 1]
        minimum = (needed + PIXEL - 1) // PIXEL
        # Grant the ideal one-pixel correction or two raw units of ordinary
        # acceleration on each of these moves after the initial raw zero.
        assert 0 < minimum <= 8 and 2 * minimum <= PIXEL
        minimum_gaps[sign] = minimum
    final_reset = BRIDGE - runway
    return dict(raw40_runway=runway, last_reset=final_reset, held_restart=best[TIMER - 1] / PIXEL,
                recovery_loss=loss / PIXEL, recovery_loss_ticks=loss,
                minimum_gap=minimum_gaps,
                last_first_reset={sign: final_reset - value for sign, value in minimum_gaps.items()})


def exits(earliest, restart, counts):
    final = restart["last_reset"]
    east_depart = (STRIP_END - FOOT_LEFT) * PIXEL
    east_limit = FLOOR_X + CAP * (final - FIRST)
    assert east_limit < east_depart
    west_depart = (STRIP_X - FOOT_RIGHT) * PIXEL - 1
    post_west = west_depart + CAP - PIXEL

    # A normal ground departure has no vertical movement. The next frame
    # is the first fall, with zero speed and momentum and any stored dummy.
    def maximum_height(initial, velocity, dummy, updates):
        counts["exit_heights"] += 1
        displacement = velocity * updates * 256 + DRY_FALL_MAX * updates * (updates - 1) // 2
        return initial + (displacement + dummy) // 256

    first_foot_age = next(n for n in range(1, 18) if maximum_height(LAND_Y, 0, 255, n) >= DEEP_Y)
    first_side_age = next(n for n in range(1, 18) if maximum_height(LAND_Y, 0, 255, n) >= SIDE_Y)
    west_foot = earliest + 1 + first_foot_age
    assert first_foot_age == 5 and first_side_age > first_foot_age
    assert maximum_height(LAND_Y, 0, 255, first_foot_age - 1) == 116
    assert west_foot == 6945
    required_chain = restart["minimum_gap"]["west"]
    west_bridge = post_west + CAP * (BRIDGE - west_foot) - required_chain * (CAP - PIXEL) - restart["recovery_loss_ticks"]
    assert west_bridge == round(909.3125 * PIXEL) < PACE

    # This combines the weakest possible fresh rise with the strongest
    # fall coefficient on every move. Fresh A starts with dummy zero.
    second_foot_age = next(n for n in range(1, 31) if maximum_height(LAND_Y, -4, 0, n) >= DEEP_Y)
    assert max(maximum_height(LAND_Y, -4, 0, n) for n in range(1, second_foot_age)) == 115
    first_a_foot = earliest + second_foot_age
    assert second_foot_age == 17 and first_a_foot > max(restart["last_first_reset"].values())

    neighbor_end = 832
    top_lip = west_depart + 1
    neighbor_head = (neighbor_end - HEAD_X) * PIXEL - 1
    head_date = earliest + steps(top_lip - neighbor_head)
    return_at_deadline = neighbor_head + PIXEL + CAP * (final - head_date)
    assert return_at_deadline < (STRIP_X - SIDE_RIGHT) * PIXEL
    neighbor_side = (neighbor_end - SIDE_LEFT) * PIXEL - 1
    side_or_deep_date = earliest + steps(top_lip - neighbor_side)
    side_post = neighbor_side + PIXEL
    # Three updates from raw zero each move at most one pixel, even
    # granting arbitrary one-pixel east corrections. Give cap after them.
    neighbor_bridge = side_post + CAP * (BRIDGE - side_or_deep_date) - 3 * (CAP - PIXEL)
    assert side_or_deep_date == 6948 and neighbor_bridge == round(911.4375 * PIXEL) < PACE

    return dict(east_runoff=dict(first_departure_x=east_depart / PIXEL, absolute_x_on_6960=east_limit / PIXEL),
                west_runoff=dict(latest_departure_x=west_depart / PIXEL, first_deep_frame=west_foot,
                                 first_side_height_frame=earliest + 1 + first_side_age,
                                 greatest_pre_reset_x=(post_west + PIXEL) / PIXEL,
                                 greatest_post_reset_x=post_west / PIXEL, bridge_x_upper=west_bridge / PIXEL,
                                 bridge_deficit=(PACE - west_bridge) / PIXEL),
                fresh_a=dict(earliest_launch=earliest + 1, first_deep_frame=first_a_foot,
                             first_deep_moves=second_foot_age, best_last_first_reset=max(restart["last_first_reset"].values())),
                neighbor=dict(earliest_head=head_date, greatest_head_x=neighbor_head / PIXEL,
                              highest_return_x_on_6960=return_at_deadline / PIXEL,
                              earliest_reset=side_or_deep_date, maximum_post_reset_x=side_post / PIXEL,
                              bridge_x_upper=neighbor_bridge / PIXEL,
                              bridge_deficit=(PACE - neighbor_bridge) / PIXEL), qualifying_projections=0)


def report():
    counts = Counter()
    controls = archived_controls(counts)
    launch = dict(optimistic_apex=apex_envelope(counts), stock_profiles=profile_check(controls, counts))
    restart = restart_envelope(counts)
    cases = exits(launch["stock_profiles"]["earliest_shallow"], restart, counts)
    assert counts.total() <= 200_000
    return dict(controls=controls, earliest_support=launch, restart=restart, exits=cases,
                checks=dict(counts), total_checks=counts.total())


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
