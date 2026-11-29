#!/usr/bin/env python3
"""Bound direct running jumps into the first 4-2 brick strip."""

from functools import cache
from itertools import product
from pathlib import Path
import json
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E317-four-two-variable-corner-jump"))
from jump import gravity

sys.path.insert(0, str(ROOT / "experiments/E320-four-two-fast-release-source"))
import carry


ARCHIVE = ROOT / "local/experiments"
FIRST, LAST = 6896, 6923
LAUNCHES = range(6897, 6903)
CEILING, SIDE = 793 * 16 - 1, 798 * 16
GROUND = 765 * 16 - 1
CAP = 40
CONTROLS = (
    ("E179-four-two-stacked-strip-crest", "west-camera-stop", "fceux-west-001", 6898, 6914),
    ("E218-four-two-first-strip-coast", "west-camera-coast", "fceux-hold-001", 6899, 6915),
)
VERTICAL = (0xCE, 0x9F, 0x433, 0x416, 0x709, 0x70A, 0x1D)


def terrain(ram):
    tiles = {}
    for x, y in product(range(736, 833, 16), range(32, 177, 16)):
        column = x // 16 % 32
        base = 0x500 if column < 16 else 0x5D0
        tiles[x, y] = ram[base + column % 16 + y - 32]
    return tiles


def probe(tiles, x16, y, falling):
    x = x16 // 16

    def tile(dx, dy):
        return tiles[(x + dx) & ~15, (y + dy) & ~15]

    if not falling and y % 16 >= 4 and tile(8, 18):
        return "head"
    if falling and (foot := tile(3, 32) or tile(12, 32)):
        return "deep" if foot == 0xC0 and 53 <= y <= 63 else "foot"
    if tile(2, 24):
        return "left"
    if tile(13, 24):
        return "right"
    return "air"


def arc(launch, held, last):
    jump = (112, *gravity.leap(25)[1:])
    for frame in range(launch, last + 1):
        jump = gravity.fall(jump, frame < launch + held)
        yield frame, jump


def continue_feet(tiles, later, pre_x):
    x = pre_x - 16  # The first deep foot ejects the incoming rightward run west.
    feet = 0
    for frame, (y, speed, *_) in later:
        before = x - 1 if feet == 0 else x
        hit = probe(tiles, before, y, speed >= 0)
        if hit != "deep":
            if 64 <= y <= 71 and hit in ("left", "right"):
                return feet, dict(frame=frame, y=y, x_ticks=before, feet_after_stop=feet,
                                  side=hit, margin_ticks=before - SIDE)
            return feet, None
        x = before + 16
        feet += 1
    return feet, None


def check_control(samples, tiles, launch, stop):
    support = next(f for f in range(stop + 1, max(samples)) if samples[f][0x1d] == 0)
    profile = tuple(arc(launch, 11, support - 1))
    validated = 0
    for frame, motion in profile:
        if frame in samples:
            ram = samples[frame]
            y, raw, *rest = (ram[address] for address in VERTICAL)
            assert (y, carry.signed(raw), *rest) == motion, (frame, motion)
            assert bool(ram[0x6fc] & 128) == (frame < launch + 11) and ram[0x706] == 1
            validated += 1
    for frame, ram in samples.items():
        if FIRST <= frame < stop:
            assert ram[0x723] == ram[0x3a1] == ram[0x785] == 0 and ram[0x755] == 112, frame
    camera = carry.camera(samples[stop])
    pre_x = carry.x16(samples[stop]) + 16
    assert pre_x // 16 - camera == 112
    y, speed, *_ = dict(profile)[stop]
    assert (probe(tiles, pre_x, y, speed >= 0), samples[stop][0x490], samples[stop][0x785]) == ("deep", 254, 16)
    feet, handoff = continue_feet(tiles, profile[stop - launch + 1:], pre_x)
    side = handoff["frame"]
    correction = 16 if handoff["side"] == "left" else -16
    assert carry.x16(samples[side]) == handoff["x_ticks"] + correction, (side, handoff)
    for index in range(1, feet + 1):
        ram = samples[stop + index]
        assert (carry.x16(ram), carry.camera(ram), ram[0x490], ram[0x785], ram[0x57]) == (
            pre_x - 17 + 16 * index, camera, 253, 16, 0), stop + index
    return dict(vertical_updates=validated, lower_support=support, first_contact=stop,
                camera=camera, pre_contact_x_ticks=pre_x, handoff=handoff)


def controls():
    saved = []
    for label, stem, archive, launch, stop in CONTROLS:
        movie = ROOT / "experiments" / label / "candidates" / f"{stem}.fm2"
        samples, digest = carry.pin_samples(movie, ARCHIVE / label[:4] / archive)
        saved.append((label[:4], movie, samples, digest, launch, stop))
    root = saved[1][2][FIRST]
    assert (carry.x16(root), carry.camera(root), root[0xCE], root[0x57], root[0x1D]) == (11969, 636, 112, 40, 0)
    tiles = terrain(root)
    assert set(tiles.values()) == {0, 0x52, 0xC0}
    assert [tiles[x, 144] for x in (736, 752, 768)] == [0x52, 0x52, 0]
    evidence = {}
    for label, movie, samples, digest, launch, stop in saved:
        assert all(terrain(ram) == tiles for frame, ram in samples.items() if FIRST <= frame <= LAST)
        evidence[label] = dict(trace_sha256=digest, movie_sha256=carry.digest(movie), launch=launch,
                               **check_control(samples, tiles, launch, stop))
    return tiles, carry.x16(root), evidence


def precontact_steps(positions):
    # The union of forward ranges has equivalent geometry for a shared X.
    previous = -1
    for start in positions:
        end = min(start + CAP, CEILING)
        yield from range(max(start, previous + 1), end + 1)
        previous = end


def distinct_arcs(launch):
    profiles = {}
    for held in range(1, 33):
        profile = tuple(arc(launch, held, LAST))
        profiles.setdefault(profile, []).append(held)
    return profiles.items()


def screen(tiles, start_x):
    moves = states = contacts = foot_updates = 0
    results = []

    @cache
    def precontact(positions, y, falling):
        nonlocal moves, states
        clear, deep = [], []
        for x16 in precontact_steps(positions):
            moves += 1
            hit = probe(tiles, x16, y, falling)
            if hit in ("air", "left"):
                # Grant any left-side sample that a forward step can pass.
                clear.append(x16)
            elif hit == "deep":
                deep.append(x16)
        states += len(clear) + len(deep)
        return tuple(clear), tuple(deep)

    for launch in LAUNCHES:
        start = tuple(range(start_x, min(GROUND, start_x + CAP * (launch - FIRST - 1)) + 1))
        for samples, holds in distinct_arcs(launch):
            positions, best, first_contacts = start, None, 0
            for index, (frame, (y, speed_y, *_)) in enumerate(samples):
                if not positions or y > 63 and speed_y >= 0:
                    break
                positions, new_contacts = precontact(positions, y, speed_y >= 0)
                first_contacts += len(new_contacts)
                contacts += len(new_contacts)
                for x16 in new_contacts:
                    feet, handoff = continue_feet(tiles, samples[index + 1:], x16)
                    moves += feet
                    foot_updates += feet
                    if handoff is not None:
                        key = handoff["margin_ticks"], -handoff["frame"], x16
                        if best is None or key > best[0]:
                            best = key, dict(first_frame=frame, first_y=y, pre_contact_x_ticks=x16,
                                             camera=x16 // 16 - 112, **handoff)
                assert moves <= 6_000_000 and states <= 250_000, (moves, states)
            results.append(dict(launch=launch, holds=holds, contacts=first_contacts,
                                best=best[1] if best is not None else None))
    best = sorted((r for r in results if r["best"] is not None),
                  key=lambda r: (-r["best"]["margin_ticks"], r["best"]["frame"], r["launch"]))
    return dict(profiles=len(results), moves=moves, retained_states=states, first_contacts=contacts,
                later_foot_updates=foot_updates, passing_profiles=sum(r["best"]["margin_ticks"] >= 0 for r in best),
                profiles_with_contact=sum(r["contacts"] != 0 for r in results), best=best[:8])


def main():
    tiles, start_x, pinned = controls()
    print(json.dumps(dict(controls=pinned, screen=screen(tiles, start_x)), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
