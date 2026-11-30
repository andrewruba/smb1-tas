#!/usr/bin/env python3
"""Replay running near-pipe departures in stock NES 4-2."""

import argparse
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E511"
E481 = HERE.parent / "E481-four-two-early-stack-source"
E485 = HERE.parent / "E485-four-two-near-pipe-direct-rehop"
E500 = HERE.parent / "E500-four-two-before-second-strip-reset"
END, DEADLINE = 7120, 7160
FINAL = 7163
TAP = {"run": (0, "R.....B."), "coast1": (1, "......B."),
       "coast3": (3, "......B."), "left1": (1, ".L....B.")}

spec = spec_from_file_location("e511_restart", HERE.parent / "E501-four-two-last-brick-restart/restart.py")
restart = module_from_spec(spec)
spec.loader.exec_module(restart)
audit, carry = restart.audit, restart.carry
carry.OUT = OUT


def controls(e481):
    if e481:
        proof = carry.load(E481 / "evidence.json")["pin"]
        movie = E481 / "candidates/stacked-shore-cap.fm2"
        frames, trace = carry.pin_samples(movie, LOCAL / "E481" / ("pin-" + proof["label"]))
        assert carry.digest(movie) == proof["movie_sha256"] and trace == proof["trace_sha256"]
        start, gap = 7055, 131
    else:
        proof = carry.load(E500 / "source-evidence.json")["pinned"]
        movie = E500 / proof["movie"]
        frames, trace = carry.pin_samples(movie, LOCAL / "E500/fceux-wide-source")
        assert carry.digest(movie) == proof["movie_sha256"] and trace == proof["trace_sha256"]
        start, gap = 7052, 123
    assert all(carry.x16(frames[f]) == carry.x16(frames[start]) + 40 * (f-start)
               and carry.x16(frames[f]) // 16 - carry.camera(frames[f]) == gap
               and not frames[f][0x785] and not frames[f][0x3A1] and not frames[f][0x723]
               for f in range(start, DEADLINE + 1))
    terrain = {f"{x},{y}": audit.tile(frames[f], x, y) for f, x, y in (
        (7080, 1152, 160), (7080, 1168, 160), (7097, 1216, 144), (7112, 1248, 96), (7112, 1264, 96)
    )}
    assert all(terrain.values())
    return start, gap, movie, frames, dict(movie_sha256=proof["movie_sha256"], trace_sha256=trace, terrain=terrain)


def restitution(start, frames):
    bound = [(carry.x16(frames[f]) + 16 + restart.generous_recovery(DEADLINE-f, 255), f)
             for f in range(start + 1, 7119)]
    maximum, date = max(bound, key=lambda r: (r[0], -r[1]))
    assert maximum < 1348*16
    return dict(dates=len(bound), best_date=date, best_x16=maximum, short_x16=1348*16-maximum)


def native(name, movie, start, finish, cases, control, windows, limit):
    job = carry.job_for(movie, start, finish, cases, windows)
    assert len(job["trials"]) <= limit
    data, receipt = carry.batch(name, movie, job, True)
    assert data.pop("baseline") == {f: control[f] for a, b in windows for f in range(a, b+1)}
    receipt.pop("candidates")
    return data, receipt


def old_near(control):
    archive = LOCAL / "E485/near"
    run = carry.load(archive / "run.json")
    earlier = carry.load(E485 / "evidence.json")["near"]["receipt"]
    assert carry.digest(archive / "trace.csv") == earlier["trace_sha256"]
    assert run["status"] == "complete"
    data = {}
    for name, f, ram in carry.observed(archive):
        data.setdefault(name, {})[f] = ram
    assert all(control[f] == ram for f, ram in data.pop("baseline").items())
    assert len(data) == earlier["trials"]
    return data, earlier


def new_near(name, movie, start, frames):
    cases = ((f"near-{f}-a{hold}", carry.route(start, 7090, ((f, hold),)))
             for f, hold in product(range(7053, 7057), range(9, 23)))
    return native(name, movie, start, 7090, cases, frames, ((start, 7090),), 56)


def preserve_cap(ram, control):
    return carry.live(ram) and ram[0x57] == 40 and carry.x16(ram) == carry.x16(control)


def picks(data, control):
    found = [(f, trial, ram) for trial, frames in data.items() for f, ram in frames.items()
             if (preserve_cap(ram, control[f]) and ram[0xCE] == 128 and ram[0x1D] == 0 and not ram[0x6FC] & 0x80
                 and 1137*16 <= carry.x16(ram) < 1181*16)]
    select = {}
    for f, trial, ram in sorted(found, key=lambda t: (-t[0], t[1])):
        select.setdefault(f, (f, trial, ram))
    return list(select.values())[:3], len(found)


def edge_cases(start, choices):
    for f, name, _ in choices:
        _, initial_date, initial_hold = name.split("-")
        near = (int(initial_date), int(initial_hold[1:]))
        for held, (label, (length, mask)) in product(range(7, 17), TAP.items()):
            edits = ((f+1, f+length, mask),) if length else ()
            yield f"{name}-second-{f+1}-a{held}-{label}", carry.route(start, END, (near, (f+1, held)), edits)


def inspect(data, control, gap):
    counts = Counter()
    roof, brushes, leads = [], [], []
    for name, rows in data.items():
        previous = None
        for f, ram in rows.items():
            if preserve_cap(ram, control[f]):
                separation = carry.x16(ram) // 16 - carry.camera(ram)
                if separation > gap:
                    leads.append((f, name, ram))
                if previous is not None:
                    counts["capped_steps"] += 1
                    scroll = carry.camera(ram) - carry.camera(previous)
                    move = carry.x16(ram) // 16 - carry.x16(previous) // 16
                    if scroll == move:
                        counts["full_scroll_steps"] += 1
                    if ram[0x490] != 255 and not ram[0x785]:
                        brushes.append((f, name, ram))
                if ram[0xCE] == 64 and ram[0x1D] == 0 and 1236*16 <= carry.x16(ram) < 1276*16:
                    roof.append((f, name, ram))
            if carry.live(ram) and ram[0x785] == 16 and ram[0x57] == 0 and previous and not previous[0x785]:
                counts["first_real_resets"] += 1
            previous = ram
    def point(row):
        f, n, r = row
        return carry.pose(f, r) | dict(trial=n)
    return dict(counts=dict(counts), camera_gains=[point(item) for item in leads],
                cap_brushes=len(brushes), first_brush=point(min(brushes)) if brushes else None,
                raw40_tall_supports=len(roof), earliest_tall=point(min(roof)) if roof else None)


def run(e481):
    start, gap, movie, control, proof = controls(e481)
    label = "stacked" if e481 else "wider"
    flows, first = old_near(control) if e481 else new_near("wider-near", movie, start, control)
    choices, found = picks(flows, control)
    landing = [carry.pose(f, ram) | dict(trial=name) for f, name, ram in choices]
    if choices:
        edge, second = native(label + "-edge", movie, start, END, edge_cases(start, choices), control,
                              ((start, END),), 120)
        for f, name, state in choices:
            for n, rows in edge.items():
                if n.startswith(f"{name}-second-{f+1}-"):
                    assert rows[f] == state
        report = inspect(edge, control, gap)
    else:
        report, second = None, None
    return dict(control=proof, stop_bound=restitution(start, control), support_rows=found,
                first=first, edge=second, picks=landing, result=report)


def tall_rehop():
    start, gap, movie, control, _ = controls(False)
    archive = OUT / "wider-edge"
    proof = carry.load(archive / "run.json")
    assert proof["status"] == "complete" and carry.digest(archive / "trace.csv") == proof["outputs_sha256"]["trace.csv"]
    supports = {}
    for name, f, ram in carry.observed(archive):
        if (name != "baseline" and 7106 <= f <= 7110 and preserve_cap(ram, control[f])
                and (ram[0xCE], ram[0x1D]) == (64, 0) and not ram[0x6FC] & 128):
            supports.setdefault(f, (name, ram))
    choices = sorted(supports)[:4]
    windows = ((start, start), (7104, 7123), (7139, FINAL))
    cases, plans = [], {}
    for f in choices:
        trial, _ = supports[f]
        prefix = archive / "candidates" / (trial + ".fm2")
        assert carry.digest(prefix) == proof["candidate_sha256"][prefix.name]
        pads = [line.split("|")[2] for line in prefix.read_text().splitlines() if line.startswith("|")]
        for hold in (1, 2, 3, 4, 6, 8):
            name = f"roof-{f+1}-a{hold}"
            cases.append((name, tuple(pads[start:f]) + carry.route(f, FINAL, ((f+1, hold),))))
            plans[name] = f
    data, receipt = native("rehop", movie, start, FINAL, cases, control, windows, 24)
    assert receipt["advances"] <= 10_000
    for name, rows in data.items():
        assert rows[plans[name]] == supports[plans[name]][1]
    safe_rows = [(carry.x16(ram), f, name, ram) for name, rows in data.items() for f, ram in rows.items()
                 if f <= DEADLINE and carry.live(ram) and carry.camera(ram) <= 1216 and ram[0x750:0x752] == b"\x2f\x00"]
    assert not any(x >= 1348*16 and (ram[0xCE], ram[0x1D]) == (128, 0) for x, _, _, ram in safe_rows)
    cap = [name for name, rows in data.items() if preserve_cap(rows[7147], control[7147])]
    best = max(safe_rows, key=lambda r: (r[0], -r[1], r[2]))
    good = [name for name in cap if (data[name][7147][0xCE], data[name][7147][0x1D]) == (128, 0)]
    selected = min(good or cap, key=lambda name: (plans[name], name), default=None)
    selected = selected or best[2]
    report = dict(receipt=receipt, through_cap=len(cap), shallow_cap=len(good), selected=selected,
                  best_safe=carry.pose(best[1], best[3]) | {"trial": best[2]},
                  roots=[carry.pose(f, supports[f][1]) | {"trial": supports[f][0]} for f in choices])
    return data[selected], report


def pin(selected, native):
    movie = HERE / "candidates/early-tall-rehop.fm2"
    folder = OUT / "fceux-early-tall-rehop"
    steps, sha = carry.pin_samples(movie, folder)
    expected = carry.load(OUT / "rehop/run.json")["candidate_sha256"][selected + ".fm2"]
    assert carry.digest(movie) == expected and all(steps[f] == ram for f, ram in native.items())
    start, gap, _, control, _ = controls(False)
    assert list(steps) == list(range(start, FINAL + 1))
    assert all(preserve_cap(ram, control[f]) and carry.x16(ram)//16 - carry.camera(ram) == gap
               and not restart.vine.previous.plant_slots(ram) for f, ram in steps.items())
    return dict(movie_sha256=expected, trace_sha256=sha, matching_native_samples=len(native),
                points=[carry.pose(f, steps[f]) for f in (7083, 7106, 7107, 7115, 7147, 7151, 7160)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pin", action="store_true")
    args = parser.parse_args()
    assert all(carry.digest(audit.GAME_DIR / file) == sha for file, sha in audit.GAME_SOURCE.items())
    stacked = run(True)
    wider = run(False)
    assert sum(r["advances"] for r in (stacked["edge"], wider["first"], wider["edge"]) if r) <= 45000
    native, rehop = tall_rehop()
    report = dict(stacked=stacked, wider=wider, rehop=rehop)
    if args.pin:
        report["pinned"] = pin(rehop["selected"], native)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
