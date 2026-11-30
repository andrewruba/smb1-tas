#!/usr/bin/env python3
"""Measure the last pre-lock controller effects in stock NES World 4-2."""

import argparse
from collections import Counter
import json

from warp_lock import DATES, FIRST, HERE, OUT, authenticate, carry, corner, earlier, ground_for_comparison, ground_search, older, roof, stairs, turn


def lock_inputs(rows, play):
    archive = OUT / "position-matched-forces"
    receipt = carry.load(archive / "run.json")
    assert receipt["status"] == "complete"
    assert carry.digest(archive / "trace.csv") == receipt["outputs_sha256"]["trace.csv"]
    base_rows = {entry["id"]: {} for entry in receipt["config"]["trials"]}
    for label, f, ram in carry.observed(archive):
        if label in base_rows and f in (FIRST-1, FIRST):
            base_rows[label][f] = ram
    assert len(base_rows) == 64
    labels, plans, original, proposed = {}, [], {}, set()
    matching_effects = 0
    choices = turn.previous.ground_input_classes(rows, FIRST)
    for phase, samples in base_rows.items():
        kept = archive / "candidates" / f"{phase}.fm2"
        assert carry.digest(kept) == receipt["candidate_sha256"][kept.name]
        prior, locked = samples[FIRST-1], samples[FIRST]
        original[locked[0x705]] = kept, locked
        assert (carry.x16(prior), prior[0x57], carry.camera(prior), prior[0x6d6]) == (14073, 40, 767, 0)
        inherited = stairs.movie_pads(kept)
        prefix = tuple(x.replace(" ", ".") for x in inherited[older.EDIT:FIRST-1])
        state = corner.pose(prior)
        for args, pad in choices.items():
            motion = roof.advance(state[1], args)
            x = state[0] + motion[0]
            if x//16 != 882:
                continue
            matching_effects += 1
            if (x, motion) in proposed:
                continue
            proposed.add((x, motion))
            name = f"{phase}-pad-{pad}"
            labels[name] = prior, x, motion
            plans.append((name, prefix + (earlier.mask(pad),)))
    carry.OUT = OUT
    job = carry.job_for(older.CONTROL, older.EDIT, FIRST, plans, ((FIRST-1, FIRST),))
    advances = job["limits"]["max_emulated_frames"]
    assert len(job["trials"]) == len(plans) and advances <= 46_000, (len(job["trials"]), len(plans), advances)
    samples, comparison = carry.batch("lock-frame-inputs", older.CONTROL, job, play)
    assert all(rows[f] == ram for f, ram in samples.pop("baseline").items())
    shapes, roots = Counter(), {}
    reference = corner.pose(rows[FIRST])
    common = carry.fm2.read_movie(older.CONTROL)[3]
    for name, tape in samples.items():
        prior, x, motion = labels[name]
        assert tape[FIRST-1] == prior
        ram = tape[FIRST]
        assert corner.pose(ram) == (x, motion, *reference[2:])
        assert (carry.camera(ram), ram[0x6d6]) == (770, 6)
        shape = x/16, motion[0], motion[3], motion[-1]
        shapes[shape] += 1
        if (x, motion) in roots:
            continue
        movie = OUT / comparison["batch"] / "candidates" / f"{name}.fm2"
        assert carry.digest(movie) == comparison["candidates"][movie.name]
        edited = carry.fm2.read_movie(movie)[3]
        assert common[:older.EDIT] == edited[:older.EDIT] and common[FIRST:] == edited[FIRST:]
        assert all(a[::2] == b[::2] for a, b in zip(common, edited, strict=True))
        roots[x, motion] = movie, ram
    assert {corner.pose(ram)[:2] for _, ram in original.values()} <= roots.keys()
    return original, roots, dict(traces=comparison["trace_sha256"], advances=comparison["advances"],
                                 matching_effects=matching_effects, trial_count=len(plans), distinct=len(roots),
                                 states=[list(shape) + [count] for shape, count in sorted(shapes.items())])


def recover_origin(args, original_anchor, release, landing, rows):
    _, history, anchor, proof = ground_search(*args, capture=True)
    assert anchor == original_anchor and proof["cutoff"] is None
    x, motion = landing[:2]
    inputs, checks = [], 0
    for f in range(release, FIRST, -1):
        x -= motion[0]
        matches = []
        for candidate, bits in history[f-1].items():
            if not bits >> (x-anchor) & 1:
                continue
            for effect, pad in turn.previous.ground_input_classes(rows, f).items():
                checks += 1
                if roof.advance(candidate, effect) == motion:
                    matches.append((pad, candidate))
        assert checks <= 2_000_000
        pad, motion = min(matches)
        inputs.append(pad)
    return (x, motion), bytes(reversed(inputs)), checks


def run(play):
    rows, tiles, _, donor, proof = authenticate()
    older.OUT, older.FIRST, older.DATES = OUT, FIRST, DATES
    turn.HERE, turn.OUT, turn.FIRST, turn.DATES = HERE, OUT, FIRST, DATES
    earlier.OUT, earlier.START = OUT, FIRST
    original, roots, measured = lock_inputs(rows, play)
    expected = older.measured_force_control(original, donor, donor, tiles)
    older.grounded, older.recover = ground_for_comparison, recover_origin
    reports, candidates = {}, []
    for release, (date, _) in DATES.items():
        reports[release], leader = older.compare(roots, rows, tiles, release, expected if release == 7631 else None)
        if leader:
            candidates.append((turn.projection(leader[1][0], date), release, leader))
    pinned = None
    if candidates:
        _, release, (key, pose, pads) = min(candidates)
        movie, start = roots[key]
        pinned = turn.verify(f"lock-input-force-{key[1][1]}", movie, rows | {FIRST: start}, release, (pose, pads), play)
    return dict(controls=proof, lock_inputs=measured, comparisons=reports, pinned=pinned)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
