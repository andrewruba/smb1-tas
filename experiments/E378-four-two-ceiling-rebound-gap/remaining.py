#!/usr/bin/env python3
"""Account for each distinct untested ceiling-rebound contact."""

import json

import rebound
import refine


ROOT, OUT = rebound.ROOT, rebound.OUT
carry, gap, model, shelf = rebound.carry, rebound.gap, rebound.model, rebound.shelf
TOTAL, PER_ROOT = 12_000_000, 1_000_000


def inventory(observed):
    witnessed = observed["witnessed"]
    histories = {name: {} for name in witnessed}
    for name, frame, ram in carry.observed(OUT / "scout-001"):
        if name in histories:
            histories[name][frame] = ram
    states = {}
    checked = {item["name"] for item in observed["carry"]}
    for name, result in witnessed.items():
        frame = result["contact"]["frame"]
        ram = histories[name][frame]
        observed_state = shelf.observed(ram)
        terrain = gap.terrain(ram)
        key = frame, observed_state, tuple(sorted(terrain.items()))
        states.setdefault(key, []).append(name)
    established = sum(any(name in checked for name in names) for names in states.values())
    assert len(histories) == 20 and len(states) == 12 and established == 4
    return histories, states, checked


def check_all():
    observed = carry.load(OUT / "carry.json")
    histories, states, previous = inventory(observed)
    projection = refine.Projection()
    old_check = model.camera_possible
    advances, summary = 0, []
    for (frame, state, _), names in states.items():
        tested = next((name for name in names if name in previous), None)
        if tested:
            summary.append(dict(examples=names, disposition="previous carry", model_name=tested,
                                pose=model.position_summary(frame, state)))
            continue
        name = names[0]
        candidate = observed["witnessed"][name]
        movie = ROOT / candidate["path"]
        assert carry.digest(movie) == candidate["sha256"]
        (start, checked_state, tiles), proof = gap.measure(frame, movie, observed["receipt"]["trace_sha256"], histories[name])
        assert (start, checked_state) == (frame, state)
        report = dict(examples=names, representative=name, control=proof, pose=model.position_summary(frame, state))
        remaining = shelf.CHECK - frame
        eligible = projection.permits(state, remaining, old_check)
        if not eligible and projection.limited:
            report.update(disposition="original arithmetic rejection", refined_arithmetic_incomplete=True)
        elif not eligible:
            allowed = projection.best(remaining, state.x - state.camera * 16, max(0, state.motion[0]), max(0, state.timer - 1))
            report.update(disposition="joint arithmetic rejection", x_bound=(state.x + allowed) / 16 if allowed != refine.NONE else None)
        elif advances >= TOTAL:
            report.update(disposition="combined exact limit")
        else:
            model.camera_possible = lambda pose, count: projection.permits(pose, count, old_check)
            model.BRANCH, model.WIDTH = frame, gap.WIDTH
            try:
                attempt = model.compare(name, state, tiles, limit=min(PER_ROOT, TOTAL - advances), joint=True)
            finally:
                model.camera_possible = old_check
            advances += attempt["advances"]
            compact = gap.compact({}, {name: attempt})["results"][name]
            report.update(disposition="exact carry", result=compact)
        summary.append(report)
    return dict(states=summary, exact_advances=advances,
                arithmetic=dict(states=projection.states, reset_checks=projection.reset_checks,
                                fallback=projection.fallback, limited=projection.limited))


if __name__ == "__main__":
    print(json.dumps(check_all(), indent=2, sort_keys=True))
