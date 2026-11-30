#!/usr/bin/env python3
"""Compare the upper side and lower restart from a real NES 4-2 walking foot."""

from collections import Counter
from itertools import product
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E528"
E527 = HERE.parent / "E527-four-two-one-update-walking-handoff"
LOCAL_PARENT = OUT.parent / "E527"
MOVIE = LOCAL_PARENT / "walking-edge/candidates/prep6900-right-a17.fm2"
START, END = 6930, 6982
CAMERA = 679

sys.path.insert(0, str(HERE.parent / "E512-four-two-faster-head-bump-takeoff"))
from takeoff import carry, floor, window


def controls():
    proof = carry.load(E527 / "evidence.json")["native"]["diagnostic_pin"]
    rows, trace_sha = carry.pin_samples(MOVIE, LOCAL_PARENT / "fceux-earliest-walking-foot")
    assert (carry.digest(MOVIE), trace_sha) == (proof["movie_sha256"], proof["trace_sha256"])
    for f, x, y, timer, bits in ((6930, 12760, 63, 16, 253), (6931, 12744, 65, 16, 254),
                                (6932, 12728, 69, 16, 254), (6933, 12728, 72, 15, 255)):
        row = rows[f]
        assert (carry.x16(row), row[0xce], row[0x57], carry.camera(row),
                row[0x785], row[0x490]) == (x, y, 0, CAMERA, timer, bits)
    for y in (80, 144):
        assert [floor.tile(rows[START], x, y) for x in (784, 800, 816, 832)] == [0, 0xc0, 0xc0, 0]
    return rows, dict(movie_sha256=proof["movie_sha256"], trace_sha256=trace_sha)


def plans():
    masks = dict(left=carry.BRAKE, right=carry.RIGHT, both=carry.BOTH, coast=carry.NEUTRAL)
    cases = {}
    for (first, a), (second, b), release in product(masks.items(), masks.items(), range(6933, 6938)):
        changes = [(6931, 6931, a), (6932, 6932, b)]
        if release > 6933:
            changes.append((6933, release-1, carry.NEUTRAL))
        cases[f"{first}-{second}-r{release}"] = carry.route(START, END, changes=changes)
    return cases


def batch(name, cases, control, max_moves):
    carry.OUT = OUT
    job = carry.job_for(MOVIE, START, END, cases.items(), ((START, END),))
    assert job["limits"]["max_emulated_frames"] <= max_moves
    changed, receipt = carry.batch(name, MOVIE, job, True)
    baseline = changed.pop("baseline")
    assert all(row == control[f] for f, row in baseline.items() if f in control)
    return changed, baseline, receipt


def lower_foot(rows):
    return next(((f, row) for f, row in rows.items()
                 if f >= 6939 and carry.live(row) and (row[0xce], row[0x1d]) == (112, 0)), None)


def last_hold(rows):
    return next(((f, row) for f, row in reversed(rows.items())
                 if carry.live(row) and carry.camera(row) == CAMERA and row[0x785]), None)


def skipped(rows, f):
    row = rows[f]
    return row[0x490] == 254 and carry.signed(row[0x57]) < 0


def assess(changed, baseline, receipt):
    skip_counts = Counter()
    held, bridges, feet = [], [], []
    for name, rows in changed.items():
        count = sum(skipped(rows, f) for f in (6931, 6932))
        skip_counts[count] += 1
        hold = last_hold(rows)
        if hold:
            f, row = hold
            held.append((carry.x16(row), carry.signed(row[0x57]), f, name))
        foot = lower_foot(rows)
        if foot:
            f, row = foot
            if carry.camera(row) == CAMERA and carry.x16(row) > carry.x16(baseline[f]):
                feet.append((f, row, name))
        bridge = rows[END]
        if carry.live(bridge) and bridge[0x57] == 40:
            bridges.append((carry.x16(bridge), carry.x16(bridge)//16-carry.camera(bridge), name))
    best_hold = max(held, default=None)
    best_bridge = max(bridges, default=None)
    baseline_gap = carry.x16(baseline[END])//16 - carry.camera(baseline[END])
    same_gap_bridge = min((item for item in bridges if item[1] >= baseline_gap),
                          key=lambda item: (-item[0], -item[1], item[2]), default=None)
    summary = dict(
        receipt={k: v for k, v in receipt.items() if k != "candidates"},
        skipped_histories=dict(sorted(skip_counts.items())), qualified_camera=sum(x >= 811*16 for x, *_ in held),
        best_hold=None, best_bridge=None, same_gap_bridge=None, lead_lower_feet=len(feet),
        baseline_hold=carry.pose(*last_hold(baseline)), baseline_end=carry.pose(END, baseline[END]),
    )
    if best_hold:
        _, _, f, name = best_hold
        summary["best_hold"] = carry.pose(f, changed[name][f]) | {"trial": name}
    for key, winner in (("best_bridge", best_bridge), ("same_gap_bridge", same_gap_bridge)):
        if winner:
            _, _, name = winner
            summary[key] = carry.pose(END, changed[name][END]) | {"trial": name}
    return summary, feet


def choose_feet(feet, baseline):
    ranked = sorted(feet, key=lambda item: (carry.x16(item[1])-carry.x16(baseline[item[0]]),
                                           carry.x16(item[1]), item[1][0x57], -item[0]), reverse=True)
    distinct = {}
    for f, row, name in ranked:
        if f >= END-2 or row[0x6fc] & 128:
            continue
        key = f, carry.x16(row), row[0x57], row[0x705], row[0x33]
        distinct.setdefault(key, (f, row, name))
    return list(distinct.values())[:2]


def hop_cases(feet, opening, traces):
    recipes, audited = {}, {}
    for index, (f, row, name) in enumerate(feet):
        for delay, hold in product((1, 2), (1, 2)):
            launch = f + delay
            if delay == 2 and (traces[name][f+1][0xce], traces[name][f+1][0x1d]) != (112, 0):
                continue
            for prep in (carry.RIGHT, carry.BRAKE) if delay == 2 else (carry.RIGHT,):
                route = list(carry.route(START, END, [(launch, hold)]))
                route[:f-START] = opening[name][:f-START]
                if delay == 2:
                    route[f-START] = prep
                label = f"root{index}-j{launch}-a{hold}-{'left' if prep == carry.BRAKE else 'right'}"
                recipes[label] = tuple(route)
                audited[label] = f, row
    return recipes, audited


def later_cases(names, opening, traces):
    cases, roots = {}, {}
    for index, name in enumerate(dict.fromkeys(names)):
        for launch, hold, left in product(range(6951, 6958), (1, 3, 5), (False, True)):
            prior = traces[name][launch-1]
            prep = traces[name][launch-2]
            if (prior[0xce], prior[0x1d]) != (112, 0) or prior[0x700] < 25:
                continue
            if left and (prep[0xce], prep[0x1d]) != (112, 0):
                continue
            mask = list(carry.route(START, END, [(launch, hold)]))
            mask[:launch-START-1] = opening[name][:launch-START-1]
            if left:
                mask[launch-START-2] = carry.BRAKE
            label = f"root{index}-j{launch}-a{hold}-{'left' if left else 'right'}"
            cases[label] = tuple(mask)
            roots[label] = (launch, launch-2 if left else launch-1, prep if left else prior)
    return cases, roots


def pin(name, rows, receipt):
    source = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
    assert carry.digest(source) == receipt["candidates"][source.name]
    window.OUT, window.FIRST, window.LAST = OUT, START, END
    independent, sha = window.pin(source, "west-walking-restart")
    assert independent == rows
    pin_path = HERE / "candidates/west-walking-restart.fm2"
    pin_path.parent.mkdir(exist_ok=True)
    shutil.copyfile(source, pin_path)
    f, _ = last_hold(rows)
    dates = sorted({6931, 6932, f, lower_foot(rows)[0], 6953, 6954, 6962, END})
    return dict(movie=pin_path.relative_to(HERE).as_posix(), movie_sha256=carry.digest(pin_path),
                trace_sha256=sha, samples=len(rows), trial=name,
                points=[carry.pose(g, rows[g]) for g in dates])


def run():
    control, proof = controls()
    opening = plans()
    traces, baseline, receipt = batch("upper-side", opening, control, 11_300)
    initial, feet = assess(traces, baseline, receipt)
    roots = choose_feet(feet, baseline)
    recipes, audited = hop_cases(roots, opening, traces)
    follow = None
    stages = [(initial, traces, receipt)]
    if recipes:
        new, parent, second = batch("lower-hop", recipes, control, 8_000)
        assert baseline == parent
        assert all(new[name][f] == row for name, (f, row) in audited.items())
        follow, _ = assess(new, baseline, second)
        stages.append((follow, new, second))
    late = None
    late_roots = [name for _, _, name in roots[:1]]
    if initial["best_hold"]:
        late_roots.append(initial["best_hold"]["trial"])
    cases, proposed = later_cases(late_roots, opening, traces)
    if cases:
        data, parent, third = batch("running-hop", cases, control, 11_500)
        assert baseline == parent
        for name, (_, f, row) in proposed.items():
            assert data[name][f] == row
        running = {
            name: rows for name, rows in data.items()
            if rows[proposed[name][0]-1][0x700] >= 25
            and rows[proposed[name][0]][0x1d] == 1
        }
        late, _ = assess(running, baseline, third)
        late["running_takeoffs"] = len(running)
        stages.append((late, running, third))
    pinned = None
    winners = [(report["same_gap_bridge"]["x"], report["same_gap_bridge"]["separation"],
                report["same_gap_bridge"]["trial"], data, proof)
               for report, data, proof in stages if report["same_gap_bridge"]]
    if winners:
        x, gap, name, data, winner_receipt = max(winners, key=lambda item: item[:3])
        stock = baseline[END]
        if x > carry.x16(stock)/16 and gap >= carry.x16(stock)//16-carry.camera(stock) and lower_foot(data[name]):
            pinned = pin(name, data[name], winner_receipt)
            corresponding_right = name.removesuffix("-left") + "-right"
            if name.endswith("-left") and corresponding_right in data:
                matching = data[corresponding_right]
                pinned["matched_right_prep"] = dict(
                    trial=corresponding_right,
                    points=[carry.pose(f, matching[f]) for f in (6953, 6954, 6962, END)],
                )
            pinned["ordinary_7160_x"] = (carry.x16(data[name][END]) + (7160-END)*40)/16
    return dict(controls=proof, initial=initial, checked_feet=[carry.pose(f, row) | {"trial": label}
                                                             for f, row, label in roots], follow=follow,
                running_hop=late, pinned=pinned)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
