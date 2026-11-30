#!/usr/bin/env python3
"""Carry the measured renewed camera hold into the intended source pipe."""

import argparse
import json
import shutil

from refresh import HERE, OUT, SOURCE, at, arc, carry, dry, room, source


AIR, FLOOR, UNHELD, LIMIT, END = 7158, 7162, 7162, 7169, 7246
LEFT_MOUTH, RIGHT_MOUTH, CAMERA = 1348 * 16, 1357 * 16, 1216


def verified_start():
    record = carry.load(HERE / "evidence.json")["selected"]["early"]
    movie = HERE / record["movie"]
    rows, trace = carry.pin_samples(movie, OUT / record["archive"])
    assert (carry.digest(movie), trace) == (record["movie_sha256"], record["trace_sha256"])
    assert rows[AIR][0x785] == 4 and rows[FLOOR][0x785] == 0
    assert arc.footing(rows[FLOOR], 128, 1344, 1376)
    assert carry.x16(rows[FLOOR]) == 1344 * 16 and carry.camera(rows[FLOOR]) == 1212
    resolve = verified_motion(rows)
    return movie, rows, resolve, dict(record, matched_movement=LIMIT - AIR)


def verified_motion(rows, first=AIR):
    tiles = dry.recovery.terrain(rows[first])
    assert all(dry.recovery.terrain(rows[f]) == tiles for f in range(first, LIMIT + 1))
    assert all(abs(carry.x16(rows[f]) // 16 - x) > 17
               for f in range(first, LIMIT + 1) for _, _, x, _ in arc.inventories(rows[f]))
    resolve = dry.recovery.collision_model(tiles)
    for f in range(first + 1, LIMIT + 1):
        before = dry.observed(rows[f - 1])
        ground = before.vertical[-1] == 0
        pad = rows[f][0x6fc]
        assert not pad & 128 and rows[f][0x785] == max(0, UNHELD - f)
        pose, whole, _ = advance(before, dry.entry.input_class(pad, ground, ground), f, resolve)
        assert (pose, whole) == (dry.observed(rows[f]), carry.signed(rows[f][0x6ff]))
    return resolve


def advance(before, inputs, date, resolve):
    step = dry.advance(before, inputs, resolve)
    assert step.sides == 255 and step.shove == 0
    after = step.pose
    whole = after.x // 16 - before.x // 16
    assert step.scroll == max(0, whole)
    if date < UNHELD:
        after = after._replace(camera=before.camera)
    return after, whole, step.pipe


def screen(ram, start, resolve, deadline=LIMIT, prune=False):
    active = {dry.observed(ram): b""}
    work, layers = 0, {}
    for date in range(start + 1, deadline + 1):
        following, winners = {}, []
        for pose, history in active.items():
            ground = pose.vertical[-1] == 0
            if pose.x + 40 >= LEFT_MOUTH:
                for inputs, pad in dry.choices(ground, True):
                    after, whole, pipe = advance(pose, inputs, date, resolve)
                    work += 1
                    if pipe and whole == 0 and after.camera <= CAMERA:
                        assert LEFT_MOUTH <= after.x < RIGHT_MOUTH
                        winners.append((after.camera, -after.x, history + bytes((pad,)), after))
            if date < deadline:
                for inputs, pad in dry.choices(ground, False):
                    after, _, _ = advance(pose, inputs, date, resolve)
                    work += 1
                    if prune and not enough_pace(after, date, deadline):
                        continue
                    if after.camera <= CAMERA:
                        following.setdefault(after, history + bytes((pad,)))
        assert work <= 2_000_000 and len(following) <= 150_000
        layers[date] = dict(states=len(following), entries=len(winners))
        if winners:
            _, _, pads, after = min(winners)
            return (date, pads, after), dict(moves=work, layers=layers,
                                           first=dry.summary(date, after), pads=dry.masks(pads))
        active = following
    return None, dict(moves=work, layers=layers, first=None)


def enough_pace(pose, date, deadline):
    raw = max(0, pose.motion[0])

    def maximum(frames):
        return pose.x + sum(min(40, raw + 2 * n) for n in range(1, frames + 1))

    if maximum(deadline - date - 1) < LEFT_MOUTH:
        return False
    if date == FLOOR:
        return pose.vertical[0] == 128 and pose.vertical[-1] == 0
    return date > FLOOR or maximum(FLOOR - date) >= 1332 * 16


def replay(movie, rows, start, result, play, name="renewed-source-entry", batch="legal-source-entry"):
    room.OUT = source.OUT = OUT
    date, pads, expected = result
    tapes, receipt = room.batch(batch, movie, start, END, {name: tuple(dry.masks(pads))}, rows, 8500, play)
    native = tapes[name]
    target = room.candidate(name, receipt)
    retained = HERE / "candidates" / f"{name}.fm2"
    if play and not retained.exists():
        shutil.copyfile(target, retained)
    assert carry.digest(target) == carry.digest(retained)
    a, b = (carry.fm2.read_movie(path)[3] for path in (movie, retained))
    assert a[:start] == b[:start] and a[date:] == b[date:]
    assert all(old[0::2] == new[0::2] for old, new in zip(a, b))
    verified, proof = source.pin(retained, name, start, END, play)
    assert verified == native
    assert (dry.observed(verified[date]), verified[date][0x0e], verified[date][0x6ff]) == (expected, 3, 0)
    for f in range(date, date + 49):
        r = verified[f]
        assert r[0x0e] == 3 and r[0x750:0x752] == SOURCE and carry.camera(r) == expected.camera
    ready = next(f for f in range(date + 49, END + 1) if room.ready(verified[f]) and carry.camera(verified[f]) == 0)
    return dict(movie=retained.relative_to(HERE).as_posix(), matched=len(verified), native=source.trimmed(receipt),
                latch=at(date, verified[date]), ready=at(ready, verified[ready]), **proof)


def run(play):
    movie, rows, resolve, control = verified_start()
    leading, comparisons = [], {}
    for start in (AIR, FLOOR):
        result, comparisons[start] = screen(rows[start], start, resolve)
        if result:
            leading.append((result[0], result[2].camera, -result[2].x, start, result))
    if leading:
        _, _, _, start, result = min(leading)
        witnessed = replay(movie, rows, start, result, play)
    else:
        witnessed = None
    return dict(control=control, comparisons=comparisons, pinned=witnessed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
