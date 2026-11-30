#!/usr/bin/env python3
"""Recheck stock NES floor acceleration and the following lift carry."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E492"
E489 = HERE.parent / "E489-four-two-post-bump-strip"
FIRST, HOLD, RELEASE, PROJECTION, BRIDGE, SHORE, LAST = 6949, 6953, 6961, 6971, 6982, 7044, 7055
TARGET_GAP, CAP, R, L, B, A = 122, 40, 1, 2, 64, 128
MOVIE = E489 / "candidates/j6974-a15.fm2"
PIN = OUT.parent / "E489/pin-lift-recover-j6974-a15-from-6926-minimal"


def module(name, relative):
    spec = spec_from_file_location(name, HERE.parent / relative)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


window = module("e492_floor", "E462-four-two-6969-lift-balance/balance.py")
gravity = module("e492_gravity", "E146-four-two-warp-opening-jumps/opening.py")
sys.path.insert(0, str(HERE.parent / "E320-four-two-fast-release-source"))
import carry


def trajectory(grounded, jumping, motion, pad):
    return window.physics.step(motion, *window.physics.input_class(pad, grounded, grounded and not jumping))


def original():
    rows, sha = carry.pin_samples(MOVIE, PIN)
    prior = carry.load(E489 / "evidence.json")["lift_carry"]["pinned"]["changed"]
    assert (sha, carry.digest(MOVIE)) == (prior["trace_sha256"], prior["movie_sha256"])
    assert (carry.x16(rows[FIRST]), rows[FIRST][0xCE], rows[FIRST][0x57], rows[FIRST][0x33],
            carry.camera(rows[FIRST]), rows[FIRST][0x785]) == (13706, 176, 17, 2, 739, 5)
    for f in range(FIRST + 1, PROJECTION + 1):
        x, old = window.motion(rows[f - 1])
        assert rows[f][0x1D] == 0 and rows[f][0xCE] == 176 and rows[f][0x490] == 255
        after = trajectory(True, False, old, rows[f][0x6FC])
        assert (x + after[0], after) == window.motion(rows[f]), f
        assert carry.camera(rows[f]) == carry.camera(rows[f - 1]) + (
            carry.x16(rows[f]) // 16 - x // 16 if not rows[f][0x785] else 0)
    return rows, dict(movie_sha256=prior["movie_sha256"], trace_sha256=sha, matched_ground=PROJECTION - FIRST,
                      start=carry.pose(FIRST, rows[FIRST]), held=carry.pose(HOLD, rows[HOLD]))


def side_height_bound():
    dates = {}
    for f in range(FIRST + 1, 6961):
        allowed = min(40, 17 + (f - 1 - FIRST) * 2)
        pos = 176, *gravity.leap(allowed)[1:]
        for _ in range(f, 6961):
            pos = gravity.fall(pos, True)
        dates[f] = (allowed, pos[0])
    assert all(y > 135 for _, y in dates.values())
    return dict(date_max_cache_and_min_y_at_6960=dates, minimum_y=min(y for _, y in dates.values()),
                latest_useful_reset=6960)


def model(rows):
    x, motion = window.motion(rows[FIRST])
    active = {(x, motion, -1): b""}
    floor = tuple(window.choices(True).values())
    air = tuple(window.choices(False).values())
    work, best_held, layers, possible = 0, 0, {}, {}
    stock = carry.x16(rows[PROJECTION])

    @cache
    def forecast(motion, updates, grounded):
        nonlocal work
        if not updates:
            return 0, motion[0]
        after = trajectory(grounded, False, motion, R | B)
        work += 1
        distance, raw = forecast(after, updates - 1, grounded)
        return distance + after[0], raw

    def keep(label, f, x, gap, motion, path, projected, speed):
        if speed != CAP or projected <= stock:
            return
        contender = (gap, projected, x, f, motion[1], path)
        if label not in possible or contender > possible[label]:
            possible[label] = contender

    for f in range(FIRST + 1, RELEASE + 1):
        if f > HOLD:
            for (x, motion, gap), prefix in active.items():
                if motion[2] < 25:
                    continue
                for pad in air:
                    after = trajectory(True, True, motion, pad | A)
                    distance, speed = forecast(after, PROJECTION - f, False)
                    updated = x + after[0]
                    keep(f"hop-{f}", f, updated, gap, after, prefix + bytes((pad | A,)),
                         updated + distance, speed)
                    work += 1
        following = {}
        for (x, motion, gap), prefix in active.items():
            for pad in floor:
                after = trajectory(True, False, motion, pad)
                work += 1
                if after[0] < 0:
                    continue
                updated = x + after[0]
                if f == HOLD:
                    best_held = max(best_held, updated)
                    gap = updated // 16 - 739
                if f >= HOLD and gap < TARGET_GAP:
                    continue
                if f > HOLD:
                    # Future dry X is monotone for the same motion and
                    # already released camera gap. Keep the farther X.
                    key = after, gap
                    if key not in following or following[key][0] < updated:
                        following[key] = updated, prefix + bytes((pad,))
                else:
                    following.setdefault((updated, after, gap), prefix + bytes((pad,)))
        if f > HOLD:
            active = {(x, motion, gap): prefix for (motion, gap), (x, prefix) in following.items()}
        else:
            active = following
        layers[f] = len(active)
        assert len(active) <= 100_000 and work <= 1_000_000

    for (x, motion, gap), path in active.items():
        distance, speed = forecast(motion, PROJECTION - RELEASE, True)
        keep("ground", 0, x, gap, motion, path, x + distance, speed)
    assert work <= 1_000_000
    selected = dict(sorted(possible.items(), key=lambda row: row[1], reverse=True)[:4])
    return selected, possible.get("ground"), dict(
        moves=work, ground_layers=layers, best_held_x16=best_held, best_held_gap=best_held // 16 - 739,
        projected={name: list(values[:-1]) + [list(values[-1])] for name, values in possible.items()},
    )


def schedules(selected):
    tests = {}
    for name, (_, _, _, launch, _, path) in selected.items():
        holds = (1, 3, 6) if launch else (0,)
        for first_hold, lift in product(holds, (0, 6973, 6974, 6975)):
            pads = dict.fromkeys(range(FIRST + 1, LAST + 1), R | B)
            pads.update(enumerate(path, FIRST + 1))
            for f in range(launch + 1, launch + first_hold):
                pads[f] |= A
            for f in range(lift, lift + 15) if lift else ():
                pads[f] |= A
            tests[f"{name}-a{first_hold}-lift{lift}"] = tuple(window.controller_text(mask) for mask in pads.values())
    assert len(tests) <= 48
    return tests


def floor_schedules(ground):
    prefixes = {f"lr{count}": bytes((R | L | B,)) * count for count in range(1, 5)}
    if ground:
        prefixes["projected"] = ground[-1]
    tests, seen = {}, set()
    for (name, prefix), lift, hold in product(prefixes.items(), range(6970, 6976), (15, 17)):
        pads = dict.fromkeys(range(FIRST + 1, LAST + 1), R | B)
        pads.update(enumerate(prefix, FIRST + 1))
        for f in range(lift, lift + hold):
            pads[f] |= A
        recipe = tuple(window.controller_text(mask) for mask in pads.values())
        if recipe not in seen:
            tests[f"{name}-lift{lift}-a{hold}"] = recipe
            seen.add(recipe)
    assert len(tests) <= 60
    return tests


def replay(stage, tests, rows, budget):
    carry.OUT = OUT
    job = carry.job_for(MOVIE, FIRST, LAST, tests.items(), ((FIRST, LAST),))
    assert job["limits"]["max_emulated_frames"] <= budget
    observed, receipt = carry.batch(stage, MOVIE, job, True)
    assert observed.pop("baseline") == {f: rows[f] for f in range(FIRST, LAST + 1)}
    return observed, receipt


def mark(ram):
    x = carry.x16(ram)
    return [x, ram[0xCE], ram[0x57], x // 16 - carry.camera(ram), ram[0x1D], ram[0xE]]


def confirm(batches, rows):
    useful = []
    for observed, receipt in batches:
        for label, trace in observed.items():
            shore = trace[LAST]
            x, y, speed, gap, state, _ = mark(shore)
            if (carry.live(shore) and (y, speed, state) == (176, CAP, 0)
                    and gap >= TARGET_GAP and x >= carry.x16(rows[LAST])
                    and (x, gap) > (carry.x16(rows[LAST]), TARGET_GAP)):
                useful.append((gap, x, label, trace, receipt))
    if not useful:
        return None
    _, _, winner, winning_trace, receipt = max(useful, key=lambda row: row[:3])
    tape = OUT / receipt["batch"] / "candidates" / f"{winner}.fm2"
    assert carry.digest(tape) == receipt["candidates"][tape.name]
    window.OUT, window.FIRST, window.LAST = OUT, FIRST, LAST
    pinned, sha = window.pin(tape, "restart")
    assert pinned == winning_trace
    retained = HERE / "candidates/second-strip-floor-restart.fm2"
    retained.parent.mkdir(exist_ok=True)
    shutil.copyfile(tape, retained)
    return dict(label=winner, batch=receipt["batch"], movie=retained.relative_to(HERE).as_posix(),
                sha256=carry.digest(retained), trace_sha256=sha, matched_samples=len(pinned),
                points=[carry.pose(f, pinned[f]) for f in CHECKPOINTS])


CHECKPOINTS = (HOLD, PROJECTION, BRIDGE, SHORE, LAST)


def summarize(observed, receipt, rows):
    receipt = {key: value for key, value in receipt.items() if key != "candidates"}
    shore = carry.x16(rows[LAST])
    dry = {label: trace for label, trace in observed.items() if mark(trace[LAST])[1:] == [176, CAP, TARGET_GAP, 0, 8]
           and carry.live(trace[LAST])}
    leaders = {}
    for label, trace in dry.items():
        prefix = label.split("-", 1)[0]
        value = carry.x16(trace[LAST]) - shore
        leaders[prefix] = max(leaders.get(prefix, 0), value)
    first = max(observed.values(), key=lambda trace: carry.x16(trace[PROJECTION]))
    return dict(receipt=receipt, dry_shore=len(dry), dry_shore_delta_x16_by_prefix=leaders,
                best_6971=carry.pose(PROJECTION, first[PROJECTION]),
                bridge_given_gap=max((carry.x16(trace[BRIDGE]) for trace in dry.values()), default=None))


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, proof = original()
    selected, ground, forecast = model(rows)
    batches = [replay("carry", schedules(selected), rows, 13_000),
               replay("held-carry", floor_schedules(ground), rows, 16_000)]
    pinned = confirm(batches, rows)
    proof["checkpoints"] = [mark(rows[f]) for f in CHECKPOINTS]
    return dict(checkpoint_frames=CHECKPOINTS, checkpoint_fields=["x16", "y", "raw_x", "gap", "state", "engine"],
                control=proof, side_bound=side_height_bound(), model=forecast,
                native=[summarize(observed, receipt, rows) for observed, receipt in batches], pinned=pinned)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
