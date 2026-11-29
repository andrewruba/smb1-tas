#!/usr/bin/env python3
"""Test the earlier X352 brick contact in stock NES World 4-2."""

import argparse
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
sys.path.insert(0, str(ROOT / "experiments/E320-four-two-fast-release-source"))
import carry as harness


harness.OUT = OUT = LOCAL / "E324"
REMAKE = ROOT / "experiments/E311-four-two-native-remake-start/candidates/remake-from-r000.fm2"
DONOR = LOCAL / "E321/playaround.fm2"
GAP_START, GAP_END, WALL_END, SOURCE_PACE = 6707, 6733, 6753, 6843
RIGHT, NEUTRAL, BOTH = harness.RIGHT, "........", harness.BOTH
LEFT, B = ".L......", harness.NEUTRAL


def controls():
    control, remake_trace = harness.pin_samples(REMAKE, LOCAL / "E311/fceux-transfer-001")
    donor, donor_trace = harness.pin_samples(DONOR, LOCAL / "E321/playaround-001")
    assert (harness.x16(control[GAP_START]), control[GAP_START][0xCE], control[GAP_START][0x57]) == (4409, 176, 40)
    assert (harness.x16(donor[6737]), donor[6737][0xCE], harness.camera(donor[6737])) == (5487, 166, 231)
    assert (harness.x16(donor[6760]), donor[6760][0xCE], harness.camera(donor[6760])) == (5650, 144, 231)
    assert harness.pose(6780, donor[6780])["separation"] == 129
    at = (6737, 6747, 6753, 6754, 6760, 6780)
    return control, dict(remake_trace=remake_trace, donor_trace=donor_trace,
                         donor={f: harness.pose(f, donor[f]) for f in at})


def grounded(ram, height):
    return harness.live(ram) and ram[0x1D] == 0 and ram[0xCE] == height


def gap(control, play):
    schedules = [(f"gap-{start}-{held}", harness.route(GAP_START, GAP_END, [(start, held)]))
                 for start, held in product(range(6708, 6713), range(1, 6))]
    job = harness.job_for(REMAKE, GAP_START, GAP_END, schedules, ((GAP_START, GAP_END),))
    data, receipt = harness.batch("gap-001", REMAKE, job, play)
    assert all(control[f] == b for f, b in data["baseline"].items())
    roots = {}
    for name, samples in data.items():
        for frame, ram in samples.items():
            if frame < 6727 or not grounded(ram, 176) or harness.x16(ram) < 324*16 or ram[0x57] != 40:
                continue
            p = harness.pose(frame, ram)
            key = (frame, p["x"], p["camera"], p["force"], p["facing"])
            roots.setdefault(key, (name, p))
    selected = [harness.keep_movie(receipt, name, p) for _, (name, p) in sorted(roots.items())[:6]]
    assert receipt["advances"] <= 10000
    return dict(trials=receipt["trials"], advances=receipt["advances"], trace_sha256=receipt["trace_sha256"],
                distinct=len(roots), selected=selected)


def wall_schedules(branch):
    for start, held, approach, turn_offset in product(range(branch+1, branch+4), (1, 2, 3, 4, 5, 6, 8, 10),
                                                       (RIGHT, B, NEUTRAL), range(1, 6)):
        turn = start+turn_offset
        changes = [(start+1, turn-1, approach), (turn, turn+1, LEFT), (turn+2, WALL_END, NEUTRAL)]
        name = f"wall-{start}-{held}-{(RIGHT, B, NEUTRAL).index(approach)}-{turn}"
        yield name, harness.route(branch, WALL_END, [(start, held)], changes)


def projection(frame, ram):
    raw = max(0, harness.signed(ram[0x57]))
    # Credit one pixel of progress without a reset where it beats ordinary motion.
    motion = sum(max(16, min(40, raw+2*n)) for n in range(1, SOURCE_PACE-frame+1))
    return (harness.x16(ram)+motion)/16


def east_nudge(before, after):
    return (harness.live(after) and after[0x57] == 0 and after[0x785] == 16
            and after[0x45] == 2 and harness.x16(after)-harness.x16(before) > 0)


def wall_batch(parent, index, play):
    movie = ROOT / parent["path"]
    branch = parent["frame"]
    assert harness.digest(movie) == parent["sha256"]
    job = harness.job_for(movie, branch, WALL_END, wall_schedules(branch), ((branch, WALL_END),))
    data, rec = harness.batch(f"wall-{index:02d}", movie, job, play)
    observed = harness.pose(branch, data["baseline"][branch])
    assert all(parent[k] == v for k, v in observed.items())
    nudge_count, floors, witnesses = 0, {}, []
    for name, rows in data.items():
        if name == "baseline":
            continue
        nudges = [harness.pose(f, b) for f, b in rows.items() if f > branch and east_nudge(rows[f-1], b)]
        if nudges:
            nudge_count += 1
        first = next(((f, b) for f, b in rows.items() if grounded(b, 144) and harness.x16(b) >= 344*16), None)
        if first:
            f, b = first
            pose = harness.pose(f, b) | {"optimistic_pace": projection(f, b), "nudges": nudges}
            floors.setdefault((f, b), (rec, name, pose))
        if nudges or first:
            witnesses.append((rec, name, dict(first_nudge=nudges[0] if nudges else None,
                              last_nudge=nudges[-1] if nudges else None, count=len(nudges),
                              first_floor=harness.pose(*first) if first else None)))
    stats = dict(parent=parent["path"], branch=branch, histories=rec["trials"], advances=rec["advances"],
                 trace_sha256=rec["trace_sha256"], histories_with_east_nudge=nudge_count, distinct_floors=len(floors))
    return stats, list(floors.values()), witnesses


def wall(gap_report, play):
    stats, floors, witnesses = [], [], []
    for index, parent in enumerate(gap_report["selected"], 1):
        row, found, leads = wall_batch(parent, index, play)
        stats.append(row)
        floors.extend(found)
        witnesses.extend(leads)
    assert sum(row["histories"] for row in stats) <= 2160
    assert sum(row["advances"] for row in stats) <= 115000
    floors.sort(key=lambda r: (-r[2]["optimistic_pace"], -r[2]["separation"], r[2]["frame"], r[1]))
    passing = [r for r in floors if r[2]["frame"] <= 6751 and r[2]["optimistic_pace"] >= 564.125]
    selected = {}
    for rec, name, p in passing:
        key = tuple(p[f] for f in ("frame", "x", "camera", "speed", "force", "facing", "moving"))
        selected.setdefault(key, (rec, name, p))
    witnesses.sort(key=lambda r: (r[2]["first_floor"] is None,
                   (r[2]["first_floor"] or {}).get("frame", 9999), -r[2]["count"],
                   (r[2]["first_nudge"] or {}).get("frame", 9999), r[1]))
    return dict(batches=stats, selected=[harness.keep_movie(*r) for r in list(selected.values())[:4]],
                fastest_floor=next((harness.keep_movie(*r) for r in floors), None),
                witness=harness.keep_movie(*witnesses[0]) if witnesses else None)


def carry_schedules(branch):
    for early, direction, late in product((0, 1, 2, 3), (NEUTRAL, RIGHT, BOTH), (0, 6777, 6780, 6783)):
        jumps = ([(branch+early, 1)] if early else []) + ([(late, 1)] if late else [])
        name = f"carry-{early}-{(NEUTRAL, RIGHT, BOTH).index(direction)}-{late}"
        yield name, harness.route(branch, SOURCE_PACE, jumps, [(branch+1, branch+2, direction)])


def continue_floors(wall_report, play):
    batches, outcomes = [], []
    for index, parent in enumerate(wall_report["selected"], 1):
        movie = ROOT / parent["path"]
        assert harness.digest(movie) == parent["sha256"]
        branch = parent["frame"]
        job = harness.job_for(movie, branch, SOURCE_PACE, carry_schedules(branch), ((branch, branch), (6842, 6843)))
        data, rec = harness.batch(f"carry-{index:02d}", movie, job, play)
        control = harness.pose(branch, data["baseline"][branch])
        assert all(parent[k] == v for k, v in control.items())
        for name, samples in data.items():
            if name == "baseline" or not harness.live(samples[SOURCE_PACE]):
                continue
            pose = harness.pose(SOURCE_PACE, samples[SOURCE_PACE])
            outcomes.append((rec, name, pose))
        batches.append(dict(parent=parent["path"], histories=rec["trials"], advances=rec["advances"],
                            trace_sha256=rec["trace_sha256"]))
    assert sum(b["histories"] for b in batches) <= 192 and sum(b["advances"] for b in batches) <= 50000
    outcomes.sort(key=lambda r: (r[2]["separation"] < 132, r[2]["speed"] != 40, -r[2]["x"], -r[2]["separation"]))
    passing = [r for r in outcomes if r[2]["x"] >= 564.125 and r[2]["speed"] == 40 and r[2]["separation"] >= 132]
    best = harness.keep_movie(*outcomes[0]) if outcomes else None
    return dict(batches=batches, best=best, passes=len(passing))


def pin(wall_report, carried, play):
    witness = carried["best"] if carried["passes"] else wall_report["witness"]
    if witness is None:
        return None
    source = ROOT / witness["path"]
    assert harness.digest(source) == witness["sha256"]
    samples = {f: ram for name, f, ram in harness.observed(source.parents[1]) if name == source.stem}
    start, end = min(samples), max(samples)
    kept = HERE / "candidates/earlier-wall-contact.fm2"
    folder = OUT / "fceux-contact-001"
    if play:
        kept.parent.mkdir(exist_ok=True)
        if not kept.exists():
            kept.write_bytes(source.read_bytes())
        if not folder.exists():
            worker = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
            env = os.environ | {"QT_QPA_PLATFORM": "minimal", "SDL_VIDEODRIVER": "dummy"}
            subprocess.run([sys.executable, "-B", str(worker), "--movie", str(kept), "--out", str(folder),
                            "--start", str(start), "--end", str(end)], cwd=ROOT, env=env,
                           stdout=sys.stderr, check=True)
    assert harness.digest(kept) == witness["sha256"]
    frames, trace_hash = harness.pin_samples(kept, folder)
    assert all(frames[f] == b for f, b in samples.items())
    return dict(movie=kept.name, sha256=witness["sha256"], matched=len(samples), trace_sha256=trace_hash)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("run", "report"))
    play = parser.parse_args().mode == "run"
    control, control_report = controls()
    gap_report = gap(control, play)
    wall_report = wall(gap_report, play)
    carried = continue_floors(wall_report, play)
    result = dict(control=control_report, gap=gap_report, wall=wall_report,
                  carry=carried, pinned=pin(wall_report, carried, play))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
