#!/usr/bin/env python3
"""Check movement retained by a first normal ceiling bump on the 4-2 shelf."""

from collections import Counter
from functools import cache
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
sys.path.insert(0, str(EXPERIMENTS / "E378-four-two-ceiling-rebound-gap"))
import refine


model, shelf, carry, gap = refine.model, refine.shelf, refine.carry, refine.gap
FIRST, LAST, END = 6812, 6816, shelf.CHECK
TILE = (496, 80)
MOVE_LIMIT, WIDTH_LIMIT = 12_000_000, 300_000
E353 = ROOT / "local/experiments/E353"


def bump(terrain, before, pad):
    grounded = before.state == 0
    launch = grounded and bool(pad & 128) and not before.previous_a
    motion = shelf.steer(before.motion, pad & 127, grounded, launch, before.sides)
    x_probe = ((before.x + motion[0]) // 16 + 8) & ~15
    after = shelf.move(terrain, before, pad)
    if (x_probe, (after.y + 18) & ~15) != TILE or after.state != 1 or after.vy != 1:
        return None
    assert 68 <= after.y <= 77 and terrain[TILE] == 0x52
    return after._replace(vy=0)


def controls():
    roots, verified = model.controls()
    extra, phase_controls = model.expand(roots)
    roots.update(extra)
    assert len(roots) <= 14
    static = next(iter(roots.values()))[2]
    assert all(terrain == static for _, _, terrain in roots.values())
    rows, pin = carry.pin_samples(EXPERIMENTS / "E353-four-two-brick-bump-carry/candidates/early-brick-bump.fm2",
                                  E353 / "pinned-bump")
    tiles = gap.terrain(rows[shelf.START])
    assert all(tiles[cell] == tile for cell, tile in static.items())
    proof = []
    for case in carry.load(E353 / "native.json")["cases"]:
        movie = ROOT / case["path"]
        folder = movie.parent.parent
        receipt = carry.load(folder / "run.json")
        assert receipt["status"] == "complete" and receipt["outputs_sha256"]["trace.csv"] == carry.digest(folder / "trace.csv")
        assert carry.digest(movie) == case["sha256"]
        date = case["frame"]
        samples = {frame: ram for name, frame, ram in carry.observed(folder)
                   if name == movie.stem and frame in (date - 1, date)}
        old, new = samples[date - 1], samples[date]
        assert old[0x784] == 0 and new[0x784] == 16 and gap.terrain(new)[TILE] == 0x23
        assert new[0x0F:0x15] == bytes(6)
        fact = shelf.observed(new)
        assert bump(static, shelf.observed(old), new[0x6FC]) == fact
        proof.append(dict(frame=date, x=fact.x / 16, y=fact.y, speed=fact.motion[0], cache=fact.motion[2],
                          camera=fact.camera, phase=[fact.force, fact.fraction, fact.fall], movie_sha256=case["sha256"]))
        if date == 6813:
            assert new == rows[date] and old == rows[date - 1]
    assert len(proof) == 5 and all(6813 <= u["frame"] <= 6815 for u in proof)
    return roots, tiles, dict(shelf=verified, phases=phase_controls, head_controls=proof, head_pin_sha256=pin)


@cache
def drop(y, force, fraction, down):
    return refine.rebound.upper.fall_samples(y, 0, force, fraction, down, 32)


def fast_block(raw, cap, updates):
    return sum(min(cap, max(0, raw) + (255 + 456 * step) // 256) for step in range(1, updates + 1))


def after_bump(state, date, tiles, projection):
    raw, cache_value = state.motion[0], state.motion[2]
    cap = 40 if max(abs(raw), cache_value) >= 25 else 24
    fall = drop(state.y, state.force, state.fraction, state.fall)
    land_age = next(i for i, y in enumerate(fall, 1) if y >= 112)
    assert 112 <= fall[land_age - 1] <= 116
    first_problem = None
    for age, y in enumerate(fall[:land_age], 1):
        # The bouncing ceiling row can be empty or restored. Treat any
        # such sample as an unverified earlier interaction, not as air.
        west = ((state.x - cap * age) // 16) & ~15
        east = (((state.x + cap * age) // 16) + 13) & ~15
        for column in range(west, east + 1, 16):
            surfaces = [(column, (y + 24) & ~15)]
            if age < land_age:
                surfaces.append((column, (y + 32) & ~15))
            if any(tiles.get(cell) != 0 for cell in surfaces):
                first_problem = (age, y, column)
                break
        if first_problem:
            break

    room = END - date
    if first_problem or room < land_age:
        x, speed = state.x, max(0, raw)
        separation = x - 16 * state.camera
        held, remaining = max(0, state.timer - 1), room
    else:
        advance = fast_block(raw, cap, land_age)
        x = state.x + advance
        speed = min(cap, max(0, raw) + (255 + 456 * land_age) // 256)
        held = max(0, state.timer - 1)
        gap_before = state.x - 16 * state.camera + fast_block(raw, cap, min(held, land_age))
        separation = max(112, gap_before // 16) * 16 + 15 if land_age > held else gap_before
        held, remaining = max(0, held - land_age), room - land_age
    if projection.limited:
        return dict(cap=cap, earliest_support=date + land_age, unverified_probe=first_problem,
                    joint_x=None, pace_x=(x + refine.forward(speed, remaining)) / 16, eligible=True)
    try:
        extra = projection.best(remaining, separation, speed, held)
    except refine.BoundLimit:
        projection.limited = True
        extra = refine.NONE
    joint_x = x + extra if extra != refine.NONE else None
    return dict(cap=cap, earliest_support=date + land_age, unverified_probe=first_problem,
                joint_x=joint_x / 16 if joint_x is not None else None,
                pace_x=(x + refine.forward(speed, remaining)) / 16,
                eligible=projection.limited or (joint_x is not None and joint_x >= shelf.TARGET))


def compare(roots, tiles):
    projection = refine.Projection()
    checked_heads, outcomes = {}, {}
    moves = 0
    for label, (_, start, terrain) in roots.items():
        active = {start: b""}
        progress, stopped = Counter(), None
        for date in range(shelf.START + 1, LAST + 1):
            following = {}
            for previous, history in active.items():
                for pad in model.options(previous.state == 0):
                    if moves == MOVE_LIMIT:
                        stopped = (date, "movement limit")
                        break
                    moves += 1
                    progress["moves"] += 1
                    try:
                        now = model.move(terrain, previous, pad)
                    except model.TerrainChange:
                        outcome = bump(terrain, previous, pad) if date >= FIRST else None
                        if outcome is None:
                            progress["outside_head_family"] += 1
                        elif (date, outcome) not in checked_heads:
                            row = after_bump(outcome, date, tiles, projection)
                            row.update(model.position_summary(date, outcome), predecessor=label)
                            if row["eligible"]:
                                row["pads"] = list(history + bytes((pad,)))
                            checked_heads[date, outcome] = row
                            progress["new_head_states"] += 1
                        continue
                    except KeyError:
                        progress["outside_terrain"] += 1
                        continue
                    if not projection.permits(now, END - date, model.camera_possible):
                        progress["pace_camera_pruned"] += 1
                        continue
                    following.setdefault(now, history + bytes((pad,)))
                    if len(following) > WIDTH_LIMIT:
                        stopped = (date, "layer limit")
                        break
                if stopped:
                    break
            progress["peak"] = max(progress["peak"], len(following))
            active = following
            if stopped or not active:
                break
        outcomes[label] = dict(progress, final_date=date, interrupt=stopped)

    rows = list(checked_heads.values())
    ranking = lambda row: (row["joint_x"] or -1, row["pace_x"], row["x"])
    return dict(moves=moves, outcomes=outcomes, distinct_head_states=len(rows),
                running_head_states=sum(row["cap"] == 40 for row in rows),
                unverified_descent_probes=sum(bool(row["unverified_probe"]) for row in rows),
                leaders=sorted(rows, key=ranking, reverse=True)[:12],
                eligible=[row for row in rows if row["eligible"]][:12],
                projection=dict(states=projection.states, reset_checks=projection.reset_checks,
                                fallback=projection.fallback, limited=projection.limited))


if __name__ == "__main__":
    starts, terrain, proof = controls()
    print(json.dumps(dict(controls=proof, result=compare(starts, terrain)), indent=2))
