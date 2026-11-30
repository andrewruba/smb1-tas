#!/usr/bin/env python3
"""Compare later first 4-2 roof supports in the stock NES movement model."""

from collections import Counter, defaultdict
import importlib.util
import json
from pathlib import Path
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E414"
REFERENCE = HERE.parent / "E412-four-two-earliest-248-position-envelope/positions.py"
spec = importlib.util.spec_from_file_location("full_speed_roof_reference", REFERENCE)
reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)
archive = reference.archive
START, LAST = 7547, 7569
CAP, FLOOR, CEILING = reference.CAP, reference.FLOOR, reference.CEILING
MOVEMENT_LIMITS = {0: 18_000_000, 248: 65_000_000}
WIDTH, SECONDS = 250_000, 120
TRACE_LIMIT, TRACE_SECONDS = 8_000_000, 45


def pace(date):
    return CEILING + (date - reference.START) * CAP


def controls():
    shapes, cap_line = reference.controls()
    motion_tuples = tuple((motion[0], force, *motion[2:])
                          for motion, *_ in shapes.values() for force in reference.RESIDUES)
    assert len(set(motion_tuples)) == 128
    x, motion, _, _, zero = archive.zero.source()
    _, _, early = archive.first.phases.roots()
    cohort = json.loads((archive.first.phases.HERE / "evidence.json").read_text())["roots"]
    early.pop("earlier_movie_hashes")
    assert early == cohort
    assert x == pace(archive.zero.FIRST) and motion in motion_tuples
    assert archive.first.phases.X == pace(archive.first.phases.FIRST)
    return motion_tuples, dict(cap_line=cap_line, zero_observed=zero, phase_248_observed=early)


def recover(phase, layers, dates, winner):
    date, motion, loss = winner
    release = date
    checks, path = 0, []
    deadline = monotonic() + TRACE_SECONDS
    while not (START <= date <= LAST and motion in dates and pace(date) - loss >= FLOOR):
        old_loss = loss - (CAP - motion[0])
        assert old_loss >= 0
        bit = 1 << old_loss
        for prior, bits in layers[date - 1].items():
            if not bits & bit:
                continue
            for after, pad in archive.turn.ground_moves(prior):
                checks += 1
                if checks > TRACE_LIMIT or monotonic() >= deadline:
                    return dict(interrupted=date, checks=checks)
                if after == motion:
                    break
            else:
                continue
            break
        else:
            raise AssertionError((phase, date, motion, loss))
        date, motion, loss = date - 1, prior, old_loss
        path.append(pad)
    assert len(path) == release - date
    return dict(frame=date, x=(pace(date) - loss) / 16, motion=motion, steering=path[::-1], checks=checks)


def compare(phase, goals, origins):
    necessary, release = archive.bit_masks(goals, pace)
    deadline = monotonic() + SECONDS
    limit = MOVEMENT_LIMITS[phase]
    layers, matches, admitted = {}, {}, {}
    counts = Counter(advances=0, phase_advances=0, positions=0, grants=0, admissions=0, added=0, peak=0)
    active, problem = {}, None
    for date in range(START, max(goals) + 1):
        following = defaultdict(int)
        allowed = necessary[date]
        gates = release.get(date, {})
        for motion, positions in active.items():
            width = positions.bit_count()
            for after, _ in archive.turn.ground_moves(motion):
                if counts["advances"] + width > limit or monotonic() >= deadline:
                    problem = dict(frame=date, cap="movement" if counts["advances"] + width > limit else "time")
                    break
                counts.update(advances=width, phase_advances=1)
                moved = positions << (CAP - after[0])
                if ordinary := moved & allowed.get(after[0], 0):
                    following[after] |= ordinary
                winners = moved & gates.get(after[:6], 0)
                while winners:
                    bit = winners & -winners
                    loss = bit.bit_length() - 1
                    matches[date, after, loss] = goals[date][pace(date) - loss, (*after[:6], 0)]
                    winners ^= bit
            if problem:
                break
        if problem:
            break
        if date <= LAST:
            positions = pace(date) - FLOOR + 1
            seed = allowed.get(CAP, 0) & ((1 << positions) - 1)
            admitted[date] = seed.bit_count() * len(origins)
            counts.update(positions=positions, grants=positions * len(origins), admissions=admitted[date])
            if seed:
                for motion in origins:
                    counts["added"] += (seed & ~following[motion]).bit_count()
                    following[motion] |= seed
        width = sum(positions.bit_count() for positions in following.values())
        counts["peak"] = max(counts["peak"], width)
        if width > WIDTH:
            problem = dict(frame=date, cap="width")
            break
        layers[date] = active = following
        if date in (LAST, 7596, 7620, *goals):
            print(f"Phase {phase} on {date}, {width:,} states and {counts['advances']:,} advances",
                  file=sys.stderr, flush=True)

    witness = None
    if matches:
        winner = min(matches, key=lambda row: matches[row][0][0])
        date, motion, loss = winner
        (score, support_date, support), fall = matches[winner]
        origin = recover(phase, layers, set(origins), winner)
        witness = dict(origin=origin, release=date, release_x=(pace(date) - loss) / 16, release_motion=motion,
                       fall=list(fall), support_date=support_date, support=support, projection=score / 16)
    return dict(counts=counts, admitted_by_date=admitted, last_complete=max(layers, default=None),
                interrupted=problem, matching_releases=len(matches), witness=witness)


def main():
    motions, proof = controls()
    _, tiles, prelock = archive.first.prelock.controls()
    gate_builders = {0: archive.zero.backwards, 248: archive.first.phases.grounded.backward_falls}
    expected = {0: {7630: 56}, 248: {7630: 416, 7631: 528}}
    phases = {}
    for phase, builder in gate_builders.items():
        gates, receipt = builder(tiles)
        assert {date: len(rows) for date, rows in gates.items()} == expected[phase]
        phases[phase] = dict(fall_gates=receipt, comparison=compare(phase, gates, motions))
    result = dict(controls=proof, prelock_controls=prelock, phases=phases)
    encoded = json.dumps(result, indent=2) + "\n"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "comparison.json").write_text(encoded)
    print(encoded, end="")


if __name__ == "__main__":
    main()
