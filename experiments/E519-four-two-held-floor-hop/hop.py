#!/usr/bin/env python3
"""Try a short held-floor jump on the stock NES 4-2 second strip."""

from collections import Counter
from itertools import product
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E519"
E512 = HERE.parent / "E512-four-two-faster-head-bump-takeoff"
E516 = HERE.parent / "E516-four-two-capped-head-recovery"
FIRST, BRIDGE, END, SHORE = 6949, 6971, 6982, 7059

sys.path.insert(0, str(E512))
from takeoff import carry, floor, window


def controls():
    info = {}
    names = [(E512, "faster-head-bump-shore", "faster-shore", 96),
             (E516, "held-sixteenth", "held-sixteenth", 100)]
    for experiment, file, archive, force in names:
        movie = experiment / "candidates" / f"{file}.fm2"
        parent = experiment.name[:4]
        trace, sha = carry.pin_samples(movie, OUT.parent / parent / f"fceux-{archive}")
        row = trace[FIRST]
        assert (carry.x16(row), row[0xce], row[0x1d], row[0x57], row[0x33],
                row[0x705], carry.camera(row)) == (13711, 176, 0, 17, 2, force, 739)
        info[parent] = (movie, trace, sha)
    assert carry.x16(info["E512"][1][BRIDGE]) == 14385
    return info


def original_pad(mask):
    return "".join(letter if mask & (128 >> i) else "." for i, letter in enumerate("RLDUTSBA"))


def plans(movie):
    original = carry.fm2.read_movie(movie)[3]
    out = {}
    for launch, hold in product(range(FIRST+1, 6961), (1, 2, 4)):
        preps = {"original": None}
        if launch > FIRST+1:
            preps.update(left=carry.BRAKE, both=carry.BOTH, coast=carry.NEUTRAL)
        for name, pre in preps.items():
            route = list(carry.route(FIRST, END, [(launch, hold)]))
            route[:launch-FIRST-1] = [
                original_pad(original[f-1][1]) for f in range(FIRST+1, launch)
            ]
            if pre:
                route[launch-FIRST-2] = pre
            out[f"j{launch}-a{hold}-{name}"] = tuple(route), launch
    return out


def compare(name, movie, control, end, cases, budget):
    carry.OUT = OUT
    job = carry.job_for(movie, FIRST, end, cases, ((FIRST, end),))
    assert job["limits"]["max_emulated_frames"] <= budget
    traces, receipt = carry.batch(name, movie, job, True)
    baseline = traces.pop("baseline")
    assert all(baseline[f] == control[f] for f in baseline.keys() & control.keys())
    return traces, receipt


def gap(row):
    return carry.x16(row)//16 - carry.camera(row)


def gain(frame, row, target):
    return carry.x16(row) - carry.x16(target[frame])


def rank_item(item):
    label, f, row, dx = item
    return (dx, gap(row), carry.signed(row[0x57]), -f, label)


def show(item):
    if item is None:
        return None
    name, f, row, dx = item
    return carry.pose(f, row) | dict(trial=name, gain_x16=dx)


def pin_trial(receipt, trial, rows, name):
    source = OUT / receipt["batch"] / "candidates" / f"{trial}.fm2"
    assert carry.digest(source) == receipt["candidates"][source.name]
    window.OUT, window.FIRST, window.LAST = OUT, min(rows), max(rows)
    pinned, sha = window.pin(source, name)
    assert pinned == rows
    stored = HERE / "candidates" / f"{name}.fm2"
    stored.parent.mkdir(exist_ok=True)
    shutil.copyfile(source, stored)
    return dict(movie=str(stored.relative_to(HERE)), movie_sha256=carry.digest(stored),
                trace_sha256=sha, samples=len(pinned))


def screen(info):
    target = info["E512"][1]
    totals = Counter()
    summary, follow, sustained = {}, {}, {}
    leader = None
    for parent, (movie, control, sha) in info.items():
        histories = plans(movie)
        traces, receipt = compare(parent.lower(), movie, control, END,
                                  [(n, tape) for n, (tape, _) in histories.items()], 25_000 - totals["advances"])
        totals["trials"] += receipt["trials"]
        totals["advances"] += receipt["advances"]
        takeoffs, grounds, cap, held = [], [], [], []
        for name, trace in traces.items():
            f = histories[name][1]
            if trace[f-1][0x1d] != 0 or trace[f][0x1d] != 1:
                continue
            takeoffs.append(name)
            for date in range(f, END+1):
                row = trace[date]
                if not carry.live(row):
                    continue
                item = (name, date, row, gain(date, row, target))
                if row[0x57] == 40 and date >= BRIDGE:
                    cap.append(item)
                    if date == BRIDGE and gap(row) >= 123 and item[3] > 0:
                        recipe = histories[name][0][:f-FIRST]
                        key = parent, f, recipe
                        better = (item, histories[name][0], f)
                        if key not in sustained or rank_item(item) > rank_item(sustained[key][0]):
                            sustained[key] = better
                if date <= 6953:
                    held.append(item)
                if 6966 <= date <= 6978 and (row[0xce], row[0x1d]) == (176, 0):
                    grounds.append(item)
        ready = [item for item in grounds if item[3] > 0 or (gap(item[2]) > 123 and item[3] >= -16)]
        if ready:
            follow[parent] = histories, sorted(ready, key=rank_item, reverse=True)
        best_cap = max(cap, key=rank_item, default=None)
        if best_cap and (leader is None or rank_item(best_cap) > rank_item(leader[0])):
            leader = best_cap, receipt, traces[best_cap[0]]
        summary[parent] = dict(
            movie_sha256=carry.digest(movie), trace_sha256=sha,
            receipt={k: v for k, v in receipt.items() if k != "candidates"},
            actual_takeoffs=len(takeoffs), grounded_samples=len(grounds), pace_eligible=len(ready),
            best_cap=show(best_cap),
            best_ground=show(max(grounds, key=rank_item, default=None)),
            max_held=show(max(held, key=rank_item, default=None)),
        )
    assert totals["trials"] <= 264 and totals["advances"] <= 25_000
    longest = sorted(sustained.items(), key=lambda entry: rank_item(entry[1][0]), reverse=True)[:8]
    pin = None
    if leader and leader[0][3] > 0:
        item, proof, samples = leader
        pin = pin_trial(proof, item[0], samples, "early-airborne-speed")
        pin.update(lead=show(item), last_cap=carry.pose(END, samples[END]))
    return dict(total=dict(totals), parents=summary, diagnostic_pin=pin), follow, longest


def test_lift(follow, info):
    if not follow:
        return None
    target = info["E512"][1]
    parent = max(follow, key=lambda label: rank_item(follow[label][1][0]))
    histories, ranked = follow[parent]
    movie, control, _ = info[parent]
    distinct = {}
    for name, frame, row, dx in ranked:
        key = (frame, carry.x16(row), row[0x57], row[0x700], row[0x33], row[0x705], gap(row))
        distinct.setdefault(key, (name, frame, row, dx))
    roots = list(distinct.values())[:4]
    cases, launch_state = {}, {}
    for root_index, (name, frame, row, _) in enumerate(roots):
        for delay, hold in product(range(1, 4), (15, 17)):
            launch = frame + delay
            route = list(carry.route(FIRST, SHORE, [(launch, hold), (6998, 18)]))
            route[:frame-FIRST] = histories[name][0][:frame-FIRST]
            if launch < 6980 < launch + hold:
                route[6980-FIRST-1] = carry.RIGHT
            label = f"root{root_index}-j{launch}-a{hold}"
            cases[label] = tuple(route)
            launch_state[label] = frame, row
    traces, receipt = compare("lift", movie, control, SHORE, cases.items(), 10_000)
    scores = []
    for label, rows in traces.items():
        frame, row = launch_state[label]
        assert rows[frame] == row
        shore = rows[7055]
        if carry.live(shore) and (shore[0xce], shore[0x1d], shore[0x57]) == (176, 0, 40):
            scores.append((label, 7055, shore, gain(7055, shore, target)))
    best = max(scores, key=rank_item, default=None)
    pinned = None
    if best and (best[3] > 0 or gap(best[2]) > 123):
        label = best[0]
        pinned = pin_trial(receipt, label, traces[label], "held-floor-hop")
    return dict(parent=parent, roots=[show(item) for item in roots], live_capped_shores=len(scores),
                best=show(best), pinned=pinned,
                receipt={k: v for k, v in receipt.items() if k != "candidates"})


def on_lift(row):
    return any(row[0x0f+i] and row[0x16+i] == 0x27 and row[0x3a2+i] == i for i in range(6))


def head_bump(rows):
    for f in range(FIRST+1, BRIDGE):
        before, after = rows[f-1], rows[f]
        if carry.signed(before[0x9f]) >= 0 or carry.signed(after[0x9f]) < 0:
            continue
        probe_x = (carry.x16(after)//16 + 8) & ~15
        probe_y = (after[0xce] + 18) & ~15
        old_tile = floor.tile(before, probe_x, probe_y)
        if old_tile in (0xc0, 0xc1) and floor.tile(after, probe_x, probe_y) == 0x23:
            return dict(sample=carry.pose(f, after), old_tile=old_tile,
                        tile_coordinates=[probe_x, probe_y],
                        before_y_speed=carry.signed(before[0x9f]))
    return None


def test_long_lift(longest, info):
    budget = 46_000
    end = 7059
    target = info["E512"][1]
    stages, data = {}, {}
    for parent, (movie, control, _) in info.items():
        plans = {}
        for index, ((root_parent, launch, _), (_, prefix, _)) in enumerate(longest):
            if root_parent != parent:
                continue
            for hold in range(5, 33):
                route = list(carry.route(FIRST, end, [(launch, hold)]))
                route[:launch-FIRST-1] = prefix[:launch-FIRST-1]
                plans[f"root{index}-j{launch}-a{hold:02}"] = tuple(route)
        if not plans:
            continue
        traces, receipt = compare(f"long-{parent.lower()}", movie, control, end, plans.items(), budget)
        budget -= receipt["advances"]
        tops, shores, eligible, bumped = [], [], [], {}
        for name, rows in traces.items():
            bump = head_bump(rows)
            if bump:
                bumped[name] = bump
            support = next((f for f in range(BRIDGE, 7031) if carry.live(rows[f]) and on_lift(rows[f])), None)
            if support:
                top = rows[support]
                tops.append((name, support, top, gain(support, top, target)))
                if carry.live(rows[6997]) and on_lift(rows[6997]) and rows[6997][0x1d] == 0:
                    eligible.append((name, 6997, rows[6997], gain(6997, rows[6997], target)))
            shore = rows[7055]
            if carry.live(shore) and (shore[0xce], shore[0x1d], shore[0x57]) == (176, 0, 40):
                shores.append((name, 7055, shore, gain(7055, shore, target)))
        stages[parent] = dict(
            receipt={k: v for k, v in receipt.items() if k != "candidates"},
            lift_support_histories=len(tops),
            vine_eligible=len(eligible),
            capped_shore_histories=len(shores),
            best_lift=show(max(tops, key=rank_item, default=None)),
            best_shore=show(max(shores, key=rank_item, default=None)),
            brick_bump_histories=len(bumped),
            longest_leading_bump=bumped.get("root0-j6956-a32"),
        )
        data[parent] = plans, traces, eligible, shores, receipt
    vine = None
    if any(entry[2] for entry in data.values()):
        parent = max((p for p in data if data[p][2]), key=lambda p: max(map(rank_item, data[p][2])))
        movie, control, _ = info[parent]
        plans, _, eligible, _, _ = data[parent]
        selected = sorted(eligible, key=rank_item, reverse=True)[:4]
        recipes = []
        for name, _, _, _ in selected:
            route = list(plans[name])
            route[6998-FIRST-1:7016-FIRST-1] = ["R.....BA"] * 18
            recipes.append((name, tuple(route)))
        traces, receipt = compare("long-vine", movie, control, end, recipes, budget)
        budget -= receipt["advances"]
        shores = []
        before = {name: row for name, _, row, _ in selected}
        for name, rows in traces.items():
            assert rows[6997] == before[name]
            shore = rows[7055]
            if carry.live(shore) and (shore[0xce], shore[0x1d], shore[0x57]) == (176, 0, 40):
                shores.append((name, 7055, shore, gain(7055, shore, target)))
        vine = dict(parent=parent, best_shore=show(max(shores, key=rank_item, default=None)),
                    receipt={k: v for k, v in receipt.items() if k != "candidates"})
        data["vine"] = recipes, traces, [], shores, receipt
    best, stage = None, None
    for name, (_, _, _, shores, _) in data.items():
        for item in shores:
            if best is None or rank_item(item) > rank_item(best):
                best, stage = item, name
    pin = None
    if best is not None and (best[3] > 0 or gap(best[2]) > 123):
        _, traces, _, _, receipt = data[stage]
        name = best[0]
        pin = pin_trial(receipt, name, traces[name], "airborne-lift-lead")
    return dict(stages=stages, attempts=sum(stage["receipt"]["trials"] for stage in stages.values()),
                advances=46_000-budget, vine=vine, best_shore=show(best), pinned=pin)


def run():
    info = controls()
    report, follow, longest = screen(info)
    return dict(floor=report, lift=test_lift(follow, info), long_lift=test_long_lift(longest, info))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
