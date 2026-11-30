#!/usr/bin/env python3
"""Measure new brick departures on the faster stock NES 4-2 running line."""

import argparse
from collections import Counter
import csv
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent
OUT = ROOT / "local/experiments/E547"
E541 = EXP / "E541-four-two-wide-last-held-facing"
MOVIE = E541 / "candidates/wide-held-carry.fm2"
VERIFIER = EXP / "E105-eight-four-nearer-fish/verify.py"
FIRST, BRICK_END, DESCENT, LAST = 7087, 7140, 7146, 7160
CAP, A = 40, 128

sys.path.insert(0, str(EXP / "E545-four-two-new-wide-descent-coverage"))
from descent import actors, carry, compare, foot_reach, recovery


def controls():
    prior = carry.load(E541 / "evidence.json")["pinned"]
    recorded, sha = carry.pin_samples(MOVIE, OUT.parent / "E541/fceux-wide-held-carry-offscreen")
    assert (carry.digest(MOVIE), sha) == (prior["movie_sha256"], prior["trace_sha256"])
    assert all(carry.digest(recovery.audit.GAME_DIR / f) == sha for f, sha in recovery.audit.GAME_SOURCE.items())
    original = {f: recorded[f] for f in range(FIRST, LAST+1)}
    assert carry.x16(original[BRICK_END-1]) == 20923 and ground(original[BRICK_END-1], 112)
    assert carry.x16(original[BRICK_END]) == 20963 and not ground(original[BRICK_END], 112)
    assert recovery.audit.tile(original[BRICK_END-1], 1296, 144) == 92
    assert recovery.audit.tile(original[BRICK_END-1], 1312, 144) == 0
    return original, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=sha, source=position(DESCENT, original[DESCENT]))


def run(name, schedules, original, cap, play):
    carry.OUT = OUT
    job = carry.job_for(MOVIE, FIRST, LAST, schedules.items(), ((FIRST, LAST),))
    assert job["limits"]["max_emulated_frames"] <= cap
    rows, receipt = carry.batch(name, MOVIE, job, play)
    assert rows.pop("baseline") == original
    return rows, receipt


def ground(ram, y):
    return carry.live(ram) and (ram[0xce], ram[0x1d], ram[0x9f]) == (y, 0, 0)


def support(tape, start=7138, end=7140):
    return tuple(f for f in range(start, end+1)
                 if ground(tape[f], 112) and 1280*16 <= carry.x16(tape[f]) < 1312*16)


def tall(tape):
    return tuple(f for f, ram in tape.items()
                 if ground(ram, 64) and 1230*16 <= carry.x16(ram) < 1280*16)


def gap(ram):
    return carry.x16(ram)//16 - carry.camera(ram)


def cap_through(tape, end):
    return all(carry.live(ram) and ram[0x57] == CAP and carry.x16(ram) == carry.x16(tape[FIRST])+40*(f-FIRST)
               for f, ram in tape.items() if f <= end)


def position(f, ram):
    return dict(carry.pose(f, ram), x16=carry.x16(ram), y_fraction=ram[0x433],
                y_carry=ram[0x416], y_force=ram[0x709], down_force=ram[0x70a])


def direct(original, play):
    jumps = {f"j{f}-a{held}": ((f, held),) for f, held in product((7088, 7089), range(15, 39))}
    plans = {name: carry.route(FIRST, LAST, recipe) for name, recipe in jumps.items()}
    rows, receipt = run("direct", plans, original, 11000, play)
    known = OUT.parent / "E541/pipes"
    older = carry.load(known/"run.json")
    assert carry.digest(known/"trace.csv") == older["outputs_sha256"]["trace.csv"]
    for name, f, ram in carry.observed(known):
        if f >= FIRST and f <= LAST and name in ("near17-tall29", "near17-tall30"):
            assert ram == rows[f"j7088-a{name[-2:]}"][f]
    assert rows["j7088-a30"] == original
    for name, tape in rows.items():
        ((f, _),) = jumps[name]
        assert ground(tape[f-1], 128) and not tape[f-1][0x0d] & A and tape[f][0x0d] & A
    return rows, plans, receipt


def brake_and_rehop(original, direct_rows, direct_plans, play):
    origins = {}
    order = ("j7088-a30", *sorted(n for n in direct_rows if n != "j7088-a30"))
    for name in order:
        tape = direct_rows[name]
        dates = support(tape)
        if dates and cap_through(tape, dates[-1]):
            signature = tuple((f, recovery.state(tape[f])) for f in dates)
            origins.setdefault(signature, name)
    roots = list(origins.values())[:3]
    assert roots
    plans, parents = {}, {}
    for name in roots:
        base = direct_plans[name]
        for held in range(3, 9):
            label, f = f"{name}-left{held}", BRICK_END+1-held
            plans[label] = base[:f-FIRST-1] + (carry.BRAKE,)*held + base[BRICK_END-FIRST:]
            parents[label] = (name, f)
        plans[f"{name}-both"] = base[:BRICK_END-FIRST-1] + (carry.BOTH,) + base[BRICK_END-FIRST:]
        parents[f"{name}-both"] = (name, BRICK_END)
    brake_rows, brake_receipt = run("brake", plans, original, 8900, play)
    for name, tape in brake_rows.items():
        parent, start = parents[name]
        assert all(tape[f] == direct_rows[parent][f] for f in range(FIRST, start))
    names = []
    for root in roots:
        names.append(root)
        eligible = [name for name, tape in brake_rows.items() if parents[name][0] == root and BRICK_END in support(tape)]
        if eligible:
            names.append(max(eligible, key=lambda name: carry.x16(brake_rows[name][DESCENT])))
    traces, pads = direct_rows | brake_rows, direct_plans | plans
    rehop_plans, rehop_parents = {}, {}
    for name in names:
        tape, base = traces[name], pads[name]
        dates = [f for f in support(tape) if not tape[f][0x0d] & A]
        for foot, held in product(sorted({dates[0], dates[-1]}) if dates else [], (1, 2)):
            first = foot + 1
            label = f"{name}-j{first}-a{held}"
            rehop_plans[label] = base[:foot-FIRST] + ("R.....BA",)*held + (carry.RIGHT,)*(LAST-foot-held)
            rehop_parents[label] = (first, name)
    rehop_rows, rehop_receipt = run("rehop", rehop_plans, original, 9100, play)
    assert brake_receipt["trials"] + rehop_receipt["trials"] <= 48
    for name, tape in rehop_rows.items():
        start, parent = rehop_parents[name]
        assert all(tape[f] == traces[parent][f] for f in range(FIRST, start))
        assert tape[start][0x1d] == 1 and tape[start][0x0d] & A
    return brake_rows, rehop_rows, brake_receipt, rehop_receipt, roots, len(origins)


def model(original, rows):
    tiles = recovery.terrain(original[DESCENT])
    resolve = recovery.collision_model(tiles)
    assert all(recovery.terrain(original[f]) == tiles for f in range(DESCENT, LAST+1))
    assert all(recovery.check_pair(original[f-1], original[f], resolve)[0] == 0 for f in range(DESCENT+1, LAST+1))
    roots = {recovery.state(original[DESCENT]): "E541"}
    admitted = Counter()
    for run, tapes, _ in rows:
        for name, tape in tapes.items():
            ram = tape[DESCENT]
            if not (carry.live(ram) and ram[0x754] == 1 and ram[0x490] == 255 and
                    not ram[0x723] and not ram[0x3a1] and ram[0x750:0x752] == bytes((47, 0))
                    and gap(ram) >= 131 and ram[0x57] <= CAP and carry.camera(ram) <= 1216
                    and all(not 1300 <= x <= 1400 for _, _, x in actors(ram))
                    and carry.x16(ram)+foot_reach(ram[0x57], LAST-DESCENT) >= recovery.MOUTH):
                continue
            assert recovery.terrain(ram) == tiles
            admitted[run] += 1
            roots.setdefault(recovery.state(ram), f"{run}/{name}")
    return dict(distinct=len(roots), admitted=dict(admitted), states=[dict(case=name, data=state) for state, name in roots.items()],
                result=compare(roots, resolve))


def phase(original, direct_plans, brake_rows, play):
    parent = "j7088-a30"
    pads = ("........", "R.......", ".L......", "RL......", carry.NEUTRAL, carry.RIGHT, carry.BRAKE, carry.BOTH)
    base = direct_plans[parent]
    schedules, inherited = {}, {}
    for held in (6, 7):
        tape = brake_rows[f"{parent}-left{held}"]
        assert BRICK_END in support(tape)
        at = tape[7156]
        assert (carry.camera(at) <= 1216) == (held == 7)
        first = BRICK_END + 1 - held
        start_index = first-FIRST-1
        underlying = base[:start_index] + (carry.BRAKE,)*held + base[BRICK_END-FIRST:]
        dates = range(first, BRICK_END+1) if held == 7 else range(7141, 7144)
        for date, pad in product(dates, pads):
            index = date-FIRST-1
            if pad == underlying[index]:
                continue
            label = f"left{held}-f{date}-p{pads.index(pad)}"
            schedules[label] = underlying[:index] + (pad,) + underlying[index+1:]
            inherited[label] = (date, tape)
    rows, receipt = run("phase", schedules, original, 12500, play)
    for name, tape in rows.items():
        edit, parent_tape = inherited[name]
        assert all(tape[f] == parent_tape[f] for f in range(FIRST, edit))
    return rows, receipt


def trace_result(name, tape):
    contacts = [position(f, ram) for f, ram in tape.items() if carry.live(ram) and ram[0x785] == 16]
    safe = [(f, ram) for f, ram in tape.items() if f >= DESCENT and ground(ram, 128) and carry.camera(ram) <= 1216
            and ram[0x750:0x752] == bytes((47, 0))]
    wider = [(f, ram) for f, ram in tape.items() if carry.live(ram) and gap(ram) > 131]
    metric = lambda item: (carry.x16(item[1]), -item[0])
    useful = [position(f, ram) for f, ram in wider if carry.camera(ram) <= 1216
              and carry.x16(ram)+foot_reach(max(0, carry.signed(ram[0x57])), LAST-f) >= recovery.MOUTH]
    plant = next((f for f, ram in tape.items() if any(kind == 13 and x == 1352 for _, kind, x in actors(ram))), None)
    return dict(case=name, tall=tall(tape), brick=support(tape), descent=position(DESCENT, tape[DESCENT]),
                first_contact=contacts[0] if contacts else None,
                last_safe=position(*max(safe, key=metric)) if safe else None,
                max_gap=max(gap(ram) for ram in tape.values() if carry.live(ram)),
                first_wider=position(*wider[0]) if wider else None, useful_wider=useful, source_plant=plant)


def run_pin(name, receipt, tape, play):
    movie = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
    assert carry.digest(movie) == receipt["candidates"][movie.name]
    archive = OUT / f"fceux-{name}"
    saved = HERE / "candidates" / movie.name
    if play and not archive.exists():
        subprocess.run([sys.executable, "-B", str(VERIFIER), "--movie", str(movie), "--out", str(archive),
                        "--start", str(FIRST), "--end", str(LAST)], check=True, cwd=ROOT, stdout=sys.stderr,
                       env=dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy"))
    pinned, sha = carry.pin_samples(movie, archive)
    assert pinned == tape
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, saved)
    assert carry.digest(saved) == carry.digest(movie)
    before, after = carry.fm2.read_movie(MOVIE)[3], carry.fm2.read_movie(saved)[3]
    assert len(before) == len(after) and before[:FIRST] == after[:FIRST] and before[LAST:] == after[LAST:]
    assert all(a[0::2] == b[0::2] for a, b in zip(before, after))
    return dict(movie=str(saved.relative_to(ROOT)), movie_sha256=carry.digest(saved), fceux_trace_sha256=sha,
                matching_rows=len(pinned), brick=position(BRICK_END, pinned[BRICK_END]),
                observation=trace_result(name, pinned))


def report(play, screen, pin_case):
    original, control = controls()
    direct_rows, direct_plans, direct_receipt = direct(original, play)
    brake_rows, rehop_rows, brake_receipt, rehop_receipt, roots, footing_count = brake_and_rehop(
        original, direct_rows, direct_plans, play)
    phase_rows, phase_receipt = phase(original, direct_plans, brake_rows, play)
    batches = (("direct", direct_rows, direct_receipt), ("brake", brake_rows, brake_receipt),
               ("rehop", rehop_rows, rehop_receipt), ("phase", phase_rows, phase_receipt))
    observations = [trace_result(name, tape) | {"batch": run}
                    for run, tapes, _ in batches for name, tape in tapes.items()]
    receipts = [{k: v for k, v in receipt.items() if k != "candidates"} for _, _, receipt in batches]
    bounds = model(original, batches) if screen else None
    proof = next((run_pin(pin_case, receipt, tapes[pin_case], play)
                  for _, tapes, receipt in batches if pin_case in tapes), None)
    assert pin_case is None or proof
    summary = {}
    for run, tapes, _ in batches:
        checked = [o for o in observations if o["batch"] == run]
        safe_score = lambda o: (o["last_safe"]["x16"], -o["last_safe"]["frame"], o["case"])
        best = max((o for o in checked if o["last_safe"]), key=safe_score, default=None)
        summary[run] = dict(extra_brick=sum(BRICK_END in o["brick"] for o in checked),
                            pace=sum(cap_through(tape, DESCENT) for tape in tapes.values()),
                            first_stop_frames=sorted(Counter(o["first_contact"]["frame"]
                                                             for o in checked if o["first_contact"]).items()),
                            widest_gap=max(o["max_gap"] for o in checked),
                            pace_eligible_wider=sum(bool(o["useful_wider"]) for o in checked),
                            best_shallow=best)
    return dict(control=control, batches=receipts, chosen_brick_origins=roots, distinct_brick_origins=footing_count,
                model=bounds, pinned=proof, batch_results=summary, rows=observations)


def write_rows(rows):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("batch", "case", "tall_support", "last_brick_support", "x16_on_7146", "y_on_7146",
                     "camera_on_7146", "raw_on_7146", "first_stop", "last_safe_x16", "last_safe_frame",
                     "max_gap", "source_plant"))
    for row in rows:
        s, c, o = row["descent"], row["first_contact"] or {}, row["last_safe"] or {}
        writer.writerow((row["batch"], row["case"], " ".join(map(str, row["tall"])),
                         " ".join(map(str, row["brick"])), s["x16"], s["y"], s["camera"], s["speed"],
                         c.get("frame"), o.get("x16"), o.get("frame"), row["max_gap"], row["source_plant"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--screen", action="store_true")
    parser.add_argument("--pin")
    parser.add_argument("--csv", action="store_true", help="Write the individual tape results.")
    args = parser.parse_args()
    result = report(args.play, args.screen, args.pin)
    rows = result.pop("rows")
    if args.csv:
        write_rows(rows)
    else:
        print(json.dumps(result, indent=2))
