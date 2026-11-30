#!/usr/bin/env python3
"""Audit and compare later dry, slower first 4-2 roof supports."""

from collections import Counter, defaultdict
from hashlib import sha256
import importlib.util
from itertools import product
import json
from pathlib import Path
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E417"
E411 = HERE.parent / "E411-four-two-slower-first-roof-support"
E413 = HERE.parent / "E413-four-two-slower-roof-position-envelope"
E414 = HERE.parent / "E414-four-two-delayed-first-roof-envelope"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    current = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(current)
    return current


early = module("first_slower", E413 / "slower.py")
late = module("later_full_speed", E414 / "landings.py")
archive = late.archive
START, LAST, CAP, FLOOR = late.START, late.LAST, late.CAP, late.FLOOR
EDGE, pace = archive.FAR_EDGE, late.pace
DATES = range(START, LAST + 1)
SPEEDS = tuple(range(-CAP, CAP + 1))
MOVES = {0: 20_000_000, 248: 65_000_000}
ROOT_CAP, AUDIT_CAP = 1_000_000, 5_000_000
WIDTH_CAP, TIME_CAP = 250_000, 120


def controls():
    motions, delayed = late.controls()
    old = json.loads((E414 / "evidence.json").read_text())
    assert json.loads(json.dumps(delayed)) == old["controls"]
    backed, brakes = early.controls()
    pairs, bound = early.position_bound()
    recorded = json.loads((E413 / "evidence.json").read_text())
    assert len(backed) == 121 and len(pairs) == 76
    assert json.loads(json.dumps(bound)) == recorded["bound"]
    assert json.loads(json.dumps(brakes["flights"])) == recorded["receipt"]["flights"]
    native = ROOT / "local/experiments/E411/last-air-001"
    run = json.loads((native / "run.json").read_text())
    replayed = json.loads((E411 / "evidence.json").read_text())["observation"]
    assert run["status"] == "complete" and run["counters"] == replayed["native"]
    trace = native / "trace.csv"
    trace_sha = archive.digest(trace)
    assert trace_sha == run["outputs_sha256"]["trace.csv"]
    samples = 0
    for label, case in replayed["cases"].items():
        folder = native.parent / f"fceux-{label}-001"
        movie = E411 / "candidates" / f"{label}.fm2"
        pinned, sha = early.stairs.pinned(folder, movie, early.brake.BRANCH, early.START)
        assert case["trace_sha256"] == sha
        assert pinned == early.stairs.trace(trace, early.brake.BRANCH, early.START, label)
        samples += len(pinned)
    for pad in (3, 12, 15, 67, 76, 79):
        # E345 keeps one representative mask for each exact movement class.
        assert archive.turn.roof.input_class(pad, True, True) in archive.turn.GROUND
    return motions, old, dict(delayed=delayed, brake_flights=brakes["flights"], prior_slow_bound=bound,
                              native_brake_trace_sha256=trace_sha, native_pinned_agreement_samples=samples)


def choices(raw):
    adjacent = {v for v in range(raw - 2, raw + 3) if -CAP <= v <= CAP}
    if raw >= 24:
        adjacent.add(24)
    elif raw <= -24:
        adjacent.add(-24)
    elif abs(raw) < 11:
        adjacent.update(range(-2, 3))
    return tuple(sorted(adjacent))


OPTIONS = {v: choices(v) for v in SPEEDS}
EDGES_PER_DATE = sum(map(len, OPTIONS.values()))


def band(date, minimum):
    top = min(pace(date), EDGE - 1)
    low = max(FLOOR, minimum)
    if low > top:
        return 0
    return ((1 << (top - low + 1)) - 1) << (pace(date) - top)


def distance_projection(goals, detail):
    projected = {f: defaultdict(int) for f in range(START, max(goals) + 1)}
    checks, receipts = 0, []
    exact_pairs = [(date, x, raw) for date, states in sorted(goals.items())
                   for x, raw in sorted({(x, motion[0]) for x, motion in states})]
    for release, x, final in exact_pairs:
        distance, dates, spare, tails = {final: 0}, {}, set(), set()
        cap_maximizes = True
        for date in range(release - 1, START - 1, -1):
            assert checks + EDGES_PER_DATE <= AUDIT_CAP
            checks += EDGES_PER_DATE
            earlier = {}
            for before, following in OPTIONS.items():
                lengths = (distance[after] + after for after in following if after in distance)
                maximum = max(lengths, default=None)
                if maximum is not None:
                    earlier[before] = maximum
                    projected[date][before] |= band(date, x - maximum)
            distance = earlier
            if date in DATES:
                upper = max(distance.values())
                cap_maximizes &= distance[CAP] == upper
                brake_loss = CAP * (release - date) - upper
                remaining = pace(release) - x - brake_loss
                tails.add(brake_loss)
                spare.add(remaining)
                dates[date] = dict(brake_loss=brake_loss, spare=remaining, maximum_displacement=distance)
        detail.append(dict(release=release, x=x / 16, raw=final, dates=dates))
        receipts.append(dict(release=release, x=x / 16, raw=final, tail_losses=sorted(tails),
                             spare=sorted(spare), dates=len(dates), cap_maximizes_displacement=cap_maximizes))
    return projected, dict(relaxations=checks, release_pairs=receipts)


def reverse_positions(goals, remaining):
    ending = defaultdict(lambda: defaultdict(int))
    for date, states in goals.items():
        for x, motion in states:
            ending[date][motion[0]] |= 1 << (pace(date) - x)
    latest = max(goals)
    previous, result = {}, {latest: {}}
    checks = 0
    for date in range(latest, START, -1):
        assert checks + EDGES_PER_DATE <= remaining
        checks += EDGES_PER_DATE
        # The preceding ordinary state is west of the first fall threshold.
        prior = date - 1
        support = ~((1 << max(0, pace(prior) - EDGE + 1)) - 1)
        next_steps = {v: (previous.get(v, 0) | ending[date].get(v, 0)) >> (CAP - v) for v in SPEEDS}
        previous = {}
        for before, following in OPTIONS.items():
            locations = 0
            for after in following:
                locations |= next_steps[after]
            if locations := locations & support:
                previous[before] = locations
        clip = band(prior, FLOOR)
        result[prior] = {v: positions & clip for v, positions in previous.items() if positions & clip}
    return result, checks


def audit(phase, goals, detail, prior, available):
    independent, receipt = distance_projection(goals, detail)
    exact, release = archive.bit_masks(goals, pace)
    reversed_masks, checks = reverse_positions(goals, available - receipt["relaxations"])
    receipt["relaxations"] += checks
    differing = []
    projection_extra = 0
    allowed = {}
    for date in range(START, max(goals) + 1):
        merged = {}
        for v in SPEEDS:
            reference = exact[date].get(v, 0)
            repeated = reversed_masks[date].get(v, 0)
            relaxed = independent[date].get(v, 0)
            if date in DATES:
                projection_extra += (relaxed & ~reference).bit_count()
            if reference != repeated or reference & ~relaxed or repeated & ~relaxed:
                differing.append((date, v, (reference & ~repeated).bit_count(), (repeated & ~reference).bit_count(),
                                  ((reference | repeated) & ~relaxed).bit_count()))
            merged[v] = reference | repeated
        allowed[date] = merged
    if differing:
        # Preserve the wider independent interval masks if either exact
        # construction disagrees. All ordinary states still require the roof.
        for date, table in allowed.items():
            for v in SPEEDS:
                table[v] |= independent[date].get(v, 0)
    caps = {date: exact[date].get(CAP, 0).bit_count() for date in DATES}
    assert all(128 * value == prior["admitted_by_date"][str(date)] for date, value in caps.items())
    tail_losses = {(7630, 12): 154, (7631, 10): 184, (7631, 11): 177}
    expected = all(row["cap_maximizes_displacement"]
                   and row["tail_losses"] == [tail_losses.get((row["release"], row["raw"]))]
                   and row["dates"] == len(DATES) for row in receipt["release_pairs"])
    spare = max(max(row["spare"]) for row in receipt["release_pairs"])
    return allowed, release, dict(receipt, raw40_reference_positions=caps, projected_only_at_seed_dates=projection_extra,
                                  unexplained_differences=differing, late_tail_as_expected=expected,
                                  maximum_spare=spare, expected_spare={0: 7, 248: 24}[phase])


def seeds(phase, allowed, full_speed, receipt):
    # All frames in the landing window and the two following updates
    # precede the compulsory tail. A raw-27 update spends 13+11+9.
    valid_fields = not receipt["unexplained_differences"] and receipt["late_tail_as_expected"] and receipt["maximum_spare"] <= 24
    if valid_fields:
        gravity, velocity, first_force, low, high = archive.jump.CLASSES[0]
        assert (gravity, velocity, first_force, low, high) == (144, -5, 40, 25, 40)
        assert 13 + 11 + 9 > receipt["maximum_spare"] and first_force + 8 * gravity < -256 * velocity
    speeds = range(1, CAP) if valid_fields else range(-CAP, CAP)
    late_fields = dict(verified=valid_fields, minimum_dry_flight=10 if valid_fields else None,
                       timer_values=[0] if valid_fields else list(range(11)))
    result, per_date = {}, {}
    total = 0
    for date in DATES:
        table = allowed[date]
        slower = {}
        weak_pairs, tight_pairs, slower_states = 0, 0, 0
        for raw in speeds:
            deficit = CAP - raw
            dry_loss = sum(max(0, deficit - 2 * i) for i in range(4))
            # Keep the larger one-update allowance even where the four-update
            # proof would suffice, so the latter cannot hide an early release.
            weak = table.get(raw, 0) & ~((1 << deficit) - 1)
            tight = weak & ~((1 << dry_loss) - 1)
            weak_pairs += weak.bit_count()
            tight_pairs += tight.bit_count()
            if weak:
                movement = (1,) if raw > 0 else (2,) if raw < 0 else (1, 2, 3)
                fields = ((1, 1, True, 0), (2, 1, True, 0)) if valid_fields else tuple(
                    product((1, 2, 3), movement, (True, False), range(11)))
                slower_states += weak.bit_count() * len(early.RESIDUES) * len(fields)
                for force, (face, movement, running, timer) in product(early.RESIDUES, fields):
                    slower[(raw, force, abs(raw), face, movement, running, timer)] = weak
        if total + slower_states > ROOT_CAP:
            return {}, dict(fields=late_fields, complete=False, covered_dates=list(per_date), interrupted=date,
                            root_cap=ROOT_CAP, by_date=per_date)
        total += slower_states
        full = {motion: table.get(CAP, 0) for motion in full_speed}
        result[date] = (full, slower)
        per_date[date] = dict(tight_pairs=tight_pairs, weak_pairs=weak_pairs, extra_pairs=weak_pairs - tight_pairs,
                              slower_grants=slower_states, full_speed=table.get(CAP, 0).bit_count() * len(full_speed))
    if valid_fields:
        assert all(row["tight_pairs"] <= {0: 16, 248: 103}[phase] for row in per_date.values())
    return result, dict(fields=late_fields, complete=True, root_cap=ROOT_CAP, by_date=per_date, slower_grants=total)


def recover(layers, origins, winner):
    date, motion, loss = winner
    deadline = monotonic() + late.TRACE_SECONDS
    checks, pads = 0, []
    while True:
        bit = 1 << loss
        for kind, roots in zip(("full_speed", "slower_grant"), origins.get(date, ({}, {}))):
            if roots.get(motion, 0) & bit:
                return dict(frame=date, x=(pace(date) - loss) / 16, motion=motion,
                            kind=kind, ground=pads[::-1], checks=checks)
        loss -= CAP - motion[0]
        assert loss >= 0 and date - 1 in layers
        bit = 1 << loss
        for prior, positions in layers[date - 1].items():
            if not positions & bit:
                continue
            for after, pad in archive.turn.ground_moves(prior):
                if checks >= late.TRACE_LIMIT or monotonic() >= deadline:
                    return dict(interrupted=date, checks=checks)
                checks += 1
                if after == motion:
                    break
            else:
                continue
            break
        else:
            raise AssertionError((date, motion, loss))
        date, motion = date - 1, prior
        pads.append(pad)


def forward(phase, goals, allowed, release, origins):
    deadline, limit = monotonic() + TIME_CAP, MOVES[phase]
    counts = Counter(advances=0, phase_advances=0, full_speed_added=0, slower_added=0, peak=0)
    active, layers, matches, details = {}, {}, {}, {}
    problem = None
    for date in range(START, max(goals) + 1):
        current, gates = defaultdict(int), release.get(date, {})
        for motion, positions in active.items():
            width = positions.bit_count()
            for after, _ in archive.turn.ground_moves(motion):
                if counts["advances"] + width > limit or monotonic() >= deadline:
                    problem = dict(date=date, limit="movement" if counts["advances"] + width > limit else "time")
                    break
                counts["advances"] += width
                counts["phase_advances"] += 1
                moved = positions << (CAP - after[0])
                if ordinary := moved & allowed[date].get(after[0], 0):
                    current[after] |= ordinary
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
        if date in origins:
            additions = {}
            for label, inputs in zip(("full_speed_added", "slower_added"), origins[date]):
                added = 0
                for motion, positions in inputs.items():
                    added += (positions & ~current[motion]).bit_count()
                    current[motion] |= positions
                counts[label] += added
                additions[label] = added
            details[date] = additions
        width = sum(bits.bit_count() for bits in current.values())
        counts["peak"] = max(counts["peak"], width)
        if width > WIDTH_CAP:
            problem = dict(date=date, limit="width")
            break
        layers[date] = active = current
        if date in (LAST, 7596, 7620, *goals):
            print(f"Signature {phase} f{date}: {width:,} states, {counts['advances']:,} moves", file=sys.stderr, flush=True)
    witness = None
    if matches:
        print(f"Signature {phase} found {len(matches)} exact release states", file=sys.stderr, flush=True)
        winner = min(matches, key=lambda key: matches[key][0][0])
        date, motion, loss = winner
        (score, support_date, support), air = matches[winner]
        witness = dict(start=recover(layers, origins, winner), release=date, release_x=(pace(date) - loss) / 16,
                       release_motion=motion, fall=list(air), support_date=support_date, support=support,
                       projection=score / 16)
    return dict(counts=counts, added_by_date=details, last_complete=max(layers, default=None),
                interrupted=problem, matches=len(matches), witness=witness)


def main():
    full_speed, prior, control_receipt = controls()
    _, tiles, prelock = archive.first.prelock.controls()
    builders = {0: archive.zero.backwards, 248: archive.first.phases.grounded.backward_falls}
    reports, audit_detail = {}, {}
    remaining = AUDIT_CAP
    for phase, builder in builders.items():
        goals, falls = builder(tiles)
        expected = {7630: 56} if phase == 0 else {7630: 416, 7631: 528}
        assert {date: len(rows) for date, rows in goals.items()} == expected
        previous = prior["phases"][str(phase)]
        assert json.loads(json.dumps(falls)) == previous["fall_gates"]
        release_rows = {date: {(x, motion[0]) for x, motion in states} for date, states in goals.items()}
        required = EDGES_PER_DATE * (max(goals) - START + sum(
            (date - START) * len(pairs) for date, pairs in release_rows.items()))
        if required > remaining:
            reports[phase] = dict(fall_gates=falls, audit=dict(interrupted="movement", required=required,
                                                              remaining=remaining, uncovered_dates=list(DATES)),
                                  roots=None, forward=None)
            continue
        audit_detail[phase] = []
        allowed, release, proof = audit(phase, goals, audit_detail[phase], previous["comparison"], remaining)
        assert proof["relaxations"] == required
        remaining -= required
        origins, roots = seeds(phase, allowed, full_speed, proof)
        result = forward(phase, goals, allowed, release, origins) if roots["complete"] else None
        reports[phase] = dict(fall_gates=falls, audit=proof, roots=roots, forward=result, movement_cap=MOVES[phase])
    OUT.mkdir(parents=True, exist_ok=True)
    compact_detail = json.dumps(audit_detail, sort_keys=True, separators=(",", ":")) + "\n"
    (OUT / "per-release-distance.json").write_text(compact_detail)
    result = dict(controls=control_receipt, prelock=prelock, phases=reports,
                  release_distance_sha256=sha256(compact_detail.encode()).hexdigest(),
                  width_cap=WIDTH_CAP, seconds_per_phase=TIME_CAP)
    encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
    (OUT / "comparison.json").write_text(encoded)
    print(encoded, end="")


if __name__ == "__main__":
    main()
