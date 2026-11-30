#!/usr/bin/env python3
"""Observe an early timed lower source-pipe contact in stock NES gameplay."""

import argparse
from collections import Counter
import csv
from itertools import product
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E593"
START, SIDE, BODY, END, DUE = 7138, 7144, 7145, 7176, 7160
FLOOR_X, PIPE_X, SIDE_X = 1332*16, 1348*16, 1331*16
E512 = EXP / "E512-four-two-faster-head-bump-takeoff"
E589 = EXP / "E589-four-two-earlier-tall-source-recovery"
CASE, PRIOR = "n7055-a29-t7094-a18", "j7096-h16-prep0"

sys.path.insert(0, str(EXP / "E584-four-two-late-source-first-contact"))
from late_contact import arc, carry, dry, room, source


def archived(relative, label):
    folder = OUT.parent / relative
    receipt = carry.load(folder / "run.json")
    trace = carry.digest(folder / "trace.csv")
    movie = folder / "candidates" / f"{label}.fm2"
    assert receipt["status"] == "complete" and trace == receipt["outputs_sha256"]["trace.csv"]
    assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
    rows = {f: ram for case, f, ram in carry.observed(folder) if case == label}
    assert all(d in rows for d in (START, SIDE, BODY))
    return movie, rows, dict(movie_sha256=carry.digest(movie), trace_sha256=trace)


def checked_controls():
    movie, old, receipt = archived("E512/tall", CASE)
    safe_parent = carry.load(E512 / "source-evidence.json")["source"]["tall"]
    assert receipt["trace_sha256"] == safe_parent["trace_sha256"]
    _, older, older_receipt = archived("E071/tall-pipe-001", PRIOR)
    assert older_receipt["trace_sha256"] == "e0951a32cde1dc24a6df0a0047f16857094f2b7107cc6b22de382b8012a10aee"
    comparison = carry.load(E589 / "evidence.json")["pinned"]
    comparison_movie = E589 / comparison["movie"]
    e589, sha = carry.pin_samples(comparison_movie, OUT.parent / "E589" / comparison["archive"])
    assert (carry.digest(comparison_movie), sha) == (comparison["movie_sha256"], comparison["trace_sha256"])
    assert all(carry.digest(source.GAME_DIR / p) == h for p, h in source.GAME_SOURCE.items())
    assert (carry.x16(old[SIDE]), old[SIDE][0xce], old[SIDE][0x785], old[SIDE][0x490]) == (21289, 140, 16, 254)
    assert (carry.x16(older[BODY]), older[BODY][0xce], older[BODY][0x1d], older[BODY][0x700]) == (21319, 144, 0, 40)
    assert (e589[7147][0xce], e589[7164][0xce]) == (144, 128)
    tiles = dry.recovery.terrain(old[START])
    assert tiles == dry.recovery.terrain(older[START])
    assert all(tiles[x, 144] == 0 for x in dry.recovery.COLUMNS)
    assert [tiles[x, y] for y, x in product((160, 176), (1344, 1360))] == [0x10, 0x11, 0x14, 0x15]
    resolve = dry.recovery.collision_model(tiles)
    for parent, last in ((old, SIDE), (older, BODY)):
        for f in range(START+1, last+1):
            move = step(dry.observed(parent[f-1]), parent[f][0x6fc], resolve)
            assert (move.pose, move.scroll, move.sides) == (dry.observed(parent[f]), parent[f][0x6ff], parent[f][0x490])
            incoming = (move.pose.x - move.shove*16)//16
            assert all(abs(incoming-x) > 16 for _, _, x, _ in arc.inventories(parent[f]))
    return movie, old, resolve, dict(E512=receipt | {"side": arc.point(SIDE, old[SIDE])},
                                   E071=older_receipt | {"body": arc.point(BODY, older[BODY])},
                                   E589=dict(movie_sha256=comparison["movie_sha256"], trace_sha256=sha,
                                             body=arc.point(7147, e589[7147]), shallow=arc.point(7164, e589[7164])))


def step(pose, pad, resolve):
    return dry.advance(pose, dry.entry.input_class(pad, False, False), resolve)


def search(old, resolve):
    states = {dry.observed(old[START]): b""}
    first_body = {}
    widths, first_contact = {}, Counter()
    moves = 0
    for f in range(START+1, BODY+1):
        following = {}
        for pose, history in states.items():
            for args, pad in dry.choices(False, False):
                move = dry.advance(pose, args, resolve)
                after = move.pose
                moves += 1
                path = history+bytes((pad,))
                if move.sides != 255 or after.vertical[-1] == 0:
                    first_contact[f, after.vertical[0], after.vertical[-1], move.shove] += 1
                    if (f == BODY and after.vertical[0] == 144 and after.vertical[-1] == 0
                            and FLOOR_X <= after.x and after.camera <= 1216 and move.sides == 254):
                        first_body.setdefault(after, path)
                    continue
                following.setdefault(after, path)
        assert moves <= 50_000 and len(following) <= 10_000
        widths[f] = len(following)
        states = following
    best = sorted(first_body.items(), key=lambda row: (-row[0].x, -row[0].motion[2], row[0].motion[1], row[1]))[:3]
    return best, dict(moves=moves, states=widths, first_contacts=sorted((*key, n) for key, n in first_contact.items()),
                      distinct_body=len(first_body), choices=[body_projection(pose, history, old, resolve)
                                                              for pose, history in best])


def vertical_limit(cache):
    earliest = None
    for hold in range(1, 33):
        phase = (144, *dry.recovery.gravity.leap(cache)[1:])
        for move in range(1, 65):
            phase = dry.recovery.gravity.fall(phase, move <= hold)
            if phase[0] >= 128 and phase[1] >= 0:
                earliest = min(earliest, move) if earliest else move
                break
    assert earliest
    return earliest


def body_projection(pose, path, old, resolve):
    previous = dry.observed(old[START])
    for f, pad in enumerate(path, START+1):
        move = step(previous, pad, resolve)
        if f == SIDE:
            assert move.sides == 255 and move.pose.x < SIDE_X
            x_side = move.pose.x
        previous = move.pose
    assert previous == pose and pose.motion[0] == 0
    planned_delay = carry.x16(old[SIDE])+16-x_side
    terminal = pose.x+16+dry.foot_reach(0, DUE-BODY-1)
    return dict(dry.summary(BODY, pose), side_x=x_side/16, delay_ticks=planned_delay,
                cached=pose.motion[2], terminal_x=terminal/16,
                earliest_free_return=BODY+vertical_limit(pose.motion[2]), pads=dry.masks(path))


def replay(movie, old, candidates, resolve, play):
    recipes, checks = {}, {}
    for i, (expected, path) in enumerate(candidates, 1):
        prefix = tuple(dry.masks(path))
        assert len(prefix) == BODY-START
        control = prefix + (carry.RIGHT,)*(END-BODY)
        for pad, held in product((*range(4), *range(64, 68)), (1, 2)):
            name = f"body{i}-p{pad:02x}-a{held}"
            launch, = dry.masks(bytes((128|pad,)))
            follow = ((carry.RIGHT[:-1]+"A",) if held == 2 else ())
            recipes[name] = prefix+(launch,)+follow+(carry.RIGHT,)*(END-BODY-held)
            checks[name] = expected, path, pad, held
        recipes[f"body{i}-run"] = control
        checks[f"body{i}-run"] = expected, path, 65, 0
    if not recipes:
        return {}, None, {}
    room.OUT = OUT
    tapes, receipt = room.batch("direct-body", movie, START, END, recipes, old, 9500, play)
    info = {}
    for name, rows in tapes.items():
        expected, path, pad, held = checks[name]
        assert rows[START] == old[START]
        for f, original_pad in enumerate(path, START+1):
            move = step(dry.observed(rows[f-1]), original_pad, resolve)
            assert rows[f][0x6fc] == original_pad
            assert (move.pose, move.sides, move.scroll) == (dry.observed(rows[f]), rows[f][0x490], rows[f][0x6ff])
        assert dry.observed(rows[BODY]) == expected and rows[BODY][0x785] == 16
        assert arc.footing(rows[BODY], 144, 1344, 1376) and rows[BODY][0x700] == expected.motion[2]
        assert rows[BODY+1][0x6fc] == (pad | (128 if held else 0))
        assert all(not 1300 <= x <= 1400 for f in range(BODY, DUE+1) for _, _, x, _ in arc.inventories(rows[f]))
        ready = next((f for f in range(BODY+1, END+1) if shallow(rows[f])), None)
        mouth = next((f for f in range(BODY+1, END+1) if shallow(rows[f]) and carry.x16(rows[f]) >= PIPE_X), None)
        info[name] = dict(body_x_ticks=carry.x16(rows[BODY]), cache=rows[BODY][0x700],
                          y_after_jump=rows[BODY+1][0xce], shallow=ready,
                          shallow_x_ticks=carry.x16(rows[ready]) if ready else None, mouth=mouth,
                          x7160=carry.x16(rows[DUE])/16, y7160=rows[DUE][0xce], camera7160=carry.camera(rows[DUE]))
    return tapes, receipt, info


def shallow(ram):
    return (carry.camera(ram) <= 1216 and ram[0x750:0x752] == bytes((47, 0))
            and arc.footing(ram, 128, 1344, 1376))


def pin(label, movie, receipt, expected, ready, play):
    room.OUT = OUT
    candidate = room.candidate(label, receipt)
    saved = HERE / "candidates/early-body-return.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(candidate, saved)
    assert carry.digest(candidate) == carry.digest(saved)
    old, new = carry.fm2.read_movie(movie)[3], carry.fm2.read_movie(saved)[3]
    assert old[:START] == new[:START] and old[END:] == new[END:]
    assert all(before[0::2] == after[0::2] for before, after in zip(old, new))
    source.OUT = OUT
    rows, proof = source.pin(saved, "early-body-return", START, END, play)
    assert rows == expected
    return dict(case=label, movie=saved.relative_to(HERE).as_posix(), matched=len(rows),
                pre_body=arc.point(SIDE, rows[SIDE]), body=arc.point(BODY, rows[BODY]) | {"cached": rows[BODY][0x700]},
                takeoff=arc.point(BODY+1, rows[BODY+1]), deadline=arc.point(DUE, rows[DUE]),
                shallow=arc.point(ready, rows[ready]) if ready else None, **proof)


def run(play):
    movie, old, resolve, auth = checked_controls()
    candidates, exact = search(old, resolve)
    rows, receipt, scores = replay(movie, old, candidates, resolve, play)
    summary = dict(control=auth, exact=exact)
    if not scores:
        return summary, scores
    returns = sorted(Counter(row["shallow"] for row in scores.values() if row["shallow"]).items())
    summary["native"] = dict(source.trimmed(receipt), safe_shallow=returns)
    available = [case for case, row in scores.items() if row["shallow"]]
    if available:
        label = min(available, key=lambda key: (scores[key]["shallow"], -scores[key]["shallow_x_ticks"], key))
    else:
        label = min(scores, key=lambda key: (-scores[key]["body_x_ticks"], key))
    summary["pinned"] = pin(label, movie, receipt, rows[label], scores[label]["shallow"], play)
    return summary, scores


def csv_results(scores):
    names = ("case", "body_x_ticks", "cache", "y_after_jump", "shallow", "shallow_x_ticks", "mouth",
             "x7160", "y7160", "camera7160")
    writer = csv.DictWriter(sys.stdout, fieldnames=names, lineterminator="\n")
    writer.writeheader()
    writer.writerows(dict(case=name, **row) for name, row in scores.items())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--csv", action="store_true")
    args = parser.parse_args()
    evidence, rows = run(args.play)
    if args.csv:
        csv_results(rows)
    else:
        print(json.dumps(evidence, indent=2))
