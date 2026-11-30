#!/usr/bin/env python3
"""Check the stock first two jump rows after the 4-2 source edge."""

import argparse
from collections import Counter
import csv
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
OUT = EXP.parent / "local/experiments/E611"
E607 = EXP / "E607-four-two-source-edge-camera"
BODY, BRANCH, DUE, EXIT, END, ROOM_END = 7145, 7147, 7160, 7167, 7176, 7246
MOUTH, CAMERA = 1348 * 16, 1216

sys.path.insert(0, str(E607))
from source_edge import at, arc, carry, dry, pipe_entry, room, source, PIPE
from refresh import PADS, safe


def controls():
    e607 = carry.load(E607 / "evidence.json")
    ref = e607["pinned"]
    movie = E607 / ref["movie"]
    rows, trace = carry.pin_samples(movie, OUT.parent / "E607" / ref["archive"])
    assert (carry.digest(movie), trace) == (ref["movie_sha256"], ref["trace_sha256"])
    assert (carry.x16(rows[BODY]), carry.camera(rows[BODY]), rows[BODY][0x490]) == (1332 * 16 - 1, 1209, 254)
    assert (rows[BODY][0xce], rows[BODY][0x1d], rows[BODY][0x785], rows[BODY][0x0d] & 128) == (144, 0, 16, 0)
    other = e607["entry"]["pinned"]
    entered, entered_trace = carry.pin_samples(E607 / other["movie"], OUT.parent / "E607" / other["archive"])
    assert entered_trace == other["trace_sha256"]
    assert (entered[EXIT][0x0e], carry.camera(entered[EXIT]), entered[EXIT][0x6ff]) == (3, 1215, 0)
    assert all(entered[f][0x750:0x752] == PIPE for f in range(EXIT, EXIT + 49))
    resolved = pipe_entry.verified_motion(rows, BRANCH)
    return movie, rows, resolved, dict(edge=ref, entered=other, dry_control_checked=pipe_entry.LIMIT - BRANCH)


def first_two(movie, inherited, play):
    room.OUT = OUT
    plans = {f"a{i}-p{j}-hold{held}": (one[:-1] + "A", two[:-1] + ("A" if held else "."))
             + (carry.RIGHT,) * (END - BRANCH)
             for (i, one), (j, two), held in product(enumerate(PADS), enumerate(PADS), (0, 1))}
    rows, receipt = room.batch("two-input-jumps", movie, BODY, END, plans, inherited, 12000, play)
    assert len(rows) == 128
    assert all(rows["a0-p4-hold0"][f] == inherited[f] for f in range(BODY, END + 1))
    phases, evidence = {}, {}
    for name, tape in rows.items():
        assert tape[BODY] == inherited[BODY] and tape[BODY + 1][0x1d] == 1
        reset = tape[BODY + 1][0x785] == 16
        shallow = next((at(f, r) for f, r in tape.items() if f > BRANCH and safe(r) and arc.footing(r, 128, 1344, 1376)), None)
        held = next((at(f, tape[f]) for f in range(7159, 7164) if tape[f][0x785] == 1 and safe(tape[f])), None)
        first = tape[BRANCH]
        assert first[0x490] == 255 and first[0x1d] == 1
        phase = dry.observed(first), BRANCH + first[0x785]
        phases.setdefault(phase, name)
        evidence[name] = dict(reset=reset, first=at(BODY + 1, tape[BODY + 1]), second=at(BRANCH, first),
                              due=at(DUE, tape[DUE]), held=held, shallow=shallow)
    return rows, receipt, phases, evidence


def advance(pose, inputs, frame, unheld, resolve):
    motion = dry.entry.step(pose.motion, *inputs)
    x = pose.x + motion[0]
    fall = pose.vertical if pose.vertical[-1] == 0 else dry.recovery.gravity.fall(pose.vertical, False)
    shove, stand, pipe, mask = resolve(x, motion[0], motion[4], fall)
    if shove or mask != 255:
        return None
    whole = x // 16 - pose.x // 16
    camera = pose.camera + (max(0, whole) if frame >= unheld else 0)
    return dry.Pose(x, camera, motion, stand), whole, pipe


def checks(tapes, phases, resolve):
    tiles = dry.recovery.terrain(next(iter(tapes.values()))[BRANCH])
    comparisons, projected, matched = {}, [], 0
    for (origin, unheld), name in phases.items():
        tape = tapes[name]
        for f in range(BRANCH + 1, EXIT + 1):
            ram = tape[f]
            assert dry.recovery.terrain(ram) == tiles
            assert all(abs(carry.x16(ram) // 16 - x) > 16 for _, _, x, _ in arc.inventories(ram))
            old = dry.observed(tape[f - 1])
            ground = old.vertical[-1] == 0
            changed = advance(old, dry.entry.input_class(ram[0x6fc], ground, ground), f, unheld, resolve)
            if changed is None:
                assert ram[0x490] != 255
                break
            after, whole, _ = changed
            assert (after, whole, max(0, unheld - f)) == (dry.observed(ram), carry.signed(ram[0x6ff]), ram[0x785])
            matched += 1
        result, comparisons[name] = screen(origin, unheld, resolve)
        if result:
            date, path, after = result
            projected.append((date, after.camera, -after.x, name, path, after))
    return sorted(projected), dict(matched=matched, phases=len(phases), comparisons=comparisons)


def screen(origin, unheld, resolve):
    layer = {origin: b""}
    sizes, moves, blocked = {}, 0, 0
    for f in range(BRANCH + 1, EXIT + 1):
        following, latches = {}, []
        for pose, trail in layer.items():
            ground = pose.vertical[-1] == 0
            if pose.x + 40 >= MOUTH:
                for effect, pad in dry.choices(ground, True):
                    moved = advance(pose, effect, f, unheld, resolve)
                    moves += 1
                    if moved is None:
                        continue
                    after, whole, pipe = moved
                    if pipe and whole == 0 and after.camera <= CAMERA:
                        latches.append((after.camera, -after.x, trail + bytes((pad,)), after))
            if f == EXIT:
                continue
            for effect, pad in dry.choices(ground, False):
                moved = advance(pose, effect, f, unheld, resolve)
                moves += 1
                if moved is None:
                    blocked += 1
                    continue
                after, _, _ = moved
                if after.camera <= CAMERA and enough_pace(after, f):
                    following.setdefault(after, trail + bytes((pad,)))
        assert moves <= 2_000_000 and len(following) <= 150_000
        sizes[f] = (len(following), len(latches))
        if latches:
            _, _, path, pose = min(latches)
            return (f, path, pose), dict(moves=moves, sizes=sizes, excluded_contact=blocked,
                                        first=dry.summary(f, pose), buttons=dry.masks(path))
        layer = following
    return None, dict(moves=moves, sizes=sizes, excluded_contact=blocked, first=None)


def enough_pace(pose, date):
    raw = max(0, pose.motion[0])
    remaining = EXIT - date - 1
    return pose.x + sum(min(40, raw + 2 * n) for n in range(1, remaining + 1)) >= MOUTH


def retain(case, tape, trial, receipt, play):
    # The native archive already contains the tested controller movie.
    room.OUT = OUT
    movie = room.candidate(trial, receipt)
    source.OUT = OUT
    path = HERE / "candidates" / f"{case}.fm2"
    if play and not path.exists():
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(movie.read_bytes())
    assert carry.digest(path) == carry.digest(movie)
    ram, proof = source.pin(path, case, min(tape), max(tape), play)
    assert ram == tape
    return dict(proof, movie=path.relative_to(HERE).as_posix(), matched=len(ram)), ram


def replay(leader, tapes, native, play):
    date, _, _, trial, path, projected = leader
    name = "edge-two-input-entry"
    room.OUT = OUT
    parent = room.candidate(trial, native)
    movies, receipt = room.batch("edge-entry", parent, BRANCH, ROOM_END,
                               {name: tuple(dry.masks(path))}, tapes[trial], 8500, play)
    evidence, ram = retain(name, movies[name], name, receipt, play)
    assert (dry.observed(ram[date]), ram[date][0x6ff]) == (projected, 0)
    assert all(ram[f][0x0e] == 3 and ram[f][0x750:0x752] == PIPE and carry.camera(ram[f]) == projected.camera
               for f in range(date, date + 49))
    ready = next(f for f in range(date + 49, ROOM_END + 1) if room.ready(ram[f]) and carry.camera(ram[f]) == 0)
    return dict(evidence, entry=at(date, ram[date]), ready=at(ready, ram[ready]), trial=trial)


def run(play):
    movie, inherited, resolve, known = controls()
    tapes, receipt, phases, scores = first_two(movie, inherited, play)
    projected, comparison = checks(tapes, phases, resolve)
    stable = [(r["shallow"]["separation"], r["shallow"]["x"], name) for name, r in scores.items()
              if r["shallow"] and r["shallow"]["frame"] == 7162 and r["shallow"]["separation"] >= 133]
    pin = None
    if projected and projected[0][:3] < (7167, 1215, -(1349 * 16 - 1)):
        pin = replay(projected[0], tapes, receipt, play)
    elif stable and max(stable)[:2] > (133, 1343.6875):
        name = max(stable)[2]
        pin, _ = retain("edge-two-input-hold", tapes[name], name, receipt, play)
        pin.update(trial=name, points=scores[name])
    counts = Counter((row["reset"], row["shallow"]["frame"] if row["shallow"] else 0) for row in scores.values())
    deadline = max(scores, key=lambda n: (scores[n]["due"]["x"], n))
    return dict(control=known, native=source.trimmed(receipt), compare=comparison,
                first_feet=sorted((*key, count) for key, count in counts.items()),
                best_7160=dict(case=deadline, **scores[deadline]), pinned=pin), scores


def csv_rows(scores):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("case", "reset", "x7146", "speed7146", "x7147", "speed7147", "x7160", "y7160",
                     "last_hold", "held_gap", "shallow", "foot_x", "foot_gap"))
    for n, row in scores.items():
        p, q, due = row["first"], row["second"], row["due"]
        h, s = row["held"] or {}, row["shallow"] or {}
        writer.writerow((n, int(row["reset"]), p["x"], p["speed"], q["x"], q["speed"], due["x"], due["y"],
                         h.get("frame"), h.get("separation"), s.get("frame"), s.get("x"), s.get("separation")))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--play", action="store_true")
    ap.add_argument("--csv", action="store_true")
    args = ap.parse_args()
    summary, measurements = run(args.play)
    if args.csv:
        csv_rows(measurements)
    else:
        print(json.dumps(summary, indent=2))
