#!/usr/bin/env python3
"""Observe later first pipe contacts from the stock NES tall-pipe footing."""

import argparse
from collections import Counter
import csv
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E584"
E581 = EXP / "E581-four-two-tall-pipe-short-double-hop"
MOVIE = E581 / "candidates/short-arc-source.fm2"
START, BRANCH, DEADLINE, END, ROOM = 7112, 7149, 7160, 7163, 7240
PIXEL, CAP, CAMERA, MOUTH = 16, 40, 1216, 1348*16
BODY_START, BODY_END, BODY_CASE = 7140, 7153, "tall7113-a19"

sys.path.insert(0, str(E581))
import short_hop as arc
from short_hop import carry, room, source

spec = spec_from_file_location("e584_dry_contact", EXP / "E544-four-two-early-vine-boundary-inputs/brake.py")
dry = module_from_spec(spec)
spec.loader.exec_module(dry)


def control():
    known = carry.load(E581 / "evidence.json")["pinned"]
    pinned, trace = carry.pin_samples(MOVIE, OUT.parent / "E581" / known["archive"])
    original, orig_proof = arc.control()
    air, receipt, _, checked, _ = arc.first_jumps(original, False)
    prior = air["tall7113-a2"]
    assert (carry.digest(MOVIE), trace) == (known["movie_sha256"], known["trace_sha256"])
    assert all(pinned[f] == prior[f] for f in range(START, 7147))
    assert pinned[START] == original[START]
    assert (pinned[7161][0x0e], pinned[7161][0x6ff], pinned[7161][0x750:0x752]) == (3, 0, bytes((47, 0)))
    assert (carry.x16(prior[7151]), prior[7151][0xce], prior[7151][0x57]) == (21336, 128, CAP)
    return pinned, prior, dict(E581_movie=known["movie_sha256"], E581_trace=trace, E576=orig_proof,
                               A2_native=source.trimmed(receipt), A2_source=checked["tall7113-a2"])


def stage_info(tape):
    near = next((f for f in range(BRANCH, END+1) if arc.footing(tape[f], 128, 1344, 1376)), None)
    stop = next((f for f in range(BRANCH, END+1) if tape[f][0x785]), None)
    clear = next((f for f in range(BRANCH, END+1) if tape[f][0x750:0x752] != bytes((47, 0))), None)
    return dict(shallow=near, stop=stop, destination_change=clear,
                first_x_ticks=carry.x16(tape[near]) if near else None,
                first_camera=carry.camera(tape[near]) if near else None,
                y7157=tape[7157][0xce], state7157=tape[7157][0x1d])


def long_arcs(pinned, prior, play):
    launches = {f"tall{f}-a{held}": (f, held) for f, held in product(range(7113, 7116), range(19, 36))}
    launches["a2-control"] = 7113, 2
    schedules = {name: carry.route(START, END, (jump,)) for name, jump in launches.items()}
    room.OUT = OUT
    rows, receipt = room.batch("long-arc", MOVIE, START, END, schedules, pinned, 10500, play)
    assert all(sample == rows["a2-control"][f] for f, sample in prior.items())
    terrain = dry.recovery.terrain(prior[BRANCH])
    assert [terrain[x, 160] for x in (1312, 1328, 1344, 1360)] == [0, 0, 16, 17]
    assert all(not terrain[x, 144] for x in dry.recovery.COLUMNS)
    scores, unique = {}, {}
    for case, tape in rows.items():
        f, held = launches[case]
        assert arc.footing(tape[f-1], 64, 1248, 1280) and not tape[f-1][0x0d] & 128
        assert tape[f][0x0d] & 128 and tape[f][0x1d] == 1 and f+held <= BRANCH+1
        scores[case] = stage_info(tape)
        previous = tape[BRANCH]
        if not carry.live(previous) or previous[0x1d] == 0 or previous[0xce] >= 144 or previous[0x57] != CAP or previous[0x785]:
            continue
        assert dry.recovery.terrain(previous) == terrain
        assert (arc.gap(previous), previous[0x490], previous[0x3a1], previous[0x723]) == (132, 255, 0, 0)
        mark = dry.recovery.vstate(previous)
        unique.setdefault(mark, case)
    distinct = [case for case in unique.values() if case != "a2-control"]
    timely = [case for case in distinct if scores[case]["shallow"] and scores[case]["shallow"] <= DEADLINE]
    later = [case for case in distinct if case not in timely]
    ranked = sorted(timely, key=lambda case: (-scores[case]["shallow"], case))
    reps = ["a2-control"]
    if ranked:
        reps.append(ranked[0])
        earlier = next((name for name in ranked if scores[name]["shallow"] < scores[ranked[0]]["shallow"]), None)
        if earlier:
            reps.append(earlier)
    if later:
        reps.append(min(later, key=lambda case: (scores[case]["shallow"] or END+1, case)))
    if len(unique) <= 4:
        reps = ["a2-control", *distinct]
    counts = dict(shallow=sorted(Counter(s["shallow"] for s in scores.values() if s["shallow"]).items()),
                  first_stop=sorted(Counter(s["stop"] for s in scores.values() if s["stop"]).items()),
                  distinct_clear_descents=len(unique))
    return rows, receipt, scores, reps, dry.recovery.collision_model(terrain), counts


def match_path(tape, resolve):
    origin = dry.observed(tape[BRANCH])
    first = None
    for f in range(BRANCH+1, DEADLINE+1):
        assert not tape[f][0x6fc] & 128
        assert all(not 1312 <= x <= 1376 for _, _, x, _ in arc.inventories(tape[f]))
        previous = dry.observed(tape[f-1])
        ground = previous.vertical[-1] == 0
        move = dry.advance(previous, dry.entry.input_class(tape[f][0x6fc], ground, ground), resolve)
        assert (move.pose, move.scroll, move.sides) == (dry.observed(tape[f]), tape[f][0x6ff], tape[f][0x490])
        if not first and (move.pipe or move.shove or move.pose.vertical[-1] == 0):
            first = dict(dry.summary(f, move.pose), pipe=move.pipe, shove=move.shove, scroll=move.scroll)
        if move.shove or move.sides != 255:
            break
    return origin, dict(matched=f-BRANCH, first=first)


def checked_entry(root, resolve):
    states = {root: b""}
    moves, widths, stop_counts, latch_counts, feet = 0, {}, Counter(), Counter(), Counter()
    best_stop, best_air, best_latch = None, None, None
    for f in range(BRANCH+1, DEADLINE+1):
        next_states = {}
        for state, pads in states.items():
            ground = state.vertical[-1] == 0
            if f >= 7154 and state.x+CAP >= MOUTH:
                for args, mask in dry.choices(ground, True):
                    move = dry.advance(state, args, resolve)
                    moves += 1
                    if not move.pipe:
                        continue
                    latch_counts[f, ground, move.scroll, move.pose.camera] += 1
                    proposal = f, move.pose.x, move.pose.camera, move.scroll, pads+bytes((mask,)), move.pose
                    if move.pose.camera <= CAMERA and not move.scroll:
                        key = (f, -move.pose.x, proposal[4])
                        if best_latch is None or key < best_latch[0]:
                            best_latch = key, proposal
                    if not ground:
                        key = (move.scroll, move.pose.camera, f, -move.pose.x, proposal[4])
                        if best_air is None or key < best_air[0]:
                            best_air = key, proposal
            for args, mask in dry.choices(ground, False):
                move = dry.advance(state, args, resolve)
                moves += 1
                after = move.pose
                if after.camera > CAMERA:
                    continue
                if move.sides != 255:
                    stop_counts[f, move.shove] += 1
                    reach = after.x+dry.foot_reach(max(0, after.motion[0]), DEADLINE-f)
                    rank = (reach, -f, after.x)
                    if best_stop is None or rank > best_stop[0]:
                        best_stop = rank, dict(dry.summary(f, after), sides=move.sides, shove=move.shove,
                                               terminal_x=reach/PIXEL)
                    # If a reset can genuinely reach the mouth, explore it
                    # in a separately ordered phase with the actual timer.
                    assert reach < MOUTH
                    continue
                if after.vertical[-1] == 0:
                    assert after.vertical[0] == 128
                    assert after.x//PIXEL-after.camera <= 132
                    # Stepping off west after 7153 cannot reach the mouth
                    # at cap by 7160, even without waiting to fall or turn.
                    # Before then this much eastward speed cannot reverse.
                    assert f >= 7154 or after.motion[0] > 2*(7154-f)
                    assert (1332*PIXEL-1)+CAP*(DEADLINE-7154) < MOUTH
                    feet[f, move.pipe] += 1
                    continue
                if f < DEADLINE and after.x+CAP*(DEADLINE-f) >= MOUTH and after.vertical[0] <= 144:
                    next_states.setdefault(after, pads+bytes((mask,)))
        assert moves <= 10_000_000 and len(next_states) <= 200_000
        widths[f] = len(next_states)
        states = next_states
    report = dict(moves=moves, states=widths, stops=sorted((f, shove, n) for (f, shove), n in stop_counts.items()),
                  best_stop=best_stop and best_stop[1],
                  latches=sorted((f, int(ground), scroll, cam, n) for (f, ground, scroll, cam), n in latch_counts.items()),
                  shallow=sorted((f, int(pipe), n) for (f, pipe), n in feet.items()),
                  first_contact=describe(best_air), correct=describe(best_latch))
    return report, best_latch or best_air


def describe(candidate):
    if not candidate:
        return None
    _, (f, _, _, scroll, pads, pose) = candidate
    return dict(dry.summary(f, pose), scroll=scroll, pads=dry.masks(pads))


def original_start(case, option, receipt, tape, play):
    _, (date, x, cam, scroll, pads, _) = option
    parent = room.candidate(case, receipt)
    edits = list(enumerate(dry.masks(pads), BRANCH+1))
    target = source.write_movie(parent, edits, OUT / "first-contact-down.fm2")
    old, new = carry.fm2.read_movie(MOVIE)[3], carry.fm2.read_movie(target)[3]
    assert old[:START] == new[:START] and old[END:] == new[END:]
    assert all(a[0::2] == b[0::2] for a, b in zip(old, new))
    source.OUT = OUT
    rows, proof = source.pin(target, "first-contact-down", START, ROOM, play)
    assert all(rows[f] == tape[f] for f in range(START, BRANCH+1))
    assert (rows[date][0x0e], carry.x16(rows[date]), carry.camera(rows[date]), rows[date][0x6ff]) == (3, x, cam, scroll)
    first_change = next((f for f in range(date, ROOM+1) if rows[f][0x750:0x752] != bytes((47, 0))), None)
    playable = next((f for f in range(date+1, ROOM+1) if carry.live(rows[f]) and carry.camera(rows[f]) == 0), None)
    witness = HERE / "candidates" / target.name
    if play and not witness.exists():
        witness.parent.mkdir(exist_ok=True)
        shutil.copyfile(target, witness)
    assert carry.digest(witness) == proof["movie_sha256"]
    return dict(case=case, movie=witness.relative_to(HERE).as_posix(), matched=BRANCH-START+1,
                before=arc.point(date-1, rows[date-1]), latch=arc.point(date, rows[date]),
                first_wrong_destination=first_change and arc.point(first_change, rows[first_change]),
                playable=playable and arc.point(playable, rows[playable]), **proof)


def body_tiles(tape):
    tiles = dry.recovery.terrain(tape[BRANCH])
    for y in dry.recovery.ROWS:
        tiles[1296, y] = arc.tile(tape[BRANCH], 1296, y)
    assert (tiles[1344, 176], tiles[1360, 176]) == (0x14, 0x15)
    return tiles


def body_alternative(tape, start):
    tiles = body_tiles(tape)
    resolve = dry.recovery.collision_model(tiles)
    root = dry.observed(tape[start])
    assert root.vertical[0] == 94+4*(start-BODY_START) and root.motion[0] == CAP
    for f in range(start+1, 7152):
        before = dry.observed(tape[f-1])
        assert before.vertical[-1] == 1 and not tape[f][0x6fc] & 128
        move = dry.advance(before, dry.entry.input_class(tape[f][0x6fc], False, False), resolve)
        assert (move.pose, move.scroll, move.sides) == (dry.observed(tape[f]), tape[f][0x6ff], tape[f][0x490])
        assert all(x < 1312 or x > 1376 for _, _, x, _ in arc.inventories(tape[f]))
    moves, layers, contacts = 0, {}, Counter()
    best = None
    pending = {root: b""}
    for f in range(start+1, BODY_END+1):
        next_states = {}
        for pose, history in pending.items():
            for args, pad in dry.choices(False, False):
                result = dry.advance(pose, args, resolve)
                after = result.pose
                moves += 1
                path = history+bytes((pad,))
                if after.motion[0] < 0:
                    continue
                if result.sides != 255 or after.vertical[-1] == 0:
                    contacts[f, after.vertical[0], after.vertical[-1], result.shove] += 1
                    if after.vertical[0] == 144 and after.vertical[-1] == 0:
                        incoming = after.x-result.shove*PIXEL
                        reach = after.x+dry.foot_reach(after.motion[0], DEADLINE-f)
                        rank = (reach, incoming, after.motion[0])
                        if best is None or rank > best[0]:
                            best = rank, f, result, path
                    continue
                if f < BODY_END:
                    next_states.setdefault(after, path)
        assert moves <= 200_000 and len(next_states) <= 40_000
        layers[f] = len(next_states)
        pending = next_states
    outcome = None
    if best:
        rank, f, moved, path = best
        outcome = dict(dry.summary(f, moved.pose), terminal_x=rank[0]/PIXEL, incoming_x=rank[1]/PIXEL,
                       sides=moved.sides, shove=moved.shove, pipe=moved.pipe, pads=dry.masks(path))
        assert not moved.pipe
    return dict(matched=7151-start, checks=moves, layers=layers,
                contacts=sorted((*key, n) for key, n in contacts.items()), best=outcome), best


def pin_body(receipt, tape, start, best, play):
    _, foot, predicted, path = best
    parent = room.candidate(BODY_CASE, receipt)
    control = dry.masks(path[:-1]+bytes((path[-1] | 4,)))
    edits = [*enumerate(control, start+1), (DEADLINE, "..D.....")]
    target = source.write_movie(parent, edits, OUT / "lower-body-contact.fm2")
    before, after = carry.fm2.read_movie(MOVIE)[3], carry.fm2.read_movie(target)[3]
    assert before[:START] == after[:START] and before[END:] == after[END:]
    assert all(a[0::2] == b[0::2] for a, b in zip(before, after))
    source.OUT = OUT
    rows, proof = source.pin(target, "lower-body-contact", START, END, play)
    assert all(rows[f] == tape[f] for f in range(START, start+1))
    assert rows[foot-1][0x1d] == 1 and not rows[foot-1][0x785]
    tiles = body_tiles(tape)
    resolve = dry.recovery.collision_model(tiles)
    motion = dry.observed(rows[start])
    for f, pad in enumerate(path, start+1):
        observed_pad = pad | (4 if f == foot else 0)
        assert rows[f][0x6fc] == observed_pad
        move = dry.advance(motion, dry.entry.input_class(observed_pad, False, False), resolve)
        assert (dry.observed(rows[f]), rows[f][0x6ff], rows[f][0x490]) == (move.pose, move.scroll, move.sides)
        motion = move.pose
    assert (dry.observed(rows[foot]), rows[foot][0x6ff], rows[foot][0x490]) == (
        predicted.pose, predicted.scroll, predicted.sides)
    contact_y = dry.recovery.vertical_options(dry.recovery.vstate(rows[foot-1]))[0][0]
    contact_x = (predicted.pose.x - predicted.shove*PIXEL)//PIXEL
    samples = tuple(tiles[((contact_x+dx)//16*16, (contact_y+32)//16*16)] for dx in (3, 12))
    assert contact_y == 146 and samples == (0, 0x14)
    assert rows[foot][0x0b] & 4 and rows[DEADLINE][0x0b] & 4
    assert all(carry.live(rows[f]) and rows[f][0x750:0x752] == bytes((47, 0)) for f in range(foot, END+1))
    saved = HERE / "candidates" / target.name
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(target, saved)
    assert carry.digest(saved) == proof["movie_sha256"]
    return dict(movie=saved.relative_to(HERE).as_posix(), case=BODY_CASE, inherited=start-START+1,
                matched_changed=foot-start, incoming_y=contact_y, foot_tiles=samples,
                pre_foot=arc.point(foot-1, rows[foot-1]), foot=arc.point(foot, rows[foot]),
                attempted_down=arc.point(DEADLINE, rows[DEADLINE]), **proof)


def run(play):
    pinned, prior, auth = control()
    tapes, receipt, scores, reps, resolve, counts = long_arcs(pinned, prior, play)
    results, chosen = {}, []
    for case in reps:
        root, proof = match_path(tapes[case], resolve)
        comparison, best = checked_entry(root, resolve)
        results[case] = dict(proof, root=dry.summary(BRANCH, root), **comparison)
        if best and (comparison["correct"] or (case != "a2-control" and best[1][3] == 1)):
            correct = bool(comparison["correct"])
            chosen.append((not correct, best[0], case, best))
    proof = dict(control=auth, native=dict(receipt=source.trimmed(receipt), counts=counts), checked=results)
    start = BODY_START
    primary, body = body_alternative(tapes[BODY_CASE], start)
    proof["lower_body"] = {start: primary}
    if not body:
        start -= 1
        extended, body = body_alternative(tapes[BODY_CASE], start)
        assert primary["checks"]+extended["checks"] <= 200_000
        proof["lower_body"][start] = extended
    if chosen:
        _, _, case, option = min(chosen)
        proof["original_start"] = original_start(case, option, receipt, tapes[case], play)
    elif body:
        proof["original_start"] = pin_body(receipt, tapes[BODY_CASE], start, body, play)
    return proof, scores


def results_csv(scores):
    columns = ("case", "shallow", "stop", "destination_change", "first_x_ticks", "first_camera", "y7157", "state7157")
    writer = csv.DictWriter(sys.stdout, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows(dict(case=case, **result) for case, result in scores.items())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--csv", action="store_true")
    flags = parser.parse_args()
    evidence, scores = run(flags.play)
    if flags.csv:
        results_csv(scores)
    else:
        print(json.dumps(evidence, indent=2))
