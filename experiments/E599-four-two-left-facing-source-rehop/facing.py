#!/usr/bin/env python3
"""Prepare a different facing for the early camera-held 4-2 source rehop."""

import argparse
import csv
from itertools import product
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
OUT = EXP.parent / "local/experiments/E599"
E593 = EXP / "E593-four-two-first-body-row-brake"
SHORE, ORIGIN, BODY, END, DUE = 7051, 7138, 7145, 7176, 7160
PREP = (".L......", ".L....B.", "RL......", "RL....B.")
FIRST = tuple(pad[:-1] + "A" for pad in PREP)
SECOND = ("R.....B.", ".L....B.")

sys.path.insert(0, str(E593))
import first_body as parent
from first_body import arc, carry, dry, room, source


def at(frame, ram):
    return carry.pose(frame, ram) | {"cache": ram[0x700]}


def approach(movie, reference, resolve, play):
    room.OUT = OUT
    base = room.pads(movie)
    edits = {f"f{frame}-p{i}": (frame, pad)
             for frame, (i, pad) in product(range(7052, 7055), enumerate(PREP))}
    schedules = {name: tuple(pad if f == frame else base[f] for f in range(SHORE + 1, BODY + 1))
                 for name, (frame, pad) in edits.items()}
    rows, receipt = room.batch("shore-facing", movie, SHORE, BODY, schedules, reference, 9000, play)
    roots, leaders, results = {}, [], {}
    base_pose = dry.observed(reference[ORIGIN])
    for name, tape in rows.items():
        r = tape[ORIGIN]
        pose = dry.observed(r)
        shape = carry.live(r) and pose.motion[0] >= 38 and pose.motion[3] in (2, 3)
        shape &= pose.vertical == base_pose.vertical and r[0x490] == 255 and r[0x785] == 0
        shape &= carry.x16(r) // 16 - carry.camera(r) == 123
        results[name] = dict(preparation=at(edits[name][0], tape[edits[name][0]]),
                             origin=at(ORIGIN, r), comparable=bool(shape))
        if not shape:
            continue
        assert dry.recovery.terrain(r) == dry.recovery.terrain(reference[ORIGIN])
        assert all(abs(carry.x16(tape[f]) // 16 - x) > 17
                   for f in range(ORIGIN, BODY + 1) for _, _, x, _ in arc.inventories(tape[f]))
        for f in range(ORIGIN + 1, BODY + 1):
            advance = parent.step(dry.observed(tape[f - 1]), tape[f][0x6fc], resolve)
            assert (advance.pose, advance.scroll, advance.sides) == (
                dry.observed(tape[f]), tape[f][0x6ff], tape[f][0x490])
            if advance.sides != 255:
                break
        roots.setdefault(pose, name)
    for face in (2, 3):
        available = [p for p in roots if p.motion[3] == face]
        if available:
            leaders.append(max(available, key=lambda p: (p.x, p.motion[0], p.motion[1])))
    options = sorted(roots, key=lambda p: (-p.x, -p.motion[0], -p.motion[1], roots[p]))
    leaders = (leaders + [p for p in options if p not in leaders])[:3]
    return base, edits, rows, [(roots[p], p) for p in leaders], dict(source.trimmed(receipt), outcomes=results)


def body_recipes(roots, traces, resolve):
    states, evidence = {}, {}
    for name, shape in roots:
        assert dry.observed(traces[name][ORIGIN]) == shape
        picks, report = parent.search(traces[name], resolve)
        evidence[name] = report
        for pose, history in picks:
            states.setdefault(pose, (name, history))
    strongest = []
    for face in (2, 3):
        available = [p for p in states if p.motion[3] == face]
        strongest.extend(sorted(available, key=lambda p: (-p.x, -p.motion[2], p.motion[1], states[p]))[:2])
    return [(p, *states[p]) for p in strongest], evidence


def safe(ram):
    return carry.live(ram) and carry.camera(ram) <= 1216 and ram[0x750:0x752] == bytes((47, 0))


def score(tape):
    feet = [(f, r) for f, r in tape.items() if BODY < f and safe(r) and arc.footing(r, 128, 1344, 1376)]
    shallow = feet[0] if feet else None
    mouth = next(((f, r) for f, r in feet if 1348 * 16 <= carry.x16(r) < 1357 * 16), None)
    return dict(body=at(BODY, tape[BODY]), jump=at(BODY + 1, tape[BODY + 1]),
                deadline=at(DUE, tape[DUE]), shallow=at(*shallow) if shallow else None,
                mouth=at(*mouth) if mouth else None)


def recovery(movie, ref, base, edits, recipes, resolve, play):
    room.OUT = OUT
    schedules, known = {}, {}
    for i, (pose, root, prefix) in enumerate(recipes, 1):
        edit_frame, edit_pad = edits[root]
        changed = dict(enumerate(dry.masks(prefix), ORIGIN + 1)) | {edit_frame: edit_pad}
        approach = tuple(changed.get(f, base[f]) for f in range(SHORE + 1, BODY + 1))
        for (j, first), (k, second) in product(enumerate(FIRST), enumerate(SECOND)):
            name = f"body{i}-a{j}-p{k}"
            schedules[name] = approach + (first, second) + (carry.RIGHT,) * (END - BODY - 2)
            known[name] = pose, root, prefix
    if not schedules:
        return {}, {}, None
    rows, receipt = room.batch("source-rehop", movie, SHORE, END, schedules, ref, 12000, play)
    results = {}
    for name, tape in rows.items():
        pose, shape, prefix = known[name]
        assert dry.observed(tape[BODY]) == pose and tape[BODY][0x785] == 16 and tape[BODY][0x490] == 254
        assert safe(tape[BODY]) and arc.footing(tape[BODY], 144, 1344, 1376)
        assert tape[BODY + 1][0x1d] == 1
        for f, pad in enumerate(prefix, ORIGIN + 1):
            advance = parent.step(dry.observed(tape[f - 1]), pad, resolve)
            assert (advance.pose, advance.scroll, advance.sides) == (
                dry.observed(tape[f]), tape[f][0x6ff], tape[f][0x490])
        results[name] = dict(prepared=shape, **score(tape))
    return results, rows, receipt


def useful(result, prior):
    return (result["shallow"] and
            (result["shallow"]["frame"], -result["shallow"]["x"]) <
            (prior["shallow"]["frame"], -prior["shallow"]["x"]))


def pin(name, scores, tapes, receipt, original, play, stem="left-facing-body-rehop"):
    room.OUT = source.OUT = OUT
    movie = room.candidate(name, receipt)
    saved = HERE / "candidates" / f"{stem}.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, saved)
    assert carry.digest(saved) == carry.digest(movie)
    old, changed = carry.fm2.read_movie(original)[3], carry.fm2.read_movie(saved)[3]
    assert old[:SHORE] == changed[:SHORE] and old[END:] == changed[END:]
    assert all(a[0::2] == b[0::2] for a, b in zip(old, changed))
    rows, proof = source.pin(saved, stem, ORIGIN, END, play)
    assert all(rows[f] == tapes[name][f] for f in rows)
    return dict(case=name, movie=saved.relative_to(HERE).as_posix(), matched=len(rows),
                **scores[name], **proof)


def run(play):
    movie, original, resolve, checked = parent.checked_controls()
    prior = carry.load(E593 / "evidence.json")["pinned"]
    known = E593 / prior["movie"]
    pinned, trace = carry.pin_samples(known, parent.OUT / prior["archive"])
    assert (carry.digest(known), trace) == (prior["movie_sha256"], prior["trace_sha256"])
    assert pinned[DUE][0x33] == 1
    base, edits, tapes, roots, replay = approach(movie, original, resolve, play)
    recipes, exact = body_recipes(roots, tapes, resolve)
    scores, tapes, receipt = recovery(movie, original, base, edits, recipes, resolve, play)
    leaders = [name for name, result in scores.items() if useful(result, prior)]
    leaders.sort(key=lambda n: (scores[n]["shallow"]["frame"], -scores[n]["shallow"]["x"],
                                -scores[n]["deadline"]["x"], n))
    winning = pin(leaders[0], scores, tapes, receipt, movie, play) if leaders else None
    report = dict(control=checked, prior=dict(movie_sha256=prior["movie_sha256"], trace_sha256=trace,
                                              compared=score(pinned)), approach=replay, ordered=exact,
                  recovery=dict(source.trimmed(receipt), outcomes=scores) if receipt else None, pinned=winning)
    return report, scores


def csv_rows(scores):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("case", "facing", "body_x", "x7160", "y7160", "camera7160", "first_shallow",
                     "shallow_x", "shallow_camera", "mouth"))
    for name, row in scores.items():
        body, due = row["body"], row["deadline"]
        foot, mouth = row["shallow"] or {}, row["mouth"] or {}
        writer.writerow((name, body["facing"], body["x"], due["x"], due["y"], due["camera"],
                         foot.get("frame"), foot.get("x"), foot.get("camera"), mouth.get("frame")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--csv", action="store_true")
    args = parser.parse_args()
    report, scores = run(args.play)
    if args.csv:
        csv_rows(scores)
    else:
        print(json.dumps(report, indent=2))
