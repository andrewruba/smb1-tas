#!/usr/bin/env python3
"""Complete the exact shifted-roof fall comparison left open in E342."""

from collections import defaultdict
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E342-four-two-roof-release-envelope"))
import follow

OUT = ROOT / "local/experiments/E343"
PREFERRED_DATES = (7630, 7631, 7629, 7628, 7627, 7632)
WIDTH, BUDGET = 250_000, 24_000_000
roof, corner, compose = follow.roof, follow.corner, follow.compose


def roots():
    envelope = follow.read_json(follow.OUT / "envelope.json")
    groups = {int(date): {tuple(root) for root in cohort["profiles"]["248"]["qualifiers"]}
              for date, cohort in envelope["cohorts"].items()}
    groups = {date: choices for date, choices in groups.items() if choices}
    assert set(groups) == set(PREFERRED_DATES)
    starts, evidence = follow.roots()
    releases, ground = follow.ground(starts, groups)
    assert len(releases) == 3486 and ground["advances"] == 355576
    assert ground["interrupted_on"] is None
    cohorts = defaultdict(dict)
    for (frame, x, motion), history in releases.items():
        cohorts[frame][(x, motion, 2, 32, 0, 0, 248, 255)] = history
    return cohorts, evidence, ground


def air(tiles, release, starts, allowance):
    active = {state: (trial, prefix, b"") for state, (trial, prefix) in starts.items()
              if compose.late_can_match(release, state)}
    admits = len(active)
    advances, peak, supports = 0, admits, 0
    best, qualifying = None, {}
    for frame in range(release + 1, release + 29):
        next_states = {}
        for state, (trial, prefix, path) in active.items():
            for direction in range(4):
                if advances >= allowance or len(next_states) >= WIDTH:
                    return dict(roots=len(starts), admitted=admits, advances=advances,
                                peak=peak, supports=supports, best=best,
                                interrupted=frame, qualifying=list(qualifying.values())[:8])
                advances += 1
                after = corner.step(state, direction, tiles, 144)
                if after is None or after[0] >= follow.WALL:
                    continue
                if after[2] == 0 and after[3] == 128:
                    supports += 1
                    projected = roof.optimistic_x(frame, after[0], after[1][0])
                    summary = dict(frame=frame, x=after[0] / 16, speed=after[1][0], projected_x=projected / 16,
                                   release=release, trial=trial, ground=list(prefix), fall=list(path + bytes((direction,))))
                    if best is None or projected < round(best["projected_x"] * 16):
                        best = summary
                    if projected <= roof.MOUTH:
                        qualifying.setdefault((after[0], after[1][0], after[1][1]), summary)
                elif after[2] and compose.can_match(frame, after):
                    next_states.setdefault(after, (trial, prefix, path + bytes((direction,))))
        peak = max(peak, len(next_states))
        active = next_states
        if not active:
            break
    return dict(roots=len(starts), admitted=admits, advances=advances, peak=peak, supports=supports,
                best=best, interrupted=None, qualifying=list(qualifying.values())[:8])


def main():
    cohorts, starting_evidence, ground = roots()
    _, tiles, _, model_checks = compose.model_inputs()
    # All pre-brake corrections east of the roof require the wall already
    # closed by E342. The late brake lower bound can therefore be used on
    # every positive-speed first departure here.
    compose.ARCHIVED_BOUND = roof.MOUTH
    timing = {}
    remaining = BUDGET
    for release in PREFERRED_DATES:
        result = air(tiles, release, cohorts[release], remaining)
        timing[release] = result
        remaining -= result["advances"]
        if remaining <= 0:
            break
    report = dict(advances=BUDGET - remaining, roots=starting_evidence,
                  ground=ground, controls=model_checks, cohorts=timing)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
