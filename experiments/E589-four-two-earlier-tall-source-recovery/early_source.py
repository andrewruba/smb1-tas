#!/usr/bin/env python3
"""Test the stock NES pipe-top graft and its camera-held source recovery."""

import argparse
from collections import Counter
import csv
from functools import cache
from itertools import product
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E589"
E511 = EXP / "E511-four-two-running-pipe-edge"
E512 = EXP / "E512-four-two-faster-head-bump-takeoff"
E515 = EXP / "E515-four-two-masked-pipe-recovery"
MOVIE = E512 / "candidates/faster-gap123-source.fm2"
ORIGINAL = E511 / "candidates/early-tall-rehop.fm2"
START, ROOF, END, FOLLOW, DEADLINE = 7052, 7106, 7163, 7176, 7160
CAP, PIXEL, CAMERA, MOUTH = 40, 16, 1216, 1348*16
FIRST_JUMPS = ((7053, 17), (7084, 14))
BUTTONS = {"right": "R.....B.", "left": ".L....B.", "both": "RL....B.", "coast": "......B."}

sys.path.insert(0, str(EXP / "E581-four-two-tall-pipe-short-double-hop"))
from short_hop import carry, footing, gap, inventories, point, room, source, tile


def control():
    e511 = carry.load(E511 / "evidence.json")["pinned"]
    e512 = carry.load(E512 / "source-evidence.json")["source"]["pinned"]["safe_source"]
    old, sha_old = carry.pin_samples(ORIGINAL, OUT.parent / "E511/fceux-early-tall-rehop")
    new, sha_new = carry.pin_samples(MOVIE, OUT.parent / "E512/fceux-faster-gap123-source")
    assert (carry.digest(ORIGINAL), sha_old) == (e511["movie_sha256"], e511["trace_sha256"])
    assert (carry.digest(MOVIE), sha_new) == (e512["movie_sha256"], e512["trace_sha256"])
    assert all(carry.digest(source.GAME_DIR / p) == sha for p, sha in source.GAME_SOURCE.items())
    assert footing(old[ROOF], 64, 1248, 1280) and not footing(old[ROOF-1], 64, 1248, 1280)
    assert footing(new[START], 176, 0, 4096)
    for f in range(START, END+1):
        assert carry.x16(new[f]) - carry.x16(old[f]) == 3
        assert new[f][0x57] == old[f][0x57] == CAP and gap(new[f]) == gap(old[f]) == 123
        assert all(x != 1352 or actor != 13 for row in (old[f], new[f]) for _, actor, x, _ in inventories(row))
    assert (tile(new[7143], 1344, 160), tile(new[7143], 1344, 176)) == (0x10, 0x14)
    assert (tile(new[7143], 1360, 160), tile(new[7143], 1360, 176)) == (0x11, 0x15)
    prior = carry.load(E515 / "evidence.json")["return_past_deadline"]["replay"]
    prior_movie = E515 / prior["file"]
    prior_rows, sha_prior = carry.pin_samples(prior_movie, OUT.parent / "E515/fceux-interior-return")
    assert (carry.digest(prior_movie), sha_prior) == (prior["movie_sha256"], prior["trace_sha256"])
    assert footing(prior_rows[7148], 144, 1344, 1376) and footing(prior_rows[7165], 128, 1344, 1376)
    return old, new, dict(E511_movie=e511["movie_sha256"], E511_trace=sha_old, E512_movie=e512["movie_sha256"],
                          E512_trace=sha_new, E515_movie=prior["movie_sha256"], E515_trace=sha_prior,
                          origin=point(START, new[START]), prior_tall=point(ROOF, old[ROOF]),
                          prior_body=point(7148, prior_rows[7148]), prior_return=point(7165, prior_rows[7165]))


def batch(label, plans, control_rows, end, budget, play):
    room.OUT = OUT
    schedules = {name: carry.route(START, end, jumps, edits) for name, (jumps, edits) in plans.items()}
    rows, receipt = room.batch(label, MOVIE, START, end, schedules, control_rows, budget, play)
    for tape in rows.values():
        assert all(x != 1352 or actor != 13 for row in tape.values() for _, actor, x, _ in inventories(row))
    return rows, receipt


def safe(ram):
    return carry.live(ram) and carry.camera(ram) <= CAMERA and ram[0x750:0x752] == bytes((47, 0))


def body(ram):
    return safe(ram) and footing(ram, 144, 1344, 1376)


def body_edge(ram):
    # The feet can ground first and the ordered side probe can then leave
    # the only foot west of the pipe. Count this separately from body().
    return (safe(ram) and (ram[0xce], ram[0x1d], ram[0x57], ram[0x785], ram[0x490]) == (144, 0, 0, 16, 254)
            and carry.x16(ram)//16 == 1331 and tile(ram, 1344, 176) == 0x14)


@cache
def favorable(raw, remaining):
    # E515 grants two raw units of acceleration plus a choice of a free
    # single-pixel east correction before the terminal foot sample.
    if remaining == 0:
        return 0
    raw = min(CAP, max(0, raw)+2)
    normal = raw+favorable(raw, remaining-1)
    return max(normal, PIXEL+favorable(0, remaining-1)) if remaining > 1 else normal


def status(tape):
    first_stop = next((f for f in range(7139, min(max(tape), DEADLINE)+1)
                       if safe(tape[f]) and tape[f][0x785] == 16 and not tape[f][0x57]), None)
    lower = next((f for f in range(7139, max(tape)+1) if body(tape[f])), None)
    edge = next((f for f in range(7139, max(tape)+1) if body_edge(tape[f])), None)
    shallow = next((f for f in range(7139, max(tape)+1) if safe(tape[f])
                    and footing(tape[f], 128, 1344, 1376)), None)
    mouth = next((f for f in range(7139, max(tape)+1) if safe(tape[f])
                  and footing(tape[f], 128, 1344, 1376) and MOUTH <= carry.x16(tape[f]) < 1357*16), None)
    supported = tape[lower] if lower else None
    stop = tape[first_stop] if first_stop else None
    end_x = None
    if stop and stop[0x490] == 254:
        end_x = carry.x16(stop)+PIXEL+favorable(0, DEADLINE-first_stop-1)
    return dict(live_7120=carry.live(tape[7120]), first_stop=first_stop,
                stop_x_ticks=carry.x16(stop) if stop else None, stop_y=stop[0xce] if stop else None,
                stop_bound_x_ticks=end_x, body=lower, body_x_ticks=carry.x16(supported) if supported else None,
                edge_body=edge, shallow=shallow, mouth=mouth)


def graft(control_rows, original, play):
    plans = {f"roof{f}-a{held}": (FIRST_JUMPS+((f, held),), ())
             for f, held in product(range(7107, 7111), (*range(1, 11), 12, 14, 16, 19, 24, 28))}
    plans["no-rehop"] = FIRST_JUMPS, ()
    rows, receipt = batch("tall-graft", plans, control_rows, END, 15000, play)
    reports = {}
    expected = rows["roof7107-a2"]
    for name, tape in rows.items():
        assert tape[ROOF] == expected[ROOF]
        assert carry.x16(tape[ROOF]) == carry.x16(original[ROOF])+3 and tape[ROOF][0x57] == CAP
        assert footing(tape[ROOF], 64, 1248, 1280) and not footing(tape[ROOF-1], 64, 1248, 1280)
        reports[name] = status(tape)
    assert reports["roof7107-a2"]["shallow"] == 7145
    assert all(carry.x16(expected[f]) == carry.x16(original[f])+3 and expected[f][0xce] == original[f][0xce]
               and expected[f][0x57] == original[f][0x57] for f in range(ROOF, END+1))
    return rows, receipt, plans, reports


def near_stops(initial, scores):
    choices = {}
    for case, details in scores.items():
        f = details["first_stop"]
        if f not in (7144, 7145):
            continue
        ram = initial[case][f]
        key = f, carry.x16(ram), *[ram[i] for i in (0xce, 0x9f, 0x705, 0x416, 0x490)]
        choices.setdefault(key, case)
    ordered = sorted(choices.values(), key=lambda c: (scores[c]["body"] or END+1,
                                                       scores[c]["first_stop"], -scores[c]["stop_x_ticks"], c))
    kept = []
    for date in (7144, 7145):
        hit = next((name for name in ordered if scores[name]["first_stop"] == date), None)
        if hit:
            kept.append(hit)
    return (kept+[name for name in ordered if name not in kept])[:3]


def recover(initial, scores, seeds, control_rows, play):
    plans, homes = {}, {}
    for seed in near_stops(initial, scores):
        f = scores[seed]["first_stop"]
        for first, second in product(BUTTONS, repeat=2):
            name = f"{seed}-{first}-{second}"
            edits = ((f+1, f+1, BUTTONS[first]), (f+2, f+2, BUTTONS[second]))
            plans[name] = seeds[seed][0], edits
            homes[name] = seed, f
    if not plans:
        return {}, None, {}, {}
    rows, receipt = batch("first-hold", plans, control_rows, END, 13000, play)
    progress = {}
    for name, tape in rows.items():
        seed, f = homes[name]
        assert all(tape[k] == initial[seed][k] for k in range(START, f+1))
        progress[name] = status(tape)
    return rows, receipt, plans, progress


def next_jump(rows, scores, warm, control_rows, play):
    floors = {}
    for name, result in scores.items():
        f = result["body"]
        if not f or f >= 7148:
            continue
        ram = rows[name][f]
        key = f, carry.x16(ram), carry.camera(ram), *[ram[i] for i in (0x57, 0x700, 0x705, 0x33, 0x45, 0x490, 0x416)]
        floors.setdefault(key, name)
    cases, homes = {}, {}
    for key in sorted(floors, key=lambda key: (key[0], -key[1], key[2]))[:2]:
        f = key[0]
        name = floors[key]
        for held, (direction, pad) in product((1, 2), BUTTONS.items()):
            label = f"{name}-body{f+1}-a{held}-{direction}"
            old_jumps, edits = warm[name]
            cases[label] = old_jumps+((f+1, held),), edits+((f+1, f+1, pad),)
            homes[label] = name, f
    if not cases:
        return {}, None, {}, {}
    result, receipt = batch("body-rehop", cases, control_rows, FOLLOW, 10000, play)
    scores = {}
    for name, tape in result.items():
        parent, f = homes[name]
        assert all(tape[k] == rows[parent][k] for k in range(START, f+1))
        assert tape[f+1][0x6fc] & 128
        info = status(tape)
        shallow = next((d for d in range(f+2, FOLLOW+1) if safe(tape[d]) and footing(tape[d], 128, 1344, 1376)), None)
        scores[name] = info | {"shallow": shallow}
    return result, receipt, cases, scores


def digest_summary(scores):
    counts = {field: sorted(Counter(row[field] for row in scores.values() if row[field]).items())
              for field in ("first_stop", "body", "edge_body", "shallow", "mouth")}
    closest_hold = max((item["stop_bound_x_ticks"] for item in scores.values() if item["stop_bound_x_ticks"]), default=None)
    return dict(live_7120=sum(row["live_7120"] for row in scores.values()), counts=counts,
                favorable_7160_x_ticks=closest_hold)


def pin(candidate, tape, receipt, row, play):
    parent = room.candidate(candidate, receipt)
    origin, end = ROOF, max(tape)
    target = HERE / "candidates/earlier-tall-source.fm2"
    if play and not target.exists():
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(parent, target)
    assert carry.digest(parent) == carry.digest(target)
    old, new = carry.fm2.read_movie(MOVIE)[3], carry.fm2.read_movie(target)[3]
    assert old[:START] == new[:START] and old[end:] == new[end:]
    assert all(before[0::2] == after[0::2] for before, after in zip(old, new))
    source.OUT = OUT
    rows, proof = source.pin(target, "earlier-tall-source", origin, end, play)
    assert rows == {f: tape[f] for f in range(origin, end+1)}
    return dict(case=candidate, movie=target.relative_to(HERE).as_posix(), matched=len(rows),
                tall=point(ROOF, rows[ROOF]), body=point(row["body"], rows[row["body"]]) if row["body"] else None,
                shallow=point(row["shallow"], rows[row["shallow"]]) if row["shallow"] else None,
                after_shallow=point(7165, rows[7165]) if 7165 in rows else None,
                deadline=point(DEADLINE, rows[DEADLINE]), **proof)


def run(play):
    old, control_rows, auth = control()
    grafted, receipt, plans, original = graft(control_rows, old, play)
    recovered, recovery_receipt, recovery_plans, movement = recover(grafted, original, plans, control_rows, play)
    rows, scored = grafted | recovered, original | movement
    jump_rows, jump_receipt, _, jumps = next_jump(rows, scored, plans | recovery_plans, control_rows, play)
    rows.update(jump_rows)
    scored.update(jumps)
    data = dict(control=auth, graft=dict(receipt=source.trimmed(receipt), **digest_summary(original)),
                graft_tall=point(ROOF, grafted["roof7107-a2"][ROOF]),
                cap_source=point(7147, grafted["roof7107-a2"][7147]))
    archive = {name: receipt for name in grafted}
    if recovery_receipt:
        data["recover"] = dict(receipt=source.trimmed(recovery_receipt), **digest_summary(movement))
        archive.update({name: recovery_receipt for name in recovered})
    if jump_receipt:
        data["rehop"] = dict(receipt=source.trimmed(jump_receipt), **digest_summary(jumps))
        archive.update({name: jump_receipt for name in jump_rows})
    viable = [case for case, row in jumps.items() if row["shallow"] and row["shallow"] < 7165]
    if viable:
        winner = min(viable, key=lambda n: (scored[n]["shallow"], -carry.x16(rows[n][scored[n]["shallow"]]), n))
    else:
        floors = [case for case in original | movement if scored[case]["body"] and scored[case]["body"] < 7148]
        winner = min(floors, key=lambda n: (scored[n]["body"], -scored[n]["body_x_ticks"], n)) if floors else "roof7107-a2"
    data["pinned"] = pin(winner, rows[winner], archive[winner], scored[winner], play)
    return data, scored


def csv_rows(scored):
    fields = ("case", "live_7120", "first_stop", "stop_x_ticks", "stop_y", "stop_bound_x_ticks",
              "body", "body_x_ticks", "edge_body", "shallow", "mouth")
    result = csv.DictWriter(sys.stdout, fieldnames=fields, lineterminator="\n")
    result.writeheader()
    result.writerows(dict(case=case, **values) for case, values in scored.items())


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--play", action="store_true")
    args.add_argument("--csv", action="store_true")
    opts = args.parse_args()
    evidence, scores = run(opts.play)
    if opts.csv:
        csv_rows(scores)
    else:
        print(json.dumps(evidence, indent=2))
