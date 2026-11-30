#!/usr/bin/env python3
"""Bound the dry frame-7546 roof arrivals below full running speed."""

from collections import Counter, defaultdict
import importlib.util
import json
from pathlib import Path
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E413"
E411 = HERE.parent / "E411-four-two-slower-first-roof-support"
E412 = HERE.parent / "E412-four-two-earliest-248-position-envelope"
START, CEILING, CAP = 7546, 757 * 16 + 1, 40
CONTROL_CAP, WIDTH_CAP, TIME_CAP = 8_000_000, 250_000, 120
REVERSE_CAP, REVERSE_TIME_CAP = 8_000_000, 45
RESIDUES = tuple(range(0, 256, 4))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


brake = load_module("last_air_brake", E411 / "brake.py")
earliest = load_module("earliest_248", E412 / "positions.py")
archive, stairs = brake.archive, brake.stairs
WEST = archive.first.WEST_SUPPORT


def check_flight(rows, launch, fraction):
    before = stairs.pose(rows[launch - 1])
    assert before.state == 0 and not before.previous_a and rows[launch][0x6FC] & 128
    for date in range(launch, START + 1):
        after = stairs.pose(rows[date])
        assert (date == launch and before.state == 0) or before.state in (1, 2)
        assert before.motion[0] == before.motion[2] and before.motion[0] >= 25
        assert after.x - before.x == after.motion[0]
        assert abs(before.motion[0] - after.motion[0]) <= 2
        assert before.sides == after.sides == 3 and before.motion[5] and after.motion[5]
        assert after.motion[6] == max(0, before.motion[6] - 1)
        assert not any(rows[date][i] for i in (0x704, 0x716, 0x747, 0x785))
        before = after
    assert (after.state, after.y, after.vy, after.force, after.fraction, after.fall) == (0, 32, 0, 0, fraction, 144)
    assert after.motion[6] == 0 and START - launch + 1 >= 10
    return dict(launch=launch, checked_flight_updates=START - launch + 1,
                fraction=fraction, raw=after.motion[0], x=after.x / 16,
                facing=after.motion[3])


def controls():
    parents, source = brake.controls()
    last_air = json.loads((E411 / "evidence.json").read_text())
    assert json.loads(json.dumps(source)) == last_air["observation"]["parents"]
    notes, samples = {}, {}
    for label, result in last_air["observation"]["cases"].items():
        movie = E411 / "candidates" / f"{label}.fm2"
        rows, sha = stairs.pinned(LOCAL / f"E411/fceux-{label}-001", movie, brake.BRANCH, START)
        assert result["eligible"] and result["samples"] == len(rows)
        assert result["trace_sha256"] == sha and result["movie_sha256"] == archive.digest(movie)
        assert brake.shifted.controller_edits(brake.phase.MOVIE, movie) == brake.RECIPES[label]
        notes[label] = dict(check_flight(rows, 7536, 56), movie_sha256=result["movie_sha256"], trace_sha256=sha)
        samples[label] = rows
    backed, preparation = brake.roots_for(parents, samples)
    assert len(backed) == 121 and json.loads(json.dumps(preparation)) == last_air["preparation"]

    shapes, receipt = earliest.controls()
    old_union = json.loads((E412 / "evidence.json").read_text())
    assert json.loads(json.dumps(receipt)) == old_union["receipt"]
    old = old_union["union"]
    assert (old["last_complete"], old["interrupted"], old["counts"]["matches"]) == (7631, None, 0)
    assert (receipt["terrain_sha256"], receipt["west_support"], receipt["ceiling"]) == (
        source["terrain_sha256"], WEST / 16, CEILING / 16)
    for facing, folder in ((1, "E400/fceux-roof-1-001"), (2, "E408/fceux-arrival-001")):
        _, _, movie, sha = shapes[facing]
        rows, trace_sha = earliest.stairs.pinned(LOCAL / folder, movie, 7533, START)
        assert trace_sha == receipt["controls"][facing]["trace_sha256"]
        notes[f"248-{facing}"] = dict(check_flight(rows, 7534, 136), movie_sha256=sha, trace_sha256=trace_sha)
    classify = archive.jump.envelope.falls.signature
    assert classify(56) == classify(0) and classify(136) == classify(248) and classify(0) != classify(248)
    return backed, dict(flights=notes, cap_line=receipt, retained_248_union=old,
                        e411_prior=last_air["continuation"], e411_preparation=preparation["supported"],
                        zero_gate_sha256=last_air["fall_gates"]["gate_sha256"], profile_248_falls=old_union["fall_gates"])


def position_bound():
    assert CAP == archive.CAP and CEILING - WEST == 17 and 16 + 14 > CEILING - WEST
    # The largest magnitude is the doubled airborne running friction.
    maximum_change = (456 + 255) // 256
    assert maximum_change == 2
    pairs, rows = set(), []
    for raw in range(39, 31, -1):
        deficit = CAP - raw
        minimum_loss = sum(max(0, deficit - maximum_change * i) for i in range(4))
        assert minimum_loss == (deficit + 1) ** 2 // 4
        ceiling = CEILING - minimum_loss
        positions = range(WEST, ceiling + 1)
        pairs.update((x, raw) for x in positions)
        rows.append(dict(raw=raw, minimum_loss=minimum_loss, positions=len(positions),
                         max_x=ceiling / 16 if positions else None))
    assert len(pairs) == 76 and rows[-1]["minimum_loss"] == 20 and not rows[-1]["positions"]

    # Retaining facing 3 requires an earlier effective L+R grounded turn.
    # That direction fails the high-cap running test even with B and a live timer.
    roof = brake.phase.roof
    third_facing = set()
    for facing in (1, 2, 3):
        for force in RESIDUES:
            for pad in (3, 67):
                axis = roof.advance((40, force, 40, facing, 1, True, 10), roof.input_class(pad, True, True))
                assert axis[3] == 3
                third_facing.add(axis[0])
    assert third_facing == {24}
    return sorted(pairs), dict(position_loss_budget=CEILING - WEST, speed_change_limit=maximum_change,
                               grounded_third_facing_raw=sorted(third_facing), by_raw=rows)


def pace(date):
    return CEILING + (date - START) * CAP


def forward(label, goals, origins, limit, width_cap=WIDTH_CAP):
    deadline = monotonic() + TIME_CAP
    necessary, releases = archive.bit_masks(goals, pace)
    counts = Counter(distinct_origins=len(origins), admitted_origins=0, added_origins=0, widest=0,
                     advances=0, phase_advances=0, matches=0)
    active, admitted = defaultdict(int), Counter(controller_backed=0, grant=0)
    for (x, motion), backed in origins.items():
        bit = 1 << (CEILING - x)
        if necessary[START].get(motion[0], 0) & bit:
            active[motion] |= bit
            admitted["controller_backed" if backed else "grant"] += 1
    counts["admitted_origins"] = counts["added_origins"] = counts["widest"] = admitted.total()
    layers, matches = {START: active}, {}
    problem = None
    for date in range(START + 1, max(goals) + 1):
        following, winning = defaultdict(int), defaultdict(int)
        allowed, gates = necessary[date], releases.get(date, {})
        for motion, locations in active.items():
            width = locations.bit_count()
            for after, _ in archive.turn.ground_moves(motion):
                if counts["advances"] + width > limit or monotonic() >= deadline:
                    problem = dict(date=date, limit="movement" if counts["advances"] + width > limit else "time")
                    break
                counts["advances"] += width
                counts["phase_advances"] += 1
                moved = locations << (CAP - after[0])
                ordinary = moved & allowed.get(after[0], 0)
                if ordinary:
                    following[after] |= ordinary
                if gates and (matched := moved & gates.get(after[:6], 0)):
                    winning[after] |= matched
            if problem:
                break
        if winning:
            matches[date] = winning
        if problem:
            break
        width = sum(bits.bit_count() for bits in following.values())
        counts["widest"] = max(counts["widest"], width)
        if width > width_cap:
            problem = dict(date=date, limit="width")
            break
        layers[date] = active = following
        if date in (7558, 7596, 7620, *goals):
            print(f"{label} f{date}: {width:,} states, {counts['advances']:,} moves", file=sys.stderr, flush=True)
    counts["matches"] = sum(bits.bit_count() for wins in matches.values() for bits in wins.values())
    return dict(counts=counts, last_complete=max(layers), interrupted=problem, admitted=admitted), layers, matches


def recover(goals, roots, layers, matches):
    deadline = monotonic() + REVERSE_TIME_CAP
    latest = max(matches)
    winning = {date: defaultdict(int, states) for date, states in matches.items()}
    checks = 0
    for date in range(latest, START, -1):
        predecessors = winning.setdefault(date - 1, defaultdict(int))
        selected = winning[date]
        for prior, positions in layers[date - 1].items():
            for after, _ in archive.turn.ground_moves(prior):
                if checks >= REVERSE_CAP or monotonic() >= deadline:
                    cap = "movement" if checks >= REVERSE_CAP else "time"
                    return dict(interrupted=dict(date=date, limit=cap), represented_checks=checks)
                if not (bits := selected.get(after, 0)):
                    continue
                width = positions.bit_count()
                if checks + width > REVERSE_CAP:
                    return dict(interrupted=dict(date=date, limit="movement"), represented_checks=checks)
                checks += width
                if overlap := positions & (bits >> (CAP - after[0])):
                    predecessors[prior] |= overlap
    hits = [(x, motion, backed) for (x, motion), backed in roots.items()
            if winning[START].get(motion, 0) & (1 << (CEILING - x))]
    assert hits
    witnesses = [dict(x=x / 16, motion=motion, controller_backed=backed) for x, motion, backed in hits]
    x, motion, backed = max(hits, key=lambda row: (row[2], row[0], row[1][0]))
    start, loss, pads = dict(x=x / 16, motion=motion, controller_backed=backed), CEILING - x, []
    for date in range(START + 1, latest + 1):
        motion, loss, pad = next((after, loss + CAP - after[0], pad)
                                 for after, pad in archive.turn.ground_moves(motion)
                                 if winning[date].get(after, 0) & (1 << (loss + CAP - after[0])))
        pads.append(pad)
        if matches.get(date, {}).get(motion, 0) & (1 << loss):
            release_x = pace(date) - loss
            (score, support_date, support), air = goals[date][release_x, (*motion[:6], 0)]
            path = dict(start=start, ground=pads, release=date, release_x=release_x / 16,
                        release_motion=motion, fall=list(air), support_date=support_date,
                        support=support, projection=score / 16)
            return dict(interrupted=None, represented_checks=checks, root_targets=witnesses, witness=path)
    raise AssertionError("Backward path never reached an exact release")


def compare():
    backed, receipt = controls()
    pairs, bound = position_bound()
    _, tiles, prelock = archive.first.prelock.controls()
    zero, fall_zero = archive.zero.backwards(tiles)
    assert fall_zero["gate_sha256"] == receipt["zero_gate_sha256"] and len(zero[7630]) == 56
    isolated, *_ = forward("E411 control", zero, dict.fromkeys(backed, True), CONTROL_CAP, 225_000)
    old = receipt["e411_prior"]
    isolated["matches_archive"] = isolated["counts"] == old["counts"] and isolated["last_complete"] == old["last_complete"]
    assert isolated["matches_archive"] and not isolated["interrupted"]

    profile_248, fall_248 = archive.first.phases.grounded.backward_falls(tiles)
    assert {date: len(gates) for date, gates in profile_248.items()} == {7630: 416, 7631: 528}
    assert json.loads(json.dumps(fall_248)) == receipt.pop("profile_248_falls")
    screen = {(x, (raw, force, raw, facing, 1, True, 0)): False
              for x, raw in pairs for facing in (1, 2) for force in RESIDUES}
    assert len(screen) == 9_728 and set(backed) <= screen.keys()
    arms = {}
    for phase, goals, falls, limit in ((0, zero, fall_zero, 20_000_000), (248, profile_248, fall_248, 65_000_000)):
        roots = screen | dict.fromkeys(backed, True) if phase == 0 else screen
        result, layers, matches = forward(f"signature {phase}", goals, roots, limit)
        if matches:
            print(f"Signature {phase}: found {result['counts']['matches']} exact releases", file=sys.stderr, flush=True)
        arms[phase] = dict(result, fall_gates=falls, movement_cap=limit,
                           seeded=dict(controller_backed=sum(roots.values()), grant=len(roots) - sum(roots.values())),
                           recovery=recover(goals, roots, layers, matches) if matches else None)
    return dict(receipt=receipt, bound=bound, prelock=prelock, isolated_411=isolated, width_cap=WIDTH_CAP,
                time_cap_per_arm=TIME_CAP, arms=arms)


if __name__ == "__main__":
    result = compare()
    encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "comparison.json").write_text(encoded)
    print(encoded, end="")
