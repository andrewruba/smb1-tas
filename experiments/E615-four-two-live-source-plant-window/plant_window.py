#!/usr/bin/env python3
"""Measure source-pipe descents with the stock source Piranha present."""

import argparse
from collections import Counter
import csv
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
EXPS = HERE.parent
ROOT = EXPS.parent
OUT = ROOT / "local/experiments/E615"
E604 = EXPS / "E604-four-two-earlier-wide-vine-transfer"
E602 = EXPS / "E602-four-two-tall-foot-facing"
E428 = EXPS / "E428-four-two-lift-runoff"
START, END, PLANT_X = 7113, 7166, 1352
CASE = "lift-7005-a8-near10-tall7076"

sys.path.insert(0, str(EXPS / "E607-four-two-source-edge-camera"))
from source_edge import at, arc, carry, dry, room, source, PIPE


def plant(ram):
    for i in range(6):
        if ram[0x0f + i] and ram[0x16 + i] == 13 and 256 * ram[0x6e + i] + ram[0x87 + i] == PLANT_X:
            offset = 0x4ac + 4 * (i + 1)
            return dict(slot=i, y=ram[0xcf + i], box=list(ram[offset:offset + 4]), kind=ram[0x49a + i],
                        hidden=ram[0x3d8 + i], speed=carry.signed(ram[0x58 + i]),
                        moving=ram[0xa0 + i], timer=ram[0x78a + i], state=ram[0x1e + i])
    return None


def overlaps(p, q):
    return all(p[i] <= q[i + 2] and q[i] <= p[i + 2] for i in (0, 1))


def sample(date, r):
    return dict(at(date, r), box=list(r[0x4ac:0x4b0]), checked=r[0x09] % 2 == 0,
                frame_counter=r[0x09], plant=plant(r))


def controls():
    record = carry.load(E604 / "evidence.json")["continued"]
    folder = OUT.parent / "E604/geometry"
    nonce = carry.load(folder / "run.json")
    trace = carry.digest(folder / "trace.csv")
    assert nonce["status"] == "complete" and trace == nonce["outputs_sha256"]["trace.csv"] == record["receipt"]["trace_sha256"]
    assert record["observed"][CASE]["same_source_motion"] and record["observed"][CASE]["first_plant"] == 7068
    movie = folder / "candidates" / f"{CASE}.fm2"
    assert carry.digest(movie) == nonce["candidate_sha256"][movie.name]
    tc = carry.load(ROOT / "toolchain.json")
    assert nonce["hashes_sha256"]["rom"] == tc["baseline"]["rom_file_sha256"]
    assert nonce["hashes_sha256"]["runner"] == carry.digest(ROOT / "external/nesl/build/nesl")
    rows = {f: ram for n, f, ram in carry.observed(folder) if n == CASE}
    assert arc.footing(rows[START], 64, 1248, 1280) and not rows[START][0x0d] & 128
    assert arc.footing(rows[7151], 128, 1344, 1376) and plant(rows[7151])["kind"] == 9
    prior = carry.load(E602 / "evidence.json")["pinned"]
    donor = E602 / prior["movie"]
    donor_rows, donor_trace = carry.pin_samples(donor, OUT.parent / "E602" / prior["archive"])
    assert (carry.digest(donor), donor_trace) == (prior["movie_sha256"], prior["trace_sha256"])
    assert donor_rows[7161][0x0e] == 3 and donor_rows[7161][0x6ff] == 0 and not plant(donor_rows[7161])
    old = E428 / "candidates/no-vine-runoff.fm2"
    older, older_trace = carry.pin_samples(old, OUT.parent / "E428/fceux-runoff-001")
    death = sample(7155, older[7155])
    assert carry.live(older[7154]) and death["checked"] and death["engine"] == 11
    assert death["plant"]["kind"] == 9 and overlaps(death["box"], death["plant"]["box"])
    for label, digest in dry.recovery.audit.GAME_SOURCE.items():
        assert carry.digest(dry.recovery.audit.GAME_DIR / label) == digest
    return movie, rows, donor, donor_rows, dict(parent=dict(movie_sha256=carry.digest(movie), trace_sha256=trace,
                                               tall=sample(START, rows[START]), foot=sample(7151, rows[7151])),
                                    donor=dict(movie_sha256=carry.digest(donor), trace_sha256=donor_trace),
                                    E428=dict(movie_sha256=carry.digest(old), trace_sha256=older_trace, injury=death))


def observations(tape):
    checked = [(f, r) for f, r in tape.items() if 7148 <= f <= END]
    foot = next((f for f, r in checked if carry.live(r) and arc.footing(r, 128, 1344, 1376)), None)
    injury = next((f for f, r in tape.items() if r[0x0e] == 11), None)
    live = [f for f, r in checked if carry.live(r)]
    latch = next((f for f, r in checked if r[0x0e] == 3), None)
    return dict(foot=foot, first_injury=sample(injury, tape[injury]) if injury else None, last_live=max(live, default=None),
                latch=sample(latch, tape[latch]) if latch else None,
                leadin={f:sample(f, tape[f]) for f in range(7154, 7162)},
                at_7160=sample(7160, tape[7160]))


def run_native(movie, rows, donor, play):
    room.OUT = OUT
    donor_pads = room.pads(donor)
    incumbent = room.pads(movie)
    plans = {f"j{launch}-a{length}": tuple(carry.RIGHT[:-1] + "A" if launch <= f < launch + length else carry.RIGHT
                                           for f in range(START + 1, END + 1))
             for launch, length in product(range(7114, 7119), (8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 29, 32))}
    plans["donor-brake"] = tuple(donor_pads[f] if 7152 <= f <= 7161 else incumbent[f] for f in range(START + 1, END + 1))
    tapes, receipt = room.batch("source-plant-descents", movie, START, END, plans, rows, 11000, play)
    assert len(tapes) == 61
    return tapes, receipt, {name: observations(tape) for name, tape in tapes.items()}


def matched_input(movie, rows, donor, donor_rows, play):
    room.OUT = source.OUT = OUT
    name = "matched-source-plant"
    pads = room.pads(donor)
    tapes, receipt = room.batch("matched-finishing-input", movie, START, END,
                               {name: tuple(pads[f] for f in range(START + 1, 7162))}, rows, 7300, play)
    tape = tapes[name]
    selected = room.candidate(name, receipt)
    pinned = HERE / "candidates" / f"{name}.fm2"
    if play and not pinned.exists():
        pinned.parent.mkdir(exist_ok=True)
        pinned.write_bytes(selected.read_bytes())
    assert carry.digest(pinned) == carry.digest(selected)
    before, after = (carry.fm2.read_movie(m)[3] for m in (movie, pinned))
    assert len(before) == len(after) and before[:START] == after[:START] and before[7161:] == after[7161:]
    assert all(a[0::2] == b[0::2] for a, b in zip(before, after))
    pin, proof = source.pin(pinned, name, START, END, play)
    assert tape == pin
    first_injury = next(f for f, r in pin.items() if r[0x0e] == 11)
    matches = [f for f in range(START, first_injury) if f in donor_rows
               and room.motion(tape[f]) == room.motion(donor_rows[f])]
    lead_in = first_injury
    while lead_in - 1 in matches:
        lead_in -= 1
    pinned_ram = pin[first_injury]
    injury = sample(first_injury, pinned_ram)
    assert injury["checked"] and overlaps(injury["box"], injury["plant"]["box"])
    assert carry.camera(pinned_ram) <= 1216 and pinned_ram[0x750:0x752] == PIPE
    return dict(proof, movie=pinned.relative_to(HERE).as_posix(), matched=len(pin), native=source.trimmed(receipt),
                motion_match_before_injury=[lead_in, first_injury - 1], injury=injury,
                donor_same_frame=sample(first_injury, donor_rows[first_injury]),
                donor_entry=sample(7161, donor_rows[7161]))


def largest_descent():
    maximums, samples = [0, 0], 0
    fall = dry.recovery.gravity.fall
    for force in (96, 112, 144):
        # After a stock downward step at raw 4, a fraction >=128 is
        # cleared. Raw 5 can only come from a raw-4 fraction wrapping
        # with the 144-unit adder. Its remainder is then at most 15.
        ranges = [(speed, 256 if speed < 4 else 128) for speed in range(5)]
        if force == 144:
            ranges.append((5, 16))
        for speed, limit in ranges:
            for fraction, carry_byte in product(range(limit), range(256)):
                old = (0, speed, fraction, carry_byte, force, force, 1)
                single = fall(old, False)
                double = fall(single, False)
                maximums[0] = max(maximums[0], single[0])
                maximums[1] = max(maximums[1], double[0])
                samples += 1
    return maximums, samples


def preceding_check(tapes):
    live = [(name, tape) for name, tape in tapes.items() if all(carry.live(tape[f]) for f in range(7154, 7162))]
    assert live
    # The source plant is already stationary at the active height. Its
    # frame timer prevents movement even when approach X changes.
    for name, tape in live:
        for f in range(7154, 7162):
            r, obj = tape[f], plant(tape[f])
            assert obj["hidden"] == obj["moving"] == obj["state"] == 0 and obj["timer"] > 0
            box = obj["box"]
            assert [box[0] + carry.camera(r), box[1], box[2] + carry.camera(r), box[3]] == [1355, 150, 1365, 156]
            assert (obj["y"], obj["kind"], (r[0x09] & 1) == 0) == (136, 9, bool(f & 1))
    boxes = (1355, 150, 1365, 156)
    max_fall, evaluations = largest_descent()
    assert max_fall == [6, 10]
    screen = {}
    for date in (7160, 7161):
        preceding = 7159
        # Zero saved scroll needs a mouth column one update before Down.
        # No ground reset changes the ordinary cap in this local region.
        min_x = (1348 * 16 - (date - 1 - preceding) * 40) // 16
        max_x = 1216 + 133
        min_y = 128 - max_fall[date - preceding - 1]
        poss = list(product(range(min_x, max_x + 1), range(min_y, 133)))
        avoided = [(x, y) for x, y in poss if not overlaps((x + 3, y + 20, x + 13, y + 32), boxes)]
        screen[date] = dict(checked_frame=preceding, x_integer=[min_x, max_x], y_before=[min_y, 132],
                            possible_boxes=len(poss), clear_boxes=avoided)
    label, rows = live[0]
    return dict(hypothesis="ordinary gap-133 descent with the stationary active plant", max_fall=max_fall,
                gravity_inputs=evaluations, live_comparisons=len(live), stationary_box=list(boxes),
                sample=sample(7159, rows[7159]) | {"trial": label}, deadlines=screen)


def run(play):
    root, rows, donor, donor_rows, known = controls()
    tapes, receipt, trials = run_native(root, rows, donor, play)
    bounds = preceding_check(tapes)
    matched = matched_input(root, rows, donor, donor_rows, play)
    injury_dates = Counter((r["first_injury"] or {}).get("frame", 0) for r in trials.values())
    first_feet = Counter(r["foot"] or 0 for r in trials.values())
    best = max(trials, key=lambda name: (trials[name]["at_7160"]["engine"] == 8, trials[name]["at_7160"]["x"], name))
    evidence = dict(control=known, native=source.trimmed(receipt), bounds=bounds, matched_input=matched,
                    feet=sorted(first_feet.items()), injuries=sorted(injury_dates.items()),
                    best_live_7160=dict(trial=best, **trials[best]["at_7160"]),
                    donor_brake=trials["donor-brake"]["first_injury"],
                    valid_latches=[name for name, r in trials.items() if r["latch"] and r["latch"]["destination"] == [47, 0]
                                   and r["latch"]["scroll"] == 0])
    return evidence, trials


def csv_rows(trials):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("case", "first_shallow", "last_normal", "injury", "x7160", "y7160", "camera7160", "latch"))
    for name, r in trials.items():
        entry, injury, due = r["latch"] or {}, r["first_injury"] or {}, r["at_7160"]
        writer.writerow((name, r["foot"], r["last_live"], injury.get("frame"), due["x"], due["y"], due["camera"], entry.get("frame")))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--play", action="store_true")
    ap.add_argument("--csv", action="store_true")
    args = ap.parse_args()
    evidence, trials = run(args.play)
    if args.csv:
        csv_rows(trials)
    else:
        print(json.dumps(evidence, indent=2))
