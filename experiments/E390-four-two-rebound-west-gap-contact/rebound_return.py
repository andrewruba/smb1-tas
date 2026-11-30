#!/usr/bin/env python3
"""Bound a first inward west-bank correction after the upper 4-2 rebound."""

import argparse
from collections import Counter, defaultdict
from functools import cache
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
sys.path.insert(0, str(EXPERIMENTS / "E380-four-two-west-gap-inward-contact"))
import west_bank as west


refine, upper = west.refine, west.upper
carry, shelf = refine.carry, refine.shelf
FIRST, LAST_LAUNCH, LAST = 6758, 6777, 6794
PIXEL, MAX_RAW = 16, 40
CLASSES = (("standing", -4, 32, 112, 0, 15), ("walking", -4, 30, 96, 16, 24),
           ("running", -5, 40, 144, 25, 40))
ADVANCES, WIDTH = 15_000_000, 200_000


def vertical_once(y, speed, force, fraction, gravity):
    whole, fraction = divmod(fraction + force, 256)
    y += speed + whole
    whole, force = divmod(force + gravity, 256)
    speed += whole
    if speed >= 4 and force >= 128:
        speed, force = 4, 0
    return y, speed, force, fraction


def rebound(initial, rise, fall, hold):
    pose = (112, initial, 0, 0)
    bumped = False
    sequence = []
    for age in range(1, 65):
        pose = vertical_once(*pose, rise if age <= hold and pose[1] < 0 else fall)
        y, speed, force, fraction = pose
        if not bumped and speed < 0 and y % 16 >= 4 and 80 <= y + 18 <= 95:
            pose = y, 0, force, fraction
            bumped = True
        sequence.append(pose)
        if not bumped and speed >= 0:
            return ()
        if y >= 136:
            return tuple(sequence)
    raise AssertionError("Direct rebound exceeds its dry vertical horizon")


def controls():
    _, tiles, bank = west.controls()
    rows, trace = carry.pin_samples(upper.MOVIE, upper.TRACE)
    start = shelf.observed(rows[FIRST])
    assert (start.x / PIXEL, start.y, start.state, start.motion[0], start.motion[2], start.camera) == (
        403.0625, 112, 0, 40, 40, 291)
    for frame in (FIRST, 6762, 6775, 6782, LAST):
        ram = rows[frame]
        for column in range(384, 512, PIXEL):
            index = column // PIXEL % 32
            address = (0x500 if index < 16 else 0x5D0) + index % 16 - 32
            assert tuple(ram[address + y] for y in (80, 96, 112)) == (0x52, 0, 0)
    head_proof = []
    cases = (
        ("E378-four-two-ceiling-rebound-gap", "ceiling-rebound", "E378/pinned-rebound", 6764, 6771, 6784),
        ("E379-four-two-earlier-ceiling-rebound", "low-phase-third-foot", "E379/pinned-low-phase", 6761, 6768, 6780),
    )
    for folder, name, archive, launch, hit, last in cases:
        movie = EXPERIMENTS / folder / "candidates" / f"{name}.fm2"
        samples, digest = carry.pin_samples(movie, ROOT / "local/experiments" / archive)
        before, after = samples[hit - 1], samples[hit]
        assert before[0x784] == 0 and after[0x784] == 16
        assert refine.gap.terrain(after)[432, 80] == 0x23
        checked = 0
        for frame, point in enumerate(rebound(-5, 40, 144, 8), launch):
            if frame > last:
                break
            state = shelf.observed(samples[frame])
            assert (state.y, state.vy, state.force, state.fraction) == point, (frame, point)
            checked += 1
        head_proof.append(dict(movie_sha256=carry.digest(movie), trace_sha256=digest, head=hit, vertical_updates=checked))
    return start, tiles, dict(upper_trace_sha256=trace, west_bank=bank, head_controls=head_proof)


@cache
def air(raw):
    cap = 40 if abs(raw) >= 25 else 24
    return tuple(range(max(-cap, raw - 2), min(cap, raw + 2) + 1))


def ground_starts(start):
    state = {start.motion[0]: 1 << (start.x - west.WEST)}
    by_date = {}
    needed = west.GAP_START
    for date in range(FIRST + 1, LAST + 1):
        # The cap bounds every intermediate visit that can still reach the gap.
        a = start.x - MAX_RAW * (date - FIRST)
        b = needed - MAX_RAW * (LAST - date)
        assert max(a, b) >= west.WEST and start.x + MAX_RAW * (date - FIRST) < west.EAST
        if date > LAST_LAUNCH:
            continue
        by_date[date] = state
        following = defaultdict(int)
        for previous, bits in state.items():
            for raw in west.MOTION[previous]:
                following[raw] |= west.shift(bits, raw)
        state = {raw: bits for raw, bits in following.items() if bits}
    return by_date


def compare(start, tiles, skip=0, deadline=LAST, limit_moves=ADVANCES):
    ground = ground_starts(start)
    projected, counts, candidates = refine.Projection(), Counter(), {}
    first_gap = west.segment(west.GAP_START, west.GAP_END)

    @cache
    def bands(height):
        masks = defaultdict(int)
        for x in range(west.WEST, west.EAST, PIXEL):
            surface, column, support = west.geometry(tiles, height, x // PIXEL)
            masks[surface, column, support] |= west.segment(x, x + PIXEL)
        return masks

    def screen_profile(date, speed_label, arc, holds, initial):
        shallow = next((f for f, point in enumerate(arc, date) if point[1] >= 0 and 112 <= point[0] <= 116), None)
        if shallow is None or shallow >= deadline:
            return None
        active = initial
        for frame, (y, speed, _, _) in enumerate(arc, date):
            if not active or frame > deadline or y >= 136:
                break
            if frame <= shallow:
                cutoff = max(west.WEST, west.GAP_START - MAX_RAW * (shallow - frame))
                possible = west.segment(cutoff, west.EAST)
            else:
                possible = west.DOMAIN
            incoming = defaultdict(int)
            for previous, bits in active.items():
                choices = air(previous)
                work = bits.bit_count() * len(choices)
                if counts["advances"] + work > limit_moves:
                    return dict(frame=frame, reason="movement limit")
                counts["advances"] += work
                for raw in choices:
                    if raw > 2 * (deadline - frame) and deadline != LAST:
                        continue
                    incoming[raw] |= west.shift(bits, raw) & possible
            if speed < 0 or y < 112:
                active = {raw: bits for raw, bits in incoming.items() if bits}
            elif y <= 116:
                active = {raw: bits & first_gap for raw, bits in incoming.items() if bits & first_gap}
            else:
                following = defaultdict(int)
                for raw, bits in incoming.items():
                    for (kind, column, support), mask in bands(y).items():
                        before = bits & mask
                        if not before:
                            continue
                        if raw <= 0 and column == 448 and kind in ("deep", "left") and 6782 <= frame:
                            x = west.xmax(before) + PIXEL
                            old = candidates.get((frame, kind))
                            if old is None or x > old[0]:
                                candidates[frame, kind] = x, dict(launch=date, speed_class=speed_label, holds=holds,
                                                                    shallow=shallow, y=y, raw=raw)
                        if support is None and kind != "deep" and not (kind == "left" and raw <= 0 or kind == "right" and raw >= 0):
                            following[raw] |= before
                active = following
            width = sum(bits.bit_count() for bits in active.values())
            counts["peak"] = max(counts["peak"], width)
            if width > WIDTH:
                return dict(frame=frame, reason="layer limit")
        return None

    ordinal = 0
    limit = None
    for name, initial, rise, fall, low, high in CLASSES:
        arcs = defaultdict(list)
        for hold in range(1, 36):
            path = rebound(initial, rise, fall, hold)
            if path:
                arcs[path].append(hold)
        assert rebound(initial, rise, fall, 35) == rebound(initial, rise, fall, 36)
        for date, starting in ground.items():
            seeds = {raw: bits for raw, bits in starting.items() if low <= abs(raw) <= high}
            for path, holds in arcs.items():
                ordinal += 1
                if ordinal <= skip:
                    continue
                limit = screen_profile(date, name, path, holds, seeds)
                if limit:
                    limit.update(launch=date, speed_class=name, holds=holds)
                    break
                counts["dated_profiles"] += 1
            if limit:
                break
        if limit:
            break
    contacts = []
    for (frame, kind), (x, evidence) in sorted(candidates.items()):
        span = projected.reset(shelf.CHECK - frame, west.MAX_GAP)
        joined = x + span if span != refine.NONE else None
        contacts.append(dict(frame=frame, contact=kind, post_x=x / PIXEL,
                             best_joined_x=joined / PIXEL if joined is not None else None,
                             passes=joined is not None and joined >= shelf.TARGET, example=evidence))
    assert (462 * PIXEL + 15 + refine.forward(0, shelf.CHECK - (LAST + 1))) < shelf.TARGET
    return dict(**counts, limit=limit, contacts=contacts,
                projection=dict(states=projected.states, reset_checks=projected.reset_checks))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", nargs="?", choices=("initial", "remainder"), default="initial")
    stage = parser.parse_args().stage
    start, tiles, verification = controls()
    result = {"controls": verification}
    if stage == "initial":
        result["result"] = compare(start, tiles)
    else:
        first = Path(__file__).with_name("evidence-first.json")
        previous = json.loads(first.read_text())
        assert verification == previous["controls"]
        counted = previous["result"]["dated_profiles"]
        assert counted == 245 and previous["result"]["limit"]["holds"] == [3]
        projected = refine.Projection()
        generous = {}
        for frame in range(6782, LAST + 1):
            extra = projected.reset(shelf.CHECK - frame, west.MAX_GAP)
            generous[frame] = (462 * PIXEL + 15 + extra) / PIXEL if extra != refine.NONE else None
        deadline = max(frame for frame, x in generous.items() if x is not None and x >= shelf.TARGET / PIXEL)
        result.update(initial_sha256=carry.digest(first), initial_profiles=counted,
                      relaxed_dates=generous, latest_viable_contact=deadline,
                      result=compare(start, tiles, skip=counted, deadline=deadline, limit_moves=20_000_000))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
