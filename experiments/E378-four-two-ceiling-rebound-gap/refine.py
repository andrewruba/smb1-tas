#!/usr/bin/env python3
"""Reuse the remaining primary carry allowance with a joint motion bound."""

from functools import cache
import json
import sys

import rebound


HERE, ROOT = rebound.HERE, rebound.ROOT
sys.path.insert(0, str(ROOT / "experiments/E375-four-two-late-gap-carry-envelope"))
import envelope


model, shelf, carry, gap = rebound.model, rebound.shelf, rebound.carry, rebound.gap
PIXEL, CAP_SPEED, FRICTION = envelope.PIXEL, envelope.CAP, envelope.FRICTION
MAX_STATES, MAX_RESET_CHECKS = 400_000, 6_000_000
NONE = -1_000_000


class BoundLimit(Exception):
    pass


@cache
def forward(raw, moves):
    return sum(min(CAP_SPEED, raw + (255 + FRICTION * i) // 256) for i in range(1, moves + 1))


def separation_after(separation, raw, moves, held):
    if moves <= held:
        return separation + forward(raw, moves)
    saved = separation + forward(raw, held)
    return max(saved // PIXEL, envelope.NORMAL_GAP) * PIXEL + PIXEL - 1


class Projection:
    def __init__(self):
        self.states = self.reset_checks = self.fallback = 0
        self.limited = False

    @cache
    def reset(self, remaining, separation):
        return self.best(remaining, separation, 0, envelope.HOLD)

    @cache
    def best(self, remaining, separation, raw, held):
        self.states += 1
        if self.states > MAX_STATES:
            raise BoundLimit
        top = raw + (255 + FRICTION * remaining) // 256
        result = NONE
        if top >= CAP_SPEED and separation_after(separation, raw, remaining, held) >= envelope.GAP:
            # A path with another reset has at least 22 final moves
            # from raw zero. Those cost the full initial recovery
            # deficit, and each reset adds positive loss versus cap.
            # The uninterrupted valid block starts at raw >= zero,
            # so it already bounds every such path's displacement.
            return forward(raw, remaining)
        latest = remaining - envelope.MIN_CAP_AGE
        for moves in range(latest + 1):
            x = forward(raw, moves)
            sep = separation_after(separation, raw, moves, held)
            self.reset_checks += int(moves > 0) + int(moves < latest)
            if self.reset_checks > MAX_RESET_CHECKS:
                raise BoundLimit
            if moves > 0:
                tail = self.reset(remaining - moves, sep - PIXEL)
                if tail != NONE:
                    result = max(result, x - PIXEL + tail)
            if moves < latest:
                tail = self.reset(remaining - moves - 1, sep + PIXEL)
                if tail != NONE:
                    result = max(result, x + PIXEL + tail)
        return result

    def permits(self, state, remaining, old_check):
        if not self.limited:
            x, separation = state.x, state.x - PIXEL * state.camera
            raw, held = max(0, state.motion[0]), max(0, state.timer - 1)
            try:
                return x + self.best(remaining, separation, raw, held) >= shelf.TARGET
            except BoundLimit:
                self.limited = True
        self.fallback += 1
        return old_check(state, remaining)


def check_motion(archive, first, last):
    resets, checked = 0, 0
    baseline = shelf.observed(archive[first])
    origin = first
    for frame in range(first + 1, last + 1):
        raw = archive[frame]
        observed = shelf.observed(raw)
        elapsed = frame - origin
        start_speed = max(0, baseline.motion[0])
        held = max(0, baseline.timer - 1)
        separation = baseline.x - PIXEL * baseline.camera
        ended_reset = observed.timer == 16 and observed.motion[0] == 0
        east = ended_reset and observed.sides == 1
        regular = elapsed - int(east)
        correction = (PIXEL if east else -PIXEL) if ended_reset else 0
        permitted_x = baseline.x + forward(start_speed, regular) + correction
        permitted_gap = separation_after(separation, start_speed, regular, held) + correction
        assert observed.x <= permitted_x and observed.x - PIXEL * observed.camera <= permitted_gap, (frame, observed)
        checked += 1
        if ended_reset:
            origin, baseline = frame, observed
            resets += 1
    return dict(updates=checked, resets=resets)


def refine():
    report = carry.load(rebound.OUT / "carry.json")
    record, = (row for row in report["carry"] if row["name"] == rebound.PRIMARY)
    prior = record["result"]
    assert not prior["complete"] and prior["advances"] == 5_214_786
    remaining = gap.ADVANCES - prior["advances"]
    rows, _ = rebound.controls()
    primary = {f: ram for name, f, ram in carry.observed(rebound.OUT / "scout-001") if name == rebound.PRIMARY}
    first = record["origin"]["contact"]["frame"]
    movie = ROOT / record["origin"]["path"]
    start, control = gap.measure(first, movie, report["receipt"]["trace_sha256"], primary)
    assert control == record["control"]
    validation = dict(primary=check_motion(primary, first, rebound.END),
                      positive_cap=check_motion(rows, rebound.FIRST, rebound.END))
    projection = Projection()
    proof = envelope.screen(6790, envelope.START_X["deep or held floor"], envelope.MOVES)
    assert projection.reset(6843 - 6790, envelope.START_GAP) / PIXEL == proof["greatest_x"] - 468.9375
    old_check = model.camera_possible
    model.camera_possible = lambda state, frames: projection.permits(state, frames, old_check)
    model.BRANCH, state, tiles = start
    model.WIDTH = gap.WIDTH
    try:
        new = model.compare("primary-refined", state, tiles, limit=remaining, joint=True)
    finally:
        model.camera_possible = old_check
    result = gap.compact({}, {"primary": new})["results"]["primary"]
    assert result["advances"] + prior["advances"] <= gap.ADVANCES
    return dict(controls=validation, comparison=control, original_budget=remaining + prior["advances"],
                original_advances=prior["advances"], available=remaining, result=result,
                envelope=dict(states=projection.states, reset_checks=projection.reset_checks,
                              fallback=projection.fallback, limited=projection.limited))


if __name__ == "__main__":
    print(json.dumps(refine(), indent=2, sort_keys=True))
