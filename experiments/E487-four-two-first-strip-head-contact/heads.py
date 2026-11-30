#!/usr/bin/env python3
"""Check the stock first stacked-brick head, foot and side order."""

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
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E487"
E467 = HERE.parent / "E467-four-two-lower-stacked-contact"
sys.path.insert(0, str(E467))
import lower


carry, handoff = lower.carry, lower.handoff
FIRST, SCREEN, BRIDGE = 6896, 6948, 6982
RB, LB, BOTH, B = "R.....B.", ".L....B.", "RL....B.", "......B."


def openings():
    result = {}
    for launch, held, prep in product(range(6899, 6904), range(8, 17), (RB, LB)):
        result[f"a{held}-on-{launch}-prep{int(prep == LB)}"] = carry.route(
            FIRST, SCREEN, [(launch, held)], [(launch - 1, launch - 1, prep)])
    for launch, held, prep_length in product(range(6904, 6907), (1, 3, 5, 7), (1, 2)):
        result[f"edge-a{held}-on-{launch}-prep{prep_length}"] = carry.route(
            FIRST, SCREEN, [(launch, held)], [(launch - prep_length, launch - 1, BOTH)])
    assert len(result) == 114
    return result


def braked():
    return {
        f"run-a{held}-on-{launch}-brake{length}-{int(pad == LB)}": carry.route(
            FIRST, SCREEN, [(launch, held)], [(launch - length, launch - 1, pad)])
        for launch, held, length, pad in product(range(6904, 6907), (1, 3, 5, 7, 9), range(2, 6), (B, LB))
    }


def archived(control):
    folder = OUT.parent / "E467/opening"
    expected = carry.load(E467 / "evidence.json")["opening"]
    proof = carry.load(folder / "run.json")
    sha = carry.digest(folder / "trace.csv")
    assert proof["status"] == "complete" and proof["counters"] == expected["counters"]
    assert proof["hashes_sha256"]["movie"] == carry.digest(lower.MOVIE)
    assert sha == expected["trace_sha256"] == proof["outputs_sha256"]["trace.csv"]
    schedules = lower.plans()
    rows = {name: {} for name in ("baseline", *schedules)}
    for name, f, ram in carry.observed(folder):
        rows[name][f] = ram
    assert len(schedules) == 253
    assert all(ram.keys() == rows["baseline"].keys() for ram in rows.values())
    assert rows.pop("baseline") == {f: control[f] for f in range(FIRST, 6945)}
    assert all(carry.digest(folder / "candidates" / f"{name}.fm2") == proof["candidate_sha256"][f"{name}.fm2"]
               for name in schedules)
    return rows, schedules, sha


def replay(label, plans, end, control, budget):
    carry.OUT = OUT
    job = carry.job_for(lower.MOVIE, FIRST, end, plans.items(), ((FIRST, end),))
    assert job["limits"]["max_emulated_frames"] <= budget
    data, receipt = carry.batch(label, lower.MOVIE, job, True)
    unchanged = data.pop("baseline")
    assert unchanged == {f: control[f] for f in range(FIRST, end + 1)}
    assert receipt["advances"] <= budget
    return data, receipt


def upper_head(before, after):
    if before[0x784] == 16 or after[0x784] != 16:
        return None
    if not (62 <= after[0xCE] <= 77 and after[0x9F] == 0):
        return None
    old, new = handoff.terrain(before), handoff.terrain(after)
    cols = [x for x in (800, 816) if (old[x, 80], new[x, 80]) == (0xc0, 0x23)]
    return cols[0] if len(cols) == 1 else None


def report(rows):
    head = next(((f, col) for f in range(FIRST + 1, max(rows) + 1)
                 if (col := upper_head(rows[f - 1], rows[f])) is not None), None)
    west = [carry.pose(f, ram) for f, ram in rows.items()
            if carry.live(ram) and ram[0x785] == 16 and ram[0x57] == 0
            and ram[0x490] == 254 and 783 * 16 <= carry.x16(ram) <= 831 * 16]
    last = next((carry.pose(f, ram) for f, ram in rows.items() if west and f > west[0]["frame"]
                 and carry.live(ram) and ram[0x785] == 1 and carry.x16(ram) < 832 * 16), None)
    floor = next((carry.pose(f, ram) for f, ram in rows.items() if carry.live(ram) and ram[0x1D] == 0
                  and ram[0xCE] == 112 and 788 * 16 <= carry.x16(ram) < 832 * 16), None)
    head_point = (carry.pose(head[0], rows[head[0]]) | {"column": head[1]}) if head else None
    return dict(head=head_point, first_west=west[0] if west else None, last_hold=last, floor=floor,
                bridge=carry.pose(BRIDGE, rows[BRIDGE]) if BRIDGE in rows else None)


def candidates(variants, new, old):
    roots = {}
    for name, case in variants.items():
        head, foot, floor = (case[key] for key in ("head", "first_west", "floor"))
        if not head or not (foot and foot["frame"] >= head["frame"] or floor and floor["frame"] < 6934):
            continue
        f = head["frame"]
        key = (f, head["x"], head["y"], head["camera"], head["speed"], head["force"], head["collision"])
        roots.setdefault(key, name)

    def rank(name):
        r = variants[name]
        foot, head, floor = (r[key] for key in ("first_west", "head", "floor"))
        return (bool(foot and foot["frame"] >= head["frame"]),
                -(floor["frame"] if floor else 6949), head["x"], -head["frame"])

    selected = sorted(roots.values(), key=rank, reverse=True)[:2]
    changed = {}
    for name, direction, delay, coast in product(selected, (LB, BOTH), (1, 2, 4), (1, 2)):
        head = variants[name]["head"]["frame"]
        if name in new:
            inherited = new[name]
        else:
            inherited = tuple(old[name][f] for f in range(FIRST + 1, 6945))
        pads = list(inherited[:head - FIRST]) + [RB] * (BRIDGE - head)
        pads[head + delay - FIRST - 1] = direction
        for f in range(head + delay + 1, head + delay + 1 + coast):
            pads[f - FIRST - 1] = B
        changed[f"{name}-l{int(direction == LB)}-d{delay}-b{coast}"] = tuple(pads)
    return selected, changed


def pin(name, rows, receipt, retained_name):
    path = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
    sha = carry.digest(path)
    assert sha == receipt["candidates"][path.name]
    observer = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
    for qt in ("minimal", "offscreen"):
        target = OUT / f"fceux-{name}-{qt}"
        validation = target / "validation.json"
        if not target.exists():
            env = dict(os.environ, QT_QPA_PLATFORM=qt, QT_STYLE_OVERRIDE="Fusion", SDL_VIDEODRIVER="dummy")
            subprocess.run([sys.executable, "-B", str(observer), "--movie", str(path), "--out", str(target),
                            "--start", str(FIRST), "--end", str(max(rows))], cwd=ROOT, check=False, env=env,
                           stdout=sys.stderr)
        if validation.exists() and carry.load(validation)["status"] == "complete":
            break
    else:
        raise RuntimeError(f"No completed FCEUX replay for {name}")
    actual, trace = carry.pin_samples(path, target)
    assert actual == rows
    retained = HERE / "candidates" / retained_name
    retained.parent.mkdir(exist_ok=True)
    shutil.copyfile(path, retained)
    proof = dict(movie=retained.relative_to(HERE).as_posix(), movie_sha256=sha, trace_sha256=trace, matches=len(actual))
    if retained_name == "simultaneous-head-and-side.fm2":
        frame = report(rows)["head"]["frame"]
        with (target / "hooks.csv").open(newline="") as stream:
            side = [(int(row["frame"]), row["site"], int(row["cpu_a"])) for row in csv.DictReader(stream)
                    if frame <= int(row["frame"]) <= frame + 1 and row["site"] in ("side_check", "impede")]
        assert side == [(f, site, 0x23) for f in (frame, frame + 1) for site in ("side_check", "impede")]
        proof["side_hooks"] = side
    return proof


def compact(cases):
    heads = {name: r for name, r in cases.items() if r["head"]}
    groups = Counter((r["head"]["frame"], r["head"]["y"], r["head"]["camera"]) for r in heads.values())
    floors = [r["floor"]["frame"] for r in heads.values() if r["floor"]]
    return dict(cases=len(cases), heads=len(heads), head_groups={f"{f}/{y}/{c}": n for (f, y, c), n in sorted(groups.items())},
                first_floor=min(floors, default=None),
                same_update_stop=sum(r["first_west"] and r["first_west"]["frame"] == r["head"]["frame"] or False
                                     for r in heads.values()),
                post_head_stop=sum(r["first_west"] and r["first_west"]["frame"] >= r["head"]["frame"] or False
                                   for r in heads.values()))


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    control, auth = lower.controls()
    old, old_inputs, archived_sha = archived(control)
    new_inputs = openings()
    new, initial_receipt = replay("opening", new_inputs, SCREEN, control, 13_000)
    prior = {name: report(rows) for name, rows in old.items()}
    attempts = {name: report(rows) for name, rows in new.items()}
    additional, delayed_receipt, delayed_ground, braked_rows = {}, None, {}, {}
    if not any(row["head"] for row in attempts.values()):
        delayed = braked()
        assert len(delayed) <= 120
        braked_rows, delayed_receipt = replay("braked-running", delayed, SCREEN, control, 13_500)
        additional = {name: report(tape) for name, tape in braked_rows.items()}
        new_inputs.update(delayed)
        for f in range(6904, 6907):
            actual = [tape[f - 1] for name, tape in braked_rows.items() if f"on-{f}-" in name
                      and tape[f - 1][0x1D] == 0 and tape[f - 1][0x700] >= 25 and tape[f][0x9F] >= 128]
            if actual:
                choices = [carry.pose(f - 1, ram) for ram in actual]
                delayed_ground[f] = dict(live_running_jumps=len(choices), farthest=max(choices, key=lambda row: row["x"]))
    all_attempts = prior | attempts | additional
    selected, plans = candidates(all_attempts, new_inputs, old_inputs)
    carry_rows, receipt = replay("recover", plans, BRIDGE, control, 9_200) if plans else ({}, None)
    follow = {name: report(rows) for name, rows in carry_rows.items()}
    best = max((name for name in follow if carry.live(carry_rows[name][BRIDGE])),
               key=lambda name: (follow[name]["bridge"]["separation"], follow[name]["bridge"]["x"]), default=None)
    lead = follow[best]["bridge"] if best else None
    proof = pin(best, carry_rows[best], receipt, "first-strip-head-carry.fm2") if (
        lead and lead["speed"] == 40 and lead["separation"] >= 131) else None
    witness = next((name for name in selected if all_attempts[name]["head"]["timer"] == 16), None)
    witness_proof, window = None, None
    if witness and witness in braked_rows:
        witness_rows = braked_rows[witness]
        witness_proof = pin(witness, witness_rows, delayed_receipt, "simultaneous-head-and-side.fm2")
        head_frame = additional[witness]["head"]["frame"]
        window = [carry.pose(f, witness_rows[f]) for f in range(head_frame - 1, head_frame + 3)]
    initial_receipt.pop("candidates")
    if delayed_receipt:
        delayed_receipt.pop("candidates")
    if receipt:
        receipt.pop("candidates")
    return dict(control=auth, archived_trace_sha256=archived_sha, prior=compact(prior), tested=compact(attempts),
                initial=initial_receipt, delayed=compact(additional), delayed_receipt=delayed_receipt,
                delayed_ground=delayed_ground, selected={name: all_attempts[name] for name in selected},
                continuation=receipt, best_name=best, best=lead, pin=proof, witnessed_head=window,
                witnessed_head_pin=witness_proof)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
