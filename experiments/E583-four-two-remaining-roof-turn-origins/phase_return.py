#!/usr/bin/env python3
"""Replay the additional physical 4-2 support force at the same X."""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

from remaining_turn import E579, HERE, OUT, authenticate, carry, stairs, turn


FIRST, RELEASE, SUPPORT, GATE = 7653, 7632, 7660, 7710
X16, FORCE, LEFT = 14969, 20, 2

spec = spec_from_file_location("e579_return", E579 / "return_turn.py")
retune = module_from_spec(spec)
spec.loader.exec_module(retune)
prior = retune.prior


def recover_support():
    parents, _ = authenticate()
    movie, rows, tiles = parents["restored"]
    turn.DATES[RELEASE] = SUPPORT, X16 + 1
    comparison, leader = turn.compare(rows, RELEASE, tiles, None)
    assert comparison["best_x"] == X16/16 and comparison["cutoff"] is None
    assert leader[0][1][:2] == (-24, FORCE) and leader[0][0] == X16
    return turn.verify("restored", movie, rows, RELEASE, leader, True)


def phases(rows):
    variants = {}
    for holds in range(SUPPORT - FIRST + 1):
        pose = stairs.pose(rows[FIRST])
        inputs = []
        for f in range(FIRST + 1, SUPPORT + 1):
            raw = rows[f][0x6fc] & ~LEFT
            if f <= FIRST + holds:
                raw |= LEFT
            pose = stairs.wall.step(pose, raw)
            stable = stairs.pose(rows[f])
            assert pose._replace(motion=(pose.motion[0], stable.motion[1], *pose.motion[2:])) == stable
            inputs.append(raw)
        variants[pose.motion[1]] = pose, bytes(inputs)
    assert sorted(variants) == list(range(FORCE, 256, 32))
    return variants


def run():
    support = recover_support()
    movie = HERE / support["movie"]
    rows, trace_sha = carry.pin_samples(movie, OUT / "fceux-earlier-offset-support-minimal")
    assert (carry.digest(movie), trace_sha) == (support["movie_sha256"], support["trace_sha256"])
    proof = dict(pinned_support=support)
    if any(carry.signed(rows[f][0x57]) != -24 for f in range(FIRST, SUPPORT + 1)):
        return proof | dict(screened_return=False)
    retune.HERE, retune.OUT, retune.MOVIE = HERE, OUT, movie
    prior.OUT, prior.MOVIE = OUT, movie
    tile, terrain_sha = prior.return_path.terrain()
    variants = phases(rows)
    physical = prior.verify_phases(rows, variants)
    best, grounded, comparisons = prior.screen(tile, variants)
    incumbent = carry.load(E579 / "return-evidence.json")["best"]
    rank = incumbent["entry"], int(incumbent["x_on_7710"] * 16)
    pinned = None
    if best and best[:2] < rank:
        choice = grounded if grounded and grounded[:3] == best[:3] else best
        pinned = retune.verify(choice, rows, variants)
    return proof | dict(screened_return=True, terrain_sha256=terrain_sha, physical_phases=physical,
                        comparisons=comparisons, best=prior.describe(best) if best else None,
                        grounded=prior.describe(grounded) if grounded else None, pinned_return=pinned)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
