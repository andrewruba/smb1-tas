#!/usr/bin/env python3
"""Measure stock NES 4-2 jumps from the verified early low pipe."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent
OUT = ROOT / "local/experiments/E564"
E518 = EXP / "E518-four-two-early-high-pipe-chain"
MOVIE = E518 / "candidates/third-high-pipe-repaired-suffix.fm2"
BASELINE = OUT.parent / "E518/fceux-repaired-minimal"
FIRST, CATWALK, HANDOFF, LOCK, END = 7410, 7431, 7465, 7596, 7940
A, CAP = 128, 40

sys.path.insert(0, str(EXP / "E560-four-two-earlier-room-continuation"))
import room
from room import carry, source
from audit import tile


def controls():
    recorded = carry.load(E518 / "evidence.json")["force_matched_suffix"]
    old, sha = carry.pin_samples(MOVIE, BASELINE)
    assert (carry.digest(MOVIE), sha) == (recorded["movie_sha256"], recorded["trace_sha256"])
    room_movies, audience = room.donors()
    donor, floor = room_movies["E122"]
    assert room.grounded(floor[7236], 176) and carry.x16(floor[7236]) == 24*16
    assert floor[7161][0x0e] == 3 and floor[7161][0x6ff] == 0
    assert all(floor[f][0x750:0x752] == bytes((47, 0)) for f in range(7161, 7237))
    _, _, _, leads = carry.fm2.read_movie(MOVIE)
    original = room.E122 / "candidates/world-eight-7711.fm2"
    _, _, _, inputs = carry.fm2.read_movie(original)
    assert leads[:7236] == inputs[:7236]
    assert all(carry.digest(source.GAME_DIR / p) == h for p, h in source.GAME_SOURCE.items())
    assert (carry.x16(old[FIRST]), old[FIRST][0xce], old[FIRST][0x1d], old[FIRST][0x57]) == (6673, 80, 0, 40)
    assert room.grounded(old[CATWALK], 32) and not room.grounded(old[CATWALK-1], 32)
    assert tile(old[CATWALK], 480, 64) and not tile(old[CATWALK], 464, 64)
    assert carry.x16(old[CATWALK-1])//16+12 < 480 <= carry.x16(old[CATWALK])//16+12
    assert room.world_eight(old[7711]) and room.eight_one(old[7933])
    return old, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=sha,
                     source_trace_sha256=audience["E122"]["trace_sha256"],
                     early_low=room.position(FIRST, old[FIRST]), first_catwalk=room.position(CATWALK, old[CATWALK]),
                     handoff=room.position(HANDOFF, old[HANDOFF]))


def cap(tape, old, end=HANDOFF):
    return all(room.ready(tape[f]) and tape[f][0x57] == CAP and carry.x16(tape[f]) == carry.x16(old[f])
               for f in range(FIRST, end+1))


def foot(tape):
    return next((f for f in range(CATWALK, HANDOFF+1) if room.grounded(tape[f], 32)), None)


def plan(jump, held):
    return carry.route(FIRST, HANDOFF, ((jump, held),))


def verify_foot(tape, f):
    r = tape[f]
    x = carry.x16(r)//16
    assert any(tile(r, ((x+dx)//16)*16, 64) for dx in (3, 12))
    assert room.grounded(r, 32) and r[0x433] == 0


def batch(label, end, schedules, original, budget, play):
    room.OUT = OUT
    return room.batch(label, MOVIE, FIRST, end, schedules, original, budget, play)


def run_grid(original, play):
    recipes = {f"j{f}-a{held}": (f, held) for f, held in product(range(7411, 7420), range(4, 17))}
    controls = {name: plan(*recipe) for name, recipe in recipes.items()}
    tapes, receipt = batch("jump", HANDOFF, controls, original, 15000, play)
    outcomes, profiles = {}, {}
    for name, tape in tapes.items():
        launch, _ = recipes[name]
        assert room.grounded(tape[launch-1], 80) and not tape[launch-1][0x0d] & A
        assert tape[launch][0x1d] == 1 and tape[launch][0x0d] & A
        landing = foot(tape)
        pace = cap(tape, original)
        if landing is not None:
            verify_foot(tape, landing)
        if landing is not None and pace:
            profiles.setdefault((landing, tape[landing][0x416], tape[landing][0x709]), name)
        outcomes[name] = dict(foot=landing, cap=pace, pace_x16=carry.x16(tape[HANDOFF]),
                              handoff_force=tape[HANDOFF][0x705])
    # Prefer the earliest observed landings with independent height phases.
    choices = sorted(profiles.items(), key=lambda entry: (entry[0][0], recipes[entry[1]][0], entry[1]))[:2]
    qualified = [name for _, name in choices]
    return controls, recipes, tapes, outcomes, qualified, dict(
        receipt=source.trimmed(receipt), eligible=sum(row["cap"] and row["foot"] is not None
                                                     for row in outcomes.values()),
        distinct_foot_phases=len(profiles), leaders=[dict(case=name, foot=room.position(foot(tapes[name]),
                                tapes[name][foot(tapes[name])])) for name in qualified])


def coasts(old, controls, recipes, tapes, qualified, play):
    plans, origin = {}, {}
    for name in qualified:
        tape, base = tapes[name], controls[name]
        takeoff, _ = recipes[name]
        start = next((f for f in range(takeoff+1, foot(tape)-2)
                      if all(tape[k][0x1d] == 1 and tape[k][0x57] == CAP and tape[k][0x33] == 1
                             for k in range(f-1, f+3))), None)
        if start is None:
            continue
        for length in (1, 2, 3):
            first = start-FIRST-1
            label = f"{name}-coast{length}"
            plans[label] = base[:first] + tuple("."+pad[1:] for pad in base[first:first+length]) + base[first+length:]
            origin[label] = (name, start, length)
    if not plans:
        return {}, {}, dict(receipt=dict(trials=0), measurements={})
    rows, receipt = batch("coast", HANDOFF, plans, old, 8500, play)
    observed = {}
    for name, tape in rows.items():
        stem, start, length = origin[name]
        assert all(tape[f] == tapes[stem][f] for f in range(FIRST, start))
        assert cap(tape, old) and foot(tape) == foot(tapes[stem])
        assert (tape[HANDOFF][0x705]-tapes[stem][HANDOFF][0x705]) % 256 == 28*length
        observed[name] = dict(start=start, held=length, source=stem,
                              force=tape[HANDOFF][0x705], foot=foot(tape), cap=True)
    return plans, rows, dict(receipt=source.trimmed(receipt), measurements=observed)


def handoff(ram):
    x = carry.x16(ram)
    return x, *(ram[i] for i in (0x57, 0x700, 0x705, 0x33, 0x45, 0x703, 0x783, 0x0d))


def follow(old, plans, tapes, play):
    routes, measured = {}, {}
    order = sorted(tapes, key=lambda name: (foot(tapes[name]) or HANDOFF+1, name))
    for name in order:
        tape = tapes[name]
        if cap(tape, old) and foot(tape):
            measured.setdefault(handoff(tape[HANDOFF]), name)
    for name in list(measured.values())[:8]:
        routes[name] = plans[name]
    if not routes:
        return {}, None, dict(distinct_handoffs=0)
    rows, receipt = batch("whole-room", END, routes, old, 13000, play)
    outcomes = {}
    for name, tape in rows.items():
        assert all(tape[f] == tapes[name][f] for f in range(FIRST, HANDOFF+1))
        at_lock = tape[LOCK]
        at = room.position(LOCK, at_lock)
        outcomes[name] = dict(room.score(tape), lock=at, pace_delta_x16=carry.x16(at_lock)-carry.x16(old[LOCK]))
    return rows, receipt, dict(distinct_handoffs=len(measured), receipt=source.trimmed(receipt), outcomes=outcomes)


def effects(old):
    brake = source.brake
    route = []
    for f in range(HANDOFF+1, 7525):
        before, after = old[f-1], old[f]
        on_floor = before[0x1d] == 0
        jump = on_floor and bool(after[0x6fc] & ~before[0x0d] & A)
        args = brake.input_class(after[0x6fc], on_floor, on_floor and not jump)
        assert brake.step(brake.movement(before), *args) == brake.movement(after)
        route.append(args)
    return route


def compatible(motion, inherited):
    brake = source.brake
    for args in inherited:
        motion = brake.step(motion, *args)
        if motion[0] != CAP:
            return False
    return True


def compare_offset(rows, outcomes):
    settled = [name for name, result in outcomes.items()
               if result["world_eight"] and not result["preparation"]["cost"]]
    for even in settled:
        motion = outcomes[even]["preparation"]["motion"]
        for west, result in outcomes.items():
            if west == even or not result["preparation"]["cost"] or result["preparation"]["motion"] != motion:
                continue
            cap_line = rows[even]
            shifted = rows[west]
            assert all(carry.x16(cap_line[f]) - carry.x16(shifted[f]) == 1 and cap_line[f][0x1d] == shifted[f][0x1d]
                       for f in range(HANDOFF, 7631))
            dates = (HANDOFF, LOCK, 7630, 7631, 7632, 7659, 7660, 7710)
            return {name: [room.position(f, rows[name][f]) for f in dates] for name in (even, west)}
    return None


def ground_retune(old, plans, tapes, family, play):
    brake = source.brake
    direct = ((65, carry.RIGHT), (64, carry.NEUTRAL), (66, carry.BRAKE))
    target = brake.movement(old[HANDOFF])
    inherited = effects(old)
    estimated, checks = {}, 0
    for family_case in family:
        parent = tapes[family_case]
        assert foot(parent) == CATWALK
        for f in range(CATWALK+1, HANDOFF+1):
            assert room.grounded(parent[f], 32)
            args = brake.input_class(parent[f][0x6fc], True, True)
            assert brake.step(brake.movement(parent[f-1]), *args) == brake.movement(parent[f])
        start = brake.movement(parent[CATWALK])
        states = {(start, 0, 0, False): ()}
        for f in range(CATWALK+1, HANDOFF+1):
            outgoing = {}
            for (motion, cost, used, previous), edits in states.items():
                for code, pad in direct:
                    changed = code != 65
                    if changed and (previous or used >= 3):
                        continue
                    checks += 1
                    assert checks <= 200_000
                    evolved = brake.step(motion, *brake.input_class(code, True, True))
                    new_cost = cost + CAP - evolved[0]
                    if not 0 <= new_cost <= 1:
                        continue
                    new_edits = edits + ((f, pad),) if changed else edits
                    outgoing.setdefault((evolved, new_cost, used+changed, changed), new_edits)
            states = outgoing
        for (motion, cost, _, _), edits in states.items():
            if motion[0] != CAP or not edits or not compatible(motion, inherited):
                continue
            key = (cost, motion)
            option = (family_case, edits)
            if key not in estimated or (len(edits), option) < (len(estimated[key][1]), estimated[key]):
                estimated[key] = option
    schedules, representatives = {}, {}
    for cost in (1, 0):
        options = [(key, value) for key, value in estimated.items() if key[0] == cost]
        options.sort(key=lambda e: (abs(e[0][1][1]-target[1]), e[0][1][2:] != target[2:],
                                    len(e[1][1]), e[1], e[0]))
        for n, ((_, motion), (parent, edits)) in enumerate(options[:3], 1):
            tag = f"{parent}-ground-{cost}-{n}"
            schedule = list(plans[parent])
            for f, pad in edits:
                schedule[f-FIRST-1] = pad
            schedules[tag] = tuple(schedule)
            representatives[tag] = dict(parent=parent, cost=cost, motion=motion, edits=edits)
    if not schedules:
        return {}, None, dict(checks=checks, eligible=len(estimated), outcomes={})
    rows, receipt = batch("ground-retune", END, schedules, old, 13000, play)
    outcomes = {}
    for name, tape in rows.items():
        prepped = representatives[name]
        expected = tapes[prepped["parent"]]
        assert all(tape[f] == expected[f] for f in range(FIRST, CATWALK+1))
        ram = tape[HANDOFF]
        assert carry.x16(old[HANDOFF])-carry.x16(ram) == prepped["cost"]
        assert brake.movement(ram) == prepped["motion"]
        assert all(tape[f][0x57] == CAP for f in range(HANDOFF, 7525))
        outcomes[name] = dict(room.score(tape), lock=room.position(LOCK, tape[LOCK]), preparation=prepped,
                              pace_delta_x16=carry.x16(tape[LOCK])-carry.x16(old[LOCK]))
    return rows, receipt, dict(checks=checks, eligible=len(estimated), outcomes=outcomes,
                               matched_sixteenth=compare_offset(rows, outcomes),
                               receipt=source.trimmed(receipt))


def pin(rows, receipts, goal, play):
    if not rows:
        return None
    rank = lambda name: (goal[name]["playable_8_1"] or 9999, goal[name]["world_eight"] or 9999,
                         goal[name]["at_7710"]["x16"] if goal[name]["world_eight"] else 99999, name)
    complete = [name for name in rows if goal[name]["world_eight"]]
    if complete:
        chosen, horizon = min(complete, key=rank), END
    else:
        chosen = min(rows, key=lambda name: (foot(rows[name]), -carry.x16(rows[name][LOCK]), name))
        horizon = HANDOFF
    source.OUT = OUT
    room.OUT = OUT
    movie = room.candidate(chosen, receipts[chosen])
    observations, proof = source.pin(movie, "early-low-pipe", 7161, horizon, play)
    assert all(observations[f] == rows[chosen][f] for f in range(FIRST, horizon+1))
    assert observations[7161][0x0e] == 3 and observations[7161][0x6ff] == 0
    assert room.grounded(observations[7236], 176)
    assert all(observations[f][0x750:0x752] == bytes((47, 0)) for f in range(7161, 7237))
    before, after = carry.fm2.read_movie(MOVIE)[3], carry.fm2.read_movie(movie)[3]
    assert before[:FIRST] == after[:FIRST] and before[HANDOFF:] == after[HANDOFF:]
    assert all(a[0::2] == b[0::2] for a, b in zip(before, after))
    kept = HERE / "candidates/early-low-pipe.fm2"
    if play and not kept.exists():
        kept.parent.mkdir(exist_ok=True)
        kept.write_bytes(movie.read_bytes())
    assert carry.digest(kept) == proof["movie_sha256"]
    first = foot(rows[chosen])
    return dict(case=chosen, movie=kept.relative_to(HERE).as_posix(), matches=horizon+1-FIRST,
                foot=room.position(first, observations[first]), handoff=room.position(HANDOFF, observations[HANDOFF]),
                final=goal[chosen] if horizon == END else None, **proof)


def run(play, original_start):
    old, proof = controls()
    plans, recipes, tapes, table, selected, grid_result = run_grid(old, play)
    coasting, new, coasts_result = coasts(old, plans, recipes, tapes, selected, play)
    pads, traces = plans | coasting, tapes | new
    rows, receipt, result = follow(old, pads, traces, play)
    retuned, additional_receipt, additional = {}, None, None
    if rows and all(not v["world_eight"] and v["pace_delta_x16"] == -1 for v in result["outcomes"].values()):
        family = [selected[0], *(name for name in coasting if name.startswith(f"{selected[0]}-"))]
        retuned, additional_receipt, additional = ground_retune(old, pads, traces, family, play)
    receipts = {name: receipt for name in rows} | {name: additional_receipt for name in retuned}
    scores = result.get("outcomes", {}) | (additional["outcomes"] if additional else {})
    final = pin(rows | retuned, receipts, scores, play) if original_start else None
    return dict(controls=proof, jump=grid_result, coasts=coasts_result, follow=result,
                ground=additional, pinned=final, outcomes=table)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--pin", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.play, args.pin), indent=2))
