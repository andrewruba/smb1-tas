#!/usr/bin/env python3
"""Check the first inward contact with the west bank of the original 4-2 gap."""

from collections import defaultdict
from functools import cache
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E378-four-two-ceiling-rebound-gap"))
import refine


gap = refine.gap
upper = refine.rebound.upper
PIXEL, FIRST, LAST = 16, 6775, 6794
WEST, EAST = 384 * PIXEL, 512 * PIXEL
GAP_START, GAP_END = 461 * PIXEL, 468 * PIXEL
MAX_GAP = 113 * PIXEL + 15
ADVANCES, WIDTH = 40_000_000, 500_000
DOMAIN = (1 << (EAST - WEST)) - 1


def segment(first, last):
    return ((1 << (last - first)) - 1) << (first - WEST)


def shift(positions, raw):
    return (positions << raw) & DOMAIN if raw >= 0 else positions >> -raw


def xmax(positions):
    return WEST + positions.bit_length() - 1


def controls():
    rows, trace = gap.carry.pin_samples(upper.MOVIE, upper.TRACE)
    assert gap.carry.digest(upper.MOVIE) == upper.MOVIE_SHA
    checked = {frame: rows[frame] for frame in range(FIRST, LAST + 1)}
    measured, proof = gap.measure(FIRST, upper.MOVIE, trace, checked)
    root = measured[1]
    assert (root.x / PIXEL, root.y, root.motion[0], root.camera, root.timer) == (445.5625, 112, 40, 333, 0)
    assert proof["control_moves"] == LAST - FIRST
    for frame, expected in ((6782, (463.0625, 112, 2)), (6784, (468.0625, 112, 0))):
        player = gap.shelf.observed(rows[frame])
        assert (player.x / PIXEL, player.y, player.state) == expected

    def metatile(x, y, ram):
        column = x // PIXEL
        base = 0x500 if column % 32 < 16 else 0x5D0
        return ram[base + column % 16 + (y & ~15) - 32]

    columns = range(384, 528, PIXEL)
    tiles = {(x, y): metatile(x, y, rows[FIRST]) for x in columns for y in (128, 144, 160)}
    assert all(metatile(x, y, ram) == value for ram in checked.values() for (x, y), value in tiles.items())
    assert all(tiles[x, 144] in (0x52, 0x5A) for x in range(384, 464, PIXEL))
    assert tuple(tiles[x, 144] for x in (448, 464, 480)) == (0x5A, 0, 0x52)
    assert set(tiles.values()) <= {0, 0x52, 0x5A}
    return root, tiles, proof


def movement(previous):
    raw = set(range(max(-40, previous - 2), min(40, previous + 2) + 1))
    if abs(previous) >= 24:
        raw.add(24 if previous > 0 else -24)
    if abs(previous) < 11:
        raw.update(range(-2, 3))
    return tuple(sorted(raw))


MOTION = {raw: movement(raw) for raw in range(-40, 41)}


def geometry(tiles, y, x):
    def column(dx, dy):
        tile = (x + dx) & ~15, (y + dy) & ~15
        return tile[0] if tiles[tile] else None

    foot = column(3, 32)
    if foot is None:
        foot = column(12, 32)
    if foot is not None and y % 16 >= 5:
        return "deep", foot, None
    if foot is not None:
        y &= ~15
    left = column(2, 24)
    if left is not None:
        return "left", left, y if foot is not None else None
    right = column(13, 24)
    if right is not None:
        return "right", right, y if foot is not None else None
    return "open", None, y if foot is not None else None


def compare(root, tiles):
    reach = 40 * (LAST - FIRST)
    assert WEST <= root.x - reach and root.x + reach < EAST
    phases = {upper.fall_samples(112, 0, 0, frac, 144, LAST - FIRST) for frac in range(256)}
    height_by_age = {age: sorted({arc[age - 1] for arc in phases if arc[age - 1] < 136})
                     for age in range(1, LAST - FIRST + 1)}
    first_gap = segment(GAP_START, GAP_END)
    west_bank = segment(WEST, GAP_START)

    @cache
    def bands(height):
        masks = defaultdict(int)
        for x in range(WEST, EAST, PIXEL):
            masks[geometry(tiles, height, x // PIXEL)] |= segment(x, x + PIXEL)
        return masks

    active = {(None, root.motion[0]): 1 << (root.x - WEST)}
    evidence, stats = [], []
    moves = 0
    limit = None
    for frame in range(FIRST + 1, LAST + 1):
        incoming = defaultdict(int)
        for (departure, previous), positions in active.items():
            moves += positions.bit_count() * len(MOTION[previous])
            if moves > ADVANCES:
                limit = dict(frame=frame, reason="movement limit")
                break
            for raw in MOTION[previous]:
                incoming[departure, raw] |= positions
        if limit:
            break
        following = defaultdict(int)
        contacts = {}
        for (departure, raw), positions in incoming.items():
            moved = shift(positions, raw)
            if departure is None:
                following[None, raw] |= moved & west_bank
                following[frame, raw] |= moved & first_gap
                continue
            for y in height_by_age[frame - departure]:
                for (kind, x_tile, support_y), positions_at_y in bands(y).items():
                    before = positions_at_y & moved
                    if not before:
                        continue
                    inward = raw <= 0 and kind in ("deep", "left")
                    if inward and x_tile == 448:
                        post = xmax(before) + PIXEL
                        previous = contacts.get(kind)
                        if previous is None or post > previous[0]:
                            contacts[kind] = post, dict(y=y, raw=raw, departure=departure)
                    if kind == "deep" or (kind == "left" and raw <= 0) or (kind == "right" and raw >= 0):
                        continue
                    if support_y == 112:
                        following[None, raw] |= before & west_bank
                    elif support_y is None:
                        following[departure, raw] |= before
        active = {key: bits for key, bits in following.items() if bits}
        states = sum(bits.bit_count() for bits in active.values())
        stats.append(dict(frame=frame, states=states, total_moves=moves))
        for kind, (x, example) in sorted(contacts.items()):
            evidence.append(dict(frame=frame, contact=kind, max_post_x=x / PIXEL, example=example))
        if states > WIDTH:
            limit = dict(frame=frame, reason="layer limit")
            break
    return evidence, dict(transitions=moves, peak=max(row["states"] for row in stats), checked_layers=len(stats), limit=limit,
                          profile_count=len(phases), archived_fall_heights=height_by_age)


def main():
    root, tiles, verified = controls()
    contacts, screened = compare(root, tiles)
    projection = refine.Projection()
    proof = refine.envelope.screen(6790, refine.envelope.START_X["deep or held floor"], refine.envelope.MOVES)
    assert projection.reset(6843 - 6790, refine.envelope.START_GAP) / PIXEL == proof["greatest_x"] - 468.9375
    for row in contacts:
        forward = projection.reset(6843 - row["frame"], MAX_GAP)
        row["best_joined_x"] = row["max_post_x"] + forward / PIXEL if forward != refine.NONE else None
        row["passes"] = forward != refine.NONE and row["best_joined_x"] >= 564.125
    late = (462 * PIXEL + 15 + refine.forward(0, 6843 - (LAST + 1))) / PIXEL
    assert late < 564.125
    print(json.dumps(dict(control=verified, comparison=screened, contacts=contacts, first_late_bound=late,
                          relaxation=dict(initial_gap=MAX_GAP / PIXEL, states=projection.states,
                                          reset_checks=projection.reset_checks, limited=projection.limited)), indent=2))


if __name__ == "__main__":
    main()
