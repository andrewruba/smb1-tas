#!/usr/bin/env python3
"""Compare actual source-pipe camera refreshes in local NES gameplay."""

import argparse
import csv
from itertools import product
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
OUT = EXP.parent / "local/experiments/E603"
E512 = EXP / "E512-four-two-faster-head-bump-takeoff"
E599 = EXP / "E599-four-two-left-facing-source-rehop"
BRANCH, FIRST, BODY, GATE, END = 7051, 7145, 7149, 7160, 7182
SOURCE = bytes((47, 0))
RIGHT, LEFT, BOTH, COAST, NEUTRAL = "R.....B.", ".L....B.", "RL....B.", "......B.", "........"
PREP = (RIGHT, LEFT, BOTH, COAST, NEUTRAL)
PADS = (NEUTRAL, "R.......", ".L......", "RL......", COAST, RIGHT, LEFT, BOTH)

sys.path.insert(0, str(E599))
from facing import arc, carry, dry, parent, room, source


def at(frame, ram):
    return carry.pose(frame, ram) | {"cache": ram[0x700]}


def safe(ram):
    return carry.live(ram) and carry.camera(ram) <= 1216 and ram[0x750:0x752] == SOURCE


def lower(ram):
    return safe(ram) and (ram[0xce], ram[0x1d], ram[0x9f]) == (144, 0, 0)


def results(tape):
    window = range(FIRST, min(max(tape), END) + 1)
    resets = [at(f, tape[f]) for f in window if tape[f][0x785] == 16 and safe(tape[f])]
    holds = [at(f, tape[f]) for f in window if tape[f][0x785] == 1 and safe(tape[f])]
    feet = [at(f, tape[f]) for f in window if safe(tape[f]) and arc.footing(tape[f], 128, 1344, 1376)]
    mouth = next((foot for foot in feet if 1348 <= foot["x"] < 1357), None)
    return dict(resets=resets, held=holds[-1] if holds else None, shallow=feet[0] if feet else None,
                end=at(GATE, tape[GATE]), mouth=mouth)


def controls():
    _, _, _, proof = parent.checked_controls()
    known = carry.load(E599 / "force-evidence.json")["pinned"]
    fresh = E599 / known["movie"]
    first, fresh_sha = carry.pin_samples(fresh, OUT.parent / "E599" / known["archive"])
    assert (carry.digest(fresh), fresh_sha) == (known["movie_sha256"], known["trace_sha256"])
    assert (first[FIRST][0xce], first[FIRST][0x785], first[FIRST][0x33], first[FIRST][0x705]) == (144, 16, 2, 252)
    assert first[GATE][0x785] == 1 and first[GATE + 1][0x785] == 0
    old_movie, reference, archive = parent.archived("E512/tall", "n7055-a29-t7094-a21")
    quoted = carry.load(E512 / "source-evidence.json")["source"]
    assert archive["trace_sha256"] == quoted["tall"]["trace_sha256"]
    east = quoted["earlier_deep_foot"]["pinned_east"]
    east_movie = E512 / east["movie"]
    east_rows, old_sha = carry.pin_samples(east_movie, OUT.parent / "E512/fceux-faster-gap123-two-east")
    assert (carry.digest(east_movie), old_sha) == (east["movie_sha256"], east["trace_sha256"])
    assert all(east_rows[f] == reference[f] for f in east_rows.keys() & reference.keys() if f <= FIRST)
    assert [east_rows[f][0xce] for f in range(FIRST, 7149)] == [133, 137, 141, 144]
    assert [carry.x16(east_rows[f]) for f in (7146, 7147)] == [1334 * 16, 1335 * 16]
    tiles = dry.recovery.terrain(first[FIRST])
    assert tiles == dry.recovery.terrain(reference[FIRST])
    assert [tiles[x, y] for y, x in product((160, 176), (1344, 1360))] == [16, 17, 20, 21]
    report = dict(proof, E599=dict(movie_sha256=known["movie_sha256"], trace_sha256=fresh_sha,
                                  outcome=results(first)), E512_east=dict(movie_sha256=east["movie_sha256"],
                                  trace_sha256=old_sha, contact=[at(f, east_rows[f]) for f in range(FIRST, 7149)]),
                  E512_approach=archive)
    return fresh, first, old_movie, reference, report


def short_labels(delay, prep, launch):
    return f"d{delay}-p{prep}-a{launch}"


def early(movie, reference, play):
    room.OUT = OUT
    plans = {}
    for delay in range(3):
        for (prep, pad), (launch, takeoff) in product(enumerate(PREP if delay else (RIGHT,)), enumerate(PADS)):
            name = short_labels(delay, prep, launch)
            edits = (pad,) * delay + (takeoff[:-1] + "A",)
            plans[name] = edits + (RIGHT,) * (END - FIRST - len(edits))
    tapes, receipt = room.batch("body-refresh", movie, FIRST, END, plans, reference, 11000, play)
    assert len(tapes) == 88
    scores = {}
    for name, tape in tapes.items():
        if name == "d0-p0-a2":
            assert all(tape[f] == reference[f] for f in range(FIRST, max(reference) + 1))
        date = FIRST + int(name[1]) + 1
        accepted = tape[date - 1][0x1d] == 0 and tape[date][0x1d] == 1
        scores[name] = dict(launch=date if accepted else None, **results(tape))
    return tapes, receipt, scores


def deep(movie, reference, play):
    room.OUT = OUT
    base = room.pads(movie)
    plans, configs = {}, {}
    for coasts, (j, shove), (k, last) in product((0, 16, 29), enumerate(PREP[:4]), enumerate((RIGHT, LEFT, COAST))):
        name = f"c{coasts:02}-p{j}{k}"
        edits = {f: base[f].replace("R", ".") for f in range(7056, 7056 + coasts)}
        edits.update({7054: ".L......", 7146: shove, 7147: shove, 7148: last})
        plans[name] = tuple(edits.get(f, base[f]) for f in range(BRANCH + 1, BODY + 1))
        configs[name] = edits
    tapes, receipt = room.batch("deep-first", movie, BRANCH, BODY, plans, reference, 12000, play)
    assert len(tapes) == 36
    scores, phases = {}, {}
    for name, tape in tapes.items():
        assert (carry.x16(tape[7138]), tape[7138][0xce], tape[7138][0x57], tape[7138][0x33]) == (
            carry.x16(reference[7138]), reference[7138][0xce], 40, 2)
        assert all(safe(tape[f]) for f in range(FIRST, BODY + 1))
        body = next((f for f in range(7147, BODY + 1) if lower(tape[f])), None)
        scores[name] = dict(body=body, supported=bool(body and arc.footing(tape[body], 144, 1344, 1376)),
                            contacts=[at(f, tape[f]) for f in range(FIRST, BODY + 1)])
        if body:
            r = tape[body]
            phase = body, dry.observed(r), r[0x490], r[0x785]
            phases.setdefault(phase, name)
    ranking = sorted(phases, key=lambda item: (not scores[phases[item]]["supported"], item[0], -item[1].x,
                                               -item[1].motion[1], phases[item]))
    picks = [(f, phases[(f, pose, mask, timer)], configs[phases[(f, pose, mask, timer)]])
             for f, pose, mask, timer in ranking[:4]]
    return tapes, receipt, scores, base, picks


def resume(movie, reference, deep_tapes, base, picks, play):
    room.OUT = OUT
    plans, known = {}, {}
    for (date, case, edits), length, (i, first) in product(picks, (1, 2), enumerate((LEFT, ".L......", COAST))):
        label = f"{case}-a{length}-p{i}"
        before = tuple(edits.get(f, base[f]) for f in range(BRANCH + 1, date + 1))
        tail = (first[:-1] + "A",) + (RIGHT[:-1] + "A",) * (length - 1)
        plans[label] = before + tail + (RIGHT,) * (END - date - length)
        known[label] = date, case
    if not plans:
        return {}, None, {}
    tapes, receipt = room.batch("deep-rehop", movie, BRANCH, END, plans, reference, 11000, play)
    scores = {}
    for name, tape in tapes.items():
        date, case = known[name]
        assert tape[date] == deep_tapes[case][date] and lower(tape[date])
        scores[name] = dict(launch=date + 1 if tape[date + 1][0x1d] == 1 else None,
                            before=at(date, tape[date]), **results(tape))
    return tapes, receipt, scores


def select(scores):
    def key(name):
        r = scores[name]
        return (r["mouth"]["frame"] if r["mouth"] else END + 1,
                r["shallow"]["frame"] if r["shallow"] else END + 1,
                -r["shallow"]["separation"] if r["shallow"] else 0,
                -r["end"]["x"], name)
    return min(scores, key=key, default=None)


def retain(label, name, tape, receipt, play):
    room.OUT = source.OUT = OUT
    movie = room.candidate(name, receipt)
    saved = HERE / "candidates" / f"{label}.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, saved)
    assert carry.digest(saved) == carry.digest(movie)
    trace, proof = source.pin(saved, label, FIRST, END, play)
    assert all(trace[f] == tape[f] for f in trace)
    return dict(case=name, movie=saved.relative_to(HERE).as_posix(), matched=len(trace), **proof)


def run(play):
    early_movie, first, deep_movie, old, control = controls()
    early_tapes, early_receipt, earlies = early(early_movie, first, play)
    deep_tapes, deep_receipt, contacts, base, picks = deep(deep_movie, old, play)
    deep_rehops, rehop_receipt, later = resume(deep_movie, old, deep_tapes, base, picks, play)
    outcomes = dict(early=earlies, deep=later)
    found = {}
    for kind, (group, tapes, receipt) in {
        "early": (earlies, early_tapes, early_receipt), "deep": (later, deep_rehops, rehop_receipt),
    }.items():
        candidates = {n: s for n, s in group.items() if s["mouth"] or (s["shallow"] and (
            (s["shallow"]["frame"] <= 7162 and s["shallow"]["x"] > 1342.625) or
            (s["shallow"]["frame"] <= 7167 and s["shallow"]["separation"] >= 130)))}
        best = select(candidates)
        if best:
            found[kind] = retain(f"{kind}-source-hold", best, tapes[best], receipt, play)
    info = dict(control=control, early=source.trimmed(early_receipt), deep=source.trimmed(deep_receipt),
                rehop=source.trimmed(rehop_receipt) if rehop_receipt else None,
                deep_contacts=len(contacts), deep_roots=[dict(frame=f, case=n) for f, n, _ in picks],
                first_reset_groups=groups(earlies), rehop_reset_groups=groups(later),
                deepest_contact=max((c for s in contacts.values() for c in s["contacts"] if c["y"] == 144 and c["state"] == 0),
                                    key=lambda c: c["x"], default=None),
                selected=found, checkpoints={k: leaders(v) for k, v in outcomes.items()})
    return info, outcomes


def groups(scores):
    result = {}
    for s in scores.values():
        key = "/".join(str(r["frame"]) for r in s["resets"])
        result[key] = 1 + result.get(key, 0)
    return result


def leaders(scores):
    if not scores:
        return {}
    best = {"deadline_x": max(scores, key=lambda n: scores[n]["end"]["x"]), "first_shallow": select(scores)}
    held = {n: r for n, r in scores.items() if r["held"]}
    if held:
        best["held_gap"] = max(held, key=lambda n: (held[n]["held"]["separation"], held[n]["held"]["x"]))
    shallow = {n: r for n, r in scores.items() if r["shallow"]}
    if shallow:
        best["shallow_gap"] = max(shallow, key=lambda n: (shallow[n]["shallow"]["separation"],
                                                       -shallow[n]["shallow"]["frame"]))
    return {key: dict(case=n, **scores[n]) for key, n in best.items()}


def csv_rows(outcomes):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("family", "case", "jump", "resets", "deadline_x", "deadline_y", "last_hold",
                     "held_gap", "first_shallow", "shallow_x", "shallow_gap", "mouth"))
    for family, scores in outcomes.items():
        for name, r in scores.items():
            held, shallow, mouth = r["held"] or {}, r["shallow"] or {}, r["mouth"] or {}
            writer.writerow((family, name, r["launch"], "/".join(str(s["frame"]) for s in r["resets"]),
                             r["end"]["x"], r["end"]["y"], held.get("frame"), held.get("separation"),
                             shallow.get("frame"), shallow.get("x"), shallow.get("separation"), mouth.get("frame")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--csv", action="store_true")
    args = parser.parse_args()
    evidence, results_by_family = run(args.play)
    if args.csv:
        csv_rows(results_by_family)
    else:
        print(json.dumps(evidence, indent=2))
