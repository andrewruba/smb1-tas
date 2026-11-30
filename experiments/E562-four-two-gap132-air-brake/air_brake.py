#!/usr/bin/env python3
"""Compare air braking before the stock NES World 4-2 source pipe."""

from collections import Counter
from functools import cache
from itertools import product
import json
from pathlib import Path
import shutil
import sys
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E562"
E551 = HERE.parent / "E551-four-two-gap132-precrest-force"
E558 = HERE.parent / "E558-four-two-gap132-source-force"
PARENT = E551 / "candidates/precrest-vine.fm2"
BASE = E558 / "candidates/capped-force-7167.fm2"
BRANCH, ROOT_DATE, SUPPORT_LIMIT, END = 7106, 7150, 7159, 7167
CAP, GAP, MOUTH, CAMERA = 40, 132, 1348 * 16, 1216
MAX_MOVES, MAX_WIDTH, MAX_ROOTS = 8_000_000, 140_000, 24

original_path = sys.path[:]
sys.path.insert(0, str(HERE.parent / "E351-four-two-fast-source-recovery"))
import recovery

# The collision model retains its legacy imports. The grounded brake
# uses a different file named model, so let it load its own implementation.
sys.path[:] = original_path
sys.modules.pop("model", None)
sys.path.insert(0, str(HERE.parent / "E550-four-two-gap132-vine-composition"))
import latch
from latch import brake, carry

GROUND_MOVE = tuple(pad for _, pad in brake.PLAIN)
GROUND_DOWN = tuple(pad for _, pad in brake.DOWN)
AIR_MOVE = (0, 1, 2, 3)
AIR_DOWN = tuple(pad | 4 for pad in AIR_MOVE)


class Pose(NamedTuple):
    x: int
    movement: tuple
    vertical: tuple


def pose(row):
    return Pose(carry.x16(row), brake.movement(row), recovery.vstate(row))


def ready(row):
    return (carry.live(row) and row[0x490] == 255 and row[0x785] == 0
            and row[0x754] == 1 and row[0x704] == 0
            and carry.x16(row)//16 - carry.camera(row) == GAP
            and row[0x750:0x752] == bytes((47, 0)) and not latch.source_plant(row))


def actors_clear(row):
    return not any(row[0x0f + i] and 1300 <= row[0x6e+i]*256 + row[0x87+i] <= 1375
                   for i in range(6))


def controls():
    first = carry.load(E551 / "evidence.json")["vine"]
    stock, sha = carry.pin_samples(PARENT, OUT.parent / "E551/fceux-precrest-vine-offscreen")
    assert (carry.digest(PARENT), sha) == (first["movie_sha256"], first["trace_sha256"])
    known = carry.load(E558 / "evidence.json")["pinned"]
    score, recorded_sha = carry.pin_samples(BASE, OUT.parent / "E558/fceux-capped-force-entry-offscreen")
    assert (carry.digest(BASE), recorded_sha) == (known["movie_sha256"], known["trace_sha256"])
    assert stock[min(score)] == score[min(score)] and known["latch"] == END
    inherited = {f: stock[f] for f in range(ROOT_DATE, min(score))} | score
    terrain = recovery.terrain(stock[ROOT_DATE])
    assert (terrain[(1344, 160)], terrain[(1360, 160)]) == (0x10, 0x11)
    assert all(ready(stock[f]) and actors_clear(stock[f]) and recovery.terrain(stock[f]) == terrain
               for f in range(ROOT_DATE, SUPPORT_LIMIT + 1))
    assert all(actors_clear(inherited[f]) and recovery.terrain(inherited[f]) == terrain
               for f in range(ROOT_DATE, END + 1))
    return stock, inherited, terrain, dict(approach_sha256=sha, entry_sha256=recorded_sha,
                                          approach_movie_sha256=carry.digest(PARENT),
                                          entry_movie_sha256=carry.digest(BASE))


def approaches(stock, terrain):
    schedules = {}
    for launch, hold in product(range(7107, 7111), range(14, 32)):
        name = f"j{launch}-a{hold}"
        schedules[name] = carry.route(BRANCH, SUPPORT_LIMIT, [(launch, hold)])
    carry.OUT = OUT
    job = carry.job_for(PARENT, BRANCH, SUPPORT_LIMIT, schedules.items(), ((BRANCH, SUPPORT_LIMIT),))
    assert job["limits"]["max_emulated_frames"] <= 13_000
    tapes, receipt = carry.batch("tall-jumps", PARENT, job, True)
    assert all(row == stock[f] for f, row in tapes.pop("baseline").items())
    live = {}
    placements = Counter()
    roots = {}
    for name, samples in tapes.items():
        launch = int(name[1:5])
        if samples[launch-1][0x1d] != 0:
            continue
        if not all(ready(samples[f]) and actors_clear(samples[f]) and samples[f][0x57] == CAP
                   and carry.x16(samples[f]) == carry.x16(stock[f])
                   and recovery.terrain(samples[f]) == terrain for f in range(ROOT_DATE, SUPPORT_LIMIT+1)):
            continue
        first = next((f for f in range(ROOT_DATE, SUPPORT_LIMIT+1) if latch.floor(samples[f])), None)
        if first is None or samples[ROOT_DATE][0x0d] & 128:
            continue
        placements[first] += 1
        live[name] = (first, samples)
        key = pose(samples[ROOT_DATE])
        if key not in roots or (first, name) < roots[key]:
            roots[key] = first, name
    ranked = sorted(roots.items(), key=lambda item: (item[1][0], item[1][1]))[:MAX_ROOTS]
    picked = {p: name for p, (_, name) in ranked}
    summary = dict(native_steps=receipt["advances"], native_trace_sha256=receipt["trace_sha256"],
                   schedules=receipt["trials"], landing_dates=dict(sorted(placements.items())),
                   distinct_roots=len(roots), chosen=[dict(case=name, landing=live[name][0],
                   root=carry.pose(ROOT_DATE, live[name][1][ROOT_DATE])) for name in picked.values()])
    return picked, live, schedules, summary


def mover(terrain):
    resolve = recovery.collision_model(terrain)

    @cache
    def horizontal(movement, pad, grounded):
        return brake.step(movement, *brake.input_class(pad, grounded, grounded))

    @cache
    def vertical(state):
        return state if state[-1] == 0 else recovery.gravity.fall(state, False)

    def update(before, pad):
        movement = horizontal(before.movement, pad, before.vertical[-1] == 0)
        if movement[0] < 0:
            return None
        x = before.x + movement[0]
        if x//16 - GAP > CAMERA:
            return None
        next_vertical = vertical(before.vertical)
        shove, next_vertical, pipe, mask = resolve(x, movement[0], movement[4], next_vertical)
        if shove or mask != 255 or next_vertical[0] > 192:
            return None
        return Pose(x, movement, next_vertical), pipe

    return update


def model_control(update, history, last):
    for f in range(ROOT_DATE+1, last+1):
        old, new = history[f-1], history[f]
        result = update(pose(old), new[0x6fc])
        assert result is not None, (f, pose(old), pose(new))
        after, pipe = result
        assert after == pose(new), (f, after, pose(new))
        assert after.x//16 - GAP == carry.camera(new)
        if new[0x0e] == 3:
            assert pipe and new[0x6ff] == 0
    return last - ROOT_DATE


def screen(roots, update, deadline=END, grant=0):
    brake.MAX_EXTRA = grant
    brake.pace_possible.cache_clear()
    frontier = {start: (name, b"") for start, name in roots.items()}
    seen, moves, widths, best, closest = Counter(), 0, [], None, None
    limit = None
    for f in range(ROOT_DATE+1, deadline+1):
        following = {}
        for before, (name, history) in frontier.items():
            ground = before.vertical[-1] == 0
            if before.x >= MOUTH - grant and (not grant or f == deadline):
                for pad in GROUND_DOWN if ground else AIR_DOWN:
                    moves += 1
                    shifted = before
                    extra = 0
                    if grant:
                        horizontal = brake.step(before.movement, *brake.input_class(pad, ground, ground))
                        extra = brake.extra_pace(before.x, horizontal[0], GAP)
                        if extra is None:
                            continue
                        shifted = before._replace(x=before.x+extra)
                    trial = update(shifted, pad)
                    if trial is None or not trial[1] or trial[0].x//16 != shifted.x//16:
                        continue
                    if grant:
                        diagnostic = extra, before.x, before.movement[0], name, trial[0].x
                        if closest is None or diagnostic < closest:
                            closest = diagnostic
                        continue
                    seen[f] += 1
                    rank = f, before.movement[0], -before.x, name, history + bytes((pad,))
                    if best is None or rank < best[0]:
                        best = rank, trial[0]
            if f < deadline:
                for pad in GROUND_MOVE if ground else AIR_MOVE:
                    moves += 1
                    trial = update(before, pad)
                    if trial is None:
                        continue
                    after = trial[0]
                    if brake.pace_possible(after.movement[0], after.x, deadline-f):
                        following.setdefault(after, (name, history + bytes((pad,))))
            if moves >= MAX_MOVES or len(following) > MAX_WIDTH:
                limit = f
                break
        widths.append((f, len(frontier)))
        if limit is not None:
            break
        frontier = following
    report = dict(moves=moves, widths=widths, cut_at=limit, safe_entries=dict(sorted(seen.items())))
    if grant:
        report["hypothetical_grant"] = grant/16
        report["closest"] = None
        if closest is not None:
            extra, x, raw, name, terminal = closest
            report["closest"] = dict(extra_pixels=extra/16, preceding_x=x/16, raw=raw,
                                     case=name, terminal_x=terminal/16)
    return best, report


def verify(name, path, date, expected, schedules, live, stock, update):
    tape = schedules[name][:ROOT_DATE - BRANCH] + tuple(brake.fm2(pad) for pad in path)
    job = carry.job_for(PARENT, BRANCH, date, [("leading-brake", tape)], ((ROOT_DATE, date),))
    carry.OUT = OUT
    samples, proof = carry.batch("leading-brake", PARENT, job, True)
    assert all(stock[f] == row for f, row in samples["baseline"].items() if f in stock)
    native = samples["leading-brake"]
    _, donor = live[name]
    assert native[ROOT_DATE] == donor[ROOT_DATE]
    model_control(update, native, date)
    assert pose(native[date]) == expected and native[date][0x0e] == 3
    assert native[date][0x750:0x752] == bytes((47, 0)) and native[date][0x6ff] == 0
    movie = OUT / proof["batch"] / "candidates/leading-brake.fm2"
    assert carry.digest(movie) == proof["candidates"][movie.name]
    parent = carry.fm2.read_movie(PARENT)[3]
    destination = carry.fm2.read_movie(movie)[3]
    assert destination[:BRANCH] == parent[:BRANCH] and destination[date:] == parent[date:]
    assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(parent, destination, strict=True))
    latch.OUT = OUT
    pinned, sha = latch.original_start(movie, f"source-{date}", ROOT_DATE, 7248)
    assert all(pinned[f] == row for f, row in native.items())
    mouth = pinned[date]
    camera = carry.camera(mouth)
    assert all(pinned[f][0x750:0x752] == bytes((47, 0)) and carry.camera(pinned[f]) == camera
               for f in range(date, date+49))
    room = next(f for f in range(date+49, 7249)
                if carry.live(pinned[f]) and carry.camera(pinned[f]) == 0
                and pinned[f][0x750:0x752] == bytes((47, 0)))
    keep = HERE / "candidates" / f"source-{date}.fm2"
    keep.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, keep)
    return dict(movie=keep.relative_to(HERE).as_posix(), movie_sha256=carry.digest(keep),
                trace_sha256=sha, exact_samples=len(native), intended_room=room,
                latch=carry.pose(date, mouth))


def run():
    stock, inherited, terrain, control = controls()
    update = mover(terrain)
    control["matched_steps"] = model_control(update, inherited, END)
    roots, live, schedules, initial = approaches(stock, terrain)
    initial["matched_approach_steps"] = sum(model_control(update, live[name][1], SUPPORT_LIMIT)
                                            for name in roots.values())
    best, report = screen(roots, update)
    if best is not None:
        (date, raw, minus_x, name, path), expected = best
        report["best"] = dict(date=date, preceding_x=-minus_x/16, preceding_raw=raw, case=name,
                              pads=list(map(brake.fm2, path)))
        before = inherited[END-1]
        if date < END or (raw, minus_x) < (before[0x57], -carry.x16(before)):
            report["pinned"] = verify(name, path, date, expected, schedules, live, stock, update)
    result = dict(controls=control, approaches=initial, screen=report)
    if best is None or best[0][0] == END:
        result["7166_distance"] = screen(roots, update, END-1, CAP)[1]
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
