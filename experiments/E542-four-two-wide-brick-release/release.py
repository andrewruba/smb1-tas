#!/usr/bin/env python3
"""Check short and adjacent wide-vine jumps with stock NES controller movies."""

import argparse
import csv
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E542"
E540 = HERE.parent / "E540-four-two-wide-shore-vine-carry"
MOVIE = E540 / "candidates/wide-vine-source.fm2"
ARCHIVE = OUT.parent / "E540/fceux-wide-source"
VERIFIER = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
FIRST, LAST = 7087, 7146
HOLD_TIMES = (*range(1, 14), *range(27, 39))
A, CAP = 128, 40

sys.path.insert(0, str(HERE.parent / "E320-four-two-fast-release-source"))
from carry import batch, camera, digest, fm2, job_for, live, load, pin_samples, pose, route, x16
import carry

sys.path.insert(0, str(HERE.parent / "E222-four-two-post-bridge-stop"))
from audit import GAME_SOURCE, tile


def controls():
    pinned, trace_sha256 = pin_samples(MOVIE, ARCHIVE)
    proof = load(E540 / "evidence.json")["far"]["pinned"]
    assert (digest(MOVIE), trace_sha256) == (proof["movie_sha256"], proof["trace_sha256"])
    source = ROOT / "external/smb1-disassembly/src"
    assert all(digest(source / name) == expected for name, expected in GAME_SOURCE.items())
    rows = {f: pinned[f] for f in range(FIRST, LAST + 1)}
    for frame, expected in [(7087, (18833, 128, 0)), (7139, (20913, 112, 0)),
                            (7140, (20953, 112, 2)), (LAST, (21193, 120, 2))]:
        ram = rows[frame]
        assert (x16(ram), ram[0xce], ram[0x1d]) == expected
    assert tile(rows[7139], 1296, 144) and not tile(rows[7139], 1312, 144)
    return rows, dict(movie_sha256=digest(MOVIE), trace_sha256=trace_sha256,
                      game_source=GAME_SOURCE, last_brick=observe(7139, rows[7139]),
                      release=observe(7140, rows[7140]), end=observe(LAST, rows[LAST]))


def run_batch(name, plans, original, limit, play):
    carry.OUT = OUT
    job = job_for(MOVIE, FIRST, LAST, plans, ((FIRST, LAST),))
    assert job["limits"]["max_emulated_frames"] <= limit
    rows, receipt = batch(name, MOVIE, job, play)
    assert rows.pop("baseline") == original
    return rows, receipt


def full_pace(rows, end=LAST):
    return all(live(rows[f]) and rows[f][0x57] == CAP and x16(rows[f]) == x16(rows[FIRST]) + 40*(f-FIRST)
               for f in range(FIRST, end + 1))


def grounded(ram, y):
    return live(ram) and (ram[0x1d], ram[0xce], ram[0x9f], ram[0x433]) == (0, y, 0, 0)


def source_plant(ram):
    return any(ram[0x0f+i] and ram[0x16+i] == 13 and (ram[0x6e+i]*256 + ram[0x87+i]) == 1352 for i in range(6))


def observe(f, ram):
    return dict(pose(f, ram), x16=x16(ram), y_fraction=ram[0x433],
                y_carry=ram[0x416], y_force=ram[0x709], down_force=ram[0x70a],
                right_brick=tile(ram, 1296, 144), past_brick=tile(ram, 1312, 144),
                source_plant=source_plant(ram))


def grounded_rows(rows, height, x_min, x_max):
    return tuple(f for f, ram in rows.items() if x_min*16 <= x16(ram) < x_max*16 and grounded(ram, height))


def shape(ram):
    return (ram[0xce], ram[0x1d], ram[0x9f], ram[0x433], ram[0x709], ram[0x70a])


def movement_key(ram):
    return (*shape(ram), x16(ram), camera(ram))


def tall_rows(rows):
    feet = grounded_rows(rows, 64, 1230, 1280)
    for f in feet:
        ram = rows[f]
        x = x16(ram)//16
        assert any(tile(ram, (x+offset)//16*16, 96) for offset in (3, 12))
    return feet


def scheduled(name, run, rows):
    tall = tall_rows(rows)
    brick = grounded_rows(rows, 112, 1268, 1312)
    return dict(batch=run, case=name, pace=full_pace(rows), tall=tall, last_brick=brick,
                end=observe(LAST, rows[LAST]))


def direct(original, play):
    plans = {f"j{f}-a{held}": ((f, held),) for f, held in product((7088, 7089), HOLD_TIMES)}
    rows, receipt = run_batch("direct", [(name, route(FIRST, LAST, jumps)) for name, jumps in plans.items()],
                              original, 10500, play)
    assert rows["j7088-a30"] == original
    for name, tape in rows.items():
        ((launch, held),) = plans[name]
        assert grounded(tape[launch-1], 128) and not tape[launch-1][0x0d] & A
        assert tape[launch][0x1d] == 1 and tape[launch][0x0d] & A
    return plans, rows, receipt


def tall_rehop(original, plans, direct_rows, play):
    origins = {}
    for name, rows in direct_rows.items():
        (first, held), = plans[name]
        for f in tall_rows(rows):
            if f >= first+held and full_pace(rows, f) and not rows[f][0x0d] & A:
                origins.setdefault((f, movement_key(rows[f]), rows[f][0x416]), name)
    roots = sorted((f, root, name) for (f, root, _), name in origins.items())[:4]
    if not roots:
        return {}, dict(trials=0), []
    jumps, inherited = {}, {}
    for i, (first, _, name) in enumerate(roots):
        tape = direct_rows[name]
        dates = [f for f in range(first+1, LAST-8)
                 if grounded(tape[f-1], 64) and not tape[f-1][0x0d] & A][:2]
        for f, held in product(dates, range(1, 9)):
            label = f"root{i+1}-{name}-to{f}-a{held}"
            jumps[label] = plans[name] + ((f, held),)
            inherited[label] = name
    rows, receipt = run_batch("rehop", [(name, route(FIRST, LAST, plan)) for name, plan in jumps.items()],
                              original, 11000, play)
    for name, tape in rows.items():
        first = jumps[name][-1][0]
        assert all(tape[f] == direct_rows[inherited[name]][f] for f in range(FIRST, first))
        assert tape[first][0x1d] == 1 and tape[first][0x0d] & A
    return rows, receipt, [dict(case=name, foot=observe(f, direct_rows[name][f])) for f, _, name in roots]


def brake(original, play):
    plans = [(name, route(FIRST, LAST, ((7088, 30),), ((7140, 7140, mask),)))
             for name, mask in (("left-7140", carry.BRAKE), ("both-7140", carry.BOTH))]
    rows, receipt = run_batch("brick-step", plans, original, 7400, play)
    assert all(tape[f] == original[f] for tape in rows.values() for f in range(FIRST, 7140))
    return rows, receipt


def running_brake(original, play):
    plans = [(f"left-{held}-ending-7140", route(FIRST, LAST, ((7088, 30),),
                                              ((7141-held, 7140, carry.BRAKE),)))
             for held in range(2, 6)]
    rows, receipt = run_batch("brick-run-brake", plans, original, 7500, play)
    return rows, receipt


def pin(name, run, tape, receipt, play):
    candidate = OUT / run / "candidates" / f"{name}.fm2"
    saved = HERE / "candidates" / f"{name}.fm2"
    expected = receipt["candidates"][candidate.name]
    assert digest(candidate) == expected
    if play:
        saved.parent.mkdir(exist_ok=True)
        if not saved.exists():
            shutil.copyfile(candidate, saved)
    assert digest(saved) == expected
    before, after = fm2.read_movie(MOVIE)[3], fm2.read_movie(saved)[3]
    assert len(before) == len(after)
    assert before[:FIRST] == after[:FIRST] and before[LAST:] == after[LAST:]
    assert all(old[0::2] == new[0::2] for old, new in zip(before, after))
    archive = OUT / f"fceux-{name}"
    if play and not archive.exists():
        subprocess.run([sys.executable, "-B", str(VERIFIER), "--movie", str(candidate), "--out", str(archive),
                        "--start", str(FIRST), "--end", str(LAST)], cwd=ROOT, check=True, stdout=sys.stderr,
                       env=dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy"))
    verified, trace_sha = pin_samples(saved, archive)
    assert verified == tape
    return dict(movie=str(saved.relative_to(ROOT)), movie_sha256=expected, fceux_trace_sha256=trace_sha,
                matching_rows=len(tape), source=observe(LAST, verified[LAST]))


def report(play, native_only):
    original, control = controls()
    plans, direct_rows, direct_receipt = direct(original, play)
    rehop_rows, rehop_receipt, tall_roots = tall_rehop(original, plans, direct_rows, play)
    brake_rows, brake_receipt = brake(original, play)
    assert not grounded(brake_rows["left-7140"][7140], 112)
    assert grounded(brake_rows["both-7140"][7140], 112)
    running_brake_rows, running_brake_receipt = running_brake(original, play)
    batches = (("direct", direct_rows, direct_receipt), ("rehop", rehop_rows, rehop_receipt),
               ("brick-step", brake_rows, brake_receipt),
               ("brick-run-brake", running_brake_rows, running_brake_receipt))
    rows, receipts, new_shapes = [], [], {}
    for run, tapes, receipt in batches:
        receipts.append(dict({k: v for k, v in receipt.items() if k != "candidates"},
                             batch=run, full_pace=sum(full_pace(tape) for tape in tapes.values())))
        for name, tape in tapes.items():
            observation = scheduled(name, run, tape)
            rows.append(observation)
            end = tape[LAST]
            if (observation["pace"] and camera(end) <= camera(original[LAST]) and
                    not any(source_plant(ram) for ram in tape.values()) and shape(end) != shape(original[LAST])):
                new_shapes.setdefault(movement_key(end), (name, run, tape, receipt))

    # Take the nearest new shape on either side of the source roof.
    leading = []
    for below_roof in (False, True):
        group = [item for item in new_shapes.values() if (item[2][LAST][0xce] > 128) == below_roof]
        if group:
            leading.append(min(group, key=lambda item: (abs(item[2][LAST][0xce] - 128), item[0])))
    brick = [(name, tape) for name, tape in running_brake_rows.items()
             if grounded(tape[7140], 112) and tape[LAST][0x57] == CAP
             and x16(original[LAST]) - x16(tape[LAST]) <= 16]
    if brick:
        name, tape = max(brick, key=lambda item: x16(item[1][LAST]))
        leading.append((name, "brick-run-brake", tape, running_brake_receipt))
    pinned = [pin(*item, play) for item in leading] if not native_only else []
    steps = {name: [observe(f, tape[f]) for f in (7140, 7141, LAST)]
             for name, tape in (brake_rows | running_brake_rows).items()}
    representatives = [dict(case=name, batch=run, end=observe(LAST, tape[LAST]))
                       for name, run, tape, _ in new_shapes.values()]
    return dict(control=control, batches=receipts, tall_roots=tall_roots,
                full_pace_distinct_changed_shapes=len(new_shapes), leading=[item[0] for item in leading],
                approach_representatives=representatives,
                pinned=pinned, final_brick_steps=steps, rows=rows)


def write_rows(rows):
    movement = ("x16", "y", "camera", "speed", "state", "y_speed", "y_fraction", "y_carry", "y_force",
                "down_force", "source_plant")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("batch", "case", "full_pace", "tall_frames", "brick_frames", *movement))
    for row in rows:
        writer.writerow((row["batch"], row["case"], row["pace"], " ".join(map(str, row["tall"])),
                         " ".join(map(str, row["last_brick"])), *(row["end"][key] for key in movement)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true", help="Run bounded native movies and selected FCEUX replays.")
    parser.add_argument("--native-only", action="store_true", help="Screen without the selected original-start replays.")
    parser.add_argument("--csv", action="store_true", help="Write the bounded trial rows instead of the JSON summary.")
    args = parser.parse_args()
    summary = report(args.play, args.native_only)
    rows = summary.pop("rows")
    if args.csv:
        write_rows(rows)
    else:
        print(json.dumps(summary, indent=2))
