#!/usr/bin/env python3
"""Check whether earlier 4-2 roof relands add second-jump movement states."""

import argparse
from collections import Counter, defaultdict
import importlib.util
import json
from pathlib import Path
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E360"
prelock_path = ROOT / "experiments/E356-four-two-prelock-jump-composition/prelock.py"
spec = importlib.util.spec_from_file_location("second_jump_prelock", prelock_path)
prelock = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prelock)
direct, jump, roof = prelock.direct, prelock.jump, prelock.roof
FIRST, LOCK = prelock.FIRST, prelock.LOCK
MEASURED = 7610
WIDTH, SECONDS = 120_000, 90


class Budget:
    def __init__(self, limit):
        self.limit = limit
        self.advances = 0
        self.counts = Counter()
        self.peak = Counter()
        self.stage = None
        self.end = monotonic() + SECONDS

    def move(self):
        if self.advances == self.limit:
            raise direct.LimitReached("movement limit")
        if self.advances % 4096 == 0 and monotonic() >= self.end:
            raise direct.LimitReached("time limit")
        self.advances += 1
        self.counts[self.stage] += 1

    def layer(self, states):
        if monotonic() >= self.end:
            raise direct.LimitReached("time limit")
        self.peak[self.stage] = max(self.peak[self.stage], len(states))
        if len(states) > WIDTH:
            raise direct.LimitReached("width limit")

    def receipt(self):
        return dict(advances=self.advances, advances_by_stage=self.counts, peak_by_stage=self.peak)


def measured_reland():
    path = ROOT / "experiments/E310-four-two-early-main-roof/candidates/near-lip.fm2"
    source = ROOT / "local/experiments/E310/fceux-near-lip-001"
    samples, poses, trace_sha = prelock.control(source, path, 7600, 7620)
    arrived = poses[MEASURED]
    assert poses[MEASURED - 1].state and arrived.state == 0 and arrived.y == 32
    assert arrived.x == 917 * 16 + 1 and arrived.motion[:3:2] == (40, 40)
    assert arrived.fall == 144 and prelock.jump.descent.warp_locked(samples[MEASURED])
    return arrived, dict(frame=MEASURED, x=arrived.x / 16, motion=arrived.motion,
                         movie_sha256=roof.digest(path), trace_sha256=trace_sha)


def absolute_window(start):
    path = ROOT / "experiments/E357-four-two-postlock-two-jump/evidence.json"
    earlier = json.loads(path.read_text())
    predecessors = set(range(-40, 0))
    maxima = []
    for _ in range(7):
        predecessors = {speed for speed in range(-40, 41)
                        if any(moved in predecessors for moved in jump.envelope.ground_choices(speed))}
        maxima.append(max(predecessors))
    assert maxima == earlier["pre_reversal_speed_maxima"]
    min_age = min(earlier["minimum_ordinary_reland_ages"].values())
    latest = jump.LAST_GATE - min_age + 1
    cap = start.x + (latest - 2 - FIRST - len(maxima)) * jump.CAP + sum(maxima)
    assert cap / 16 == earlier["eastmost_x_before_reversal"] < jump.EDGE / 16
    return latest, dict(pre_reversal_x_ceiling=cap / 16, latest_absolute_second_launch=latest,
                        E357_evidence_sha256=roof.digest(path))


def upper_relands(start, last, budget):
    ground = prelock.exact_ground(start, FIRST, LOCK - 1, budget)
    kind = jump.CLASSES[0]
    ages = {jump.arc(kind, hold)[0] for hold in range(1, 33)}
    relands = defaultdict(dict)
    rows = []
    budget.stage = "first_jump"
    for launch in range(FIRST + 1, LOCK + 1):
        front = {}
        for motion, x in ground[launch - 1].items():
            if motion[2] < kind[3]:
                continue
            for after in jump.launch_moves(motion):
                budget.move()
                front[after] = max(front.get(after, 0), x + after[0])
        admitted_frames = []
        for date in range(launch + 1, last + 1):
            following = {}
            for motion, x in front.items():
                for after in jump.sky_moves(motion):
                    budget.move()
                    following[after] = max(following.get(after, 0), x + after[0])
            budget.layer(following)
            front = following
            if date - launch + 1 not in ages:
                continue
            assert all(x < jump.EDGE for x in front.values())
            target = relands[date]
            for motion, x in front.items():
                target[motion] = max(target.get(motion, 0), x)
            admitted_frames.append(date)
        rows.append(dict(launch=launch, possible_landing_dates=admitted_frames))
    return relands, rows


def add_relands(relands, baseline, budget):
    budget.stage = "added_ground"
    changed = {}
    prev = {}
    for date in sorted(baseline):
        old = baseline[date]
        following = {motion: x for motion, x in relands.get(date, {}).items() if x > old.get(motion, 0)}
        for motion, x in prev.items():
            for after in jump.ground_moves(motion):
                budget.move()
                moved = min(x + after[0], jump.EDGE - 1)
                if moved > max(old.get(after, 0), following.get(after, 0)):
                    following[after] = moved
        budget.layer(following)
        changed[date] = following
        prev = following
    return changed


def late_drop(relands, base, older, wider, tiles, budget):
    changes = add_relands(relands, base, budget)
    reports = []
    for (launch, low, high), groups in sorted(wider.items()):
        prior = older.get((launch, low, high), {})
        changed = changes[launch - 1]
        if not changed and all(key in prior for key in groups):
            continue
        ages = {age for age, _ in groups}
        delta = jump.exact_gate_maxima(changed, ages, low, high, budget)
        raw_base = base[launch - 1]
        originals = jump.exact_gate_maxima(raw_base, ages, low, high, budget)
        for key, (hold, gravity, vertical, targets) in sorted(groups.items()):
            age, signature = key
            gate = launch + age - 1
            admitted = jump.compare_gates(delta[age], targets)
            if key in prior:
                old_targets = set(prior[key][3])
                admitted = {(x, motion) for x, motion in admitted if
                            x > originals[age].get(motion, 0) or (x, motion[0]) not in old_targets}
            else:
                admitted.update(jump.compare_gates(originals[age], targets))
            row = dict(launch=launch, hold=hold, gate=gate, exact_new_gates=len(admitted))
            if admitted:
                best, support, bypass = jump.exact_drop(admitted, gate, vertical, gravity, len(signature), tiles, budget)
                row.update(best=best, supports=support, bypasses=bypass)
                if best and best[0] <= jump.MOUTH:
                    print(f"Projected earlier pipe: {row}", file=sys.stderr, flush=True)
            reports.append(row)
        print(f"Second launch {launch}: {len(reports)} cohort rows, {budget.advances:,} checks", file=sys.stderr, flush=True)
    return dict(reports=reports, changed_by_date={date: len(states) for date, states in changes.items() if states})


def screen():
    start, tiles, controls = prelock.controls()
    measured, evidence = measured_reland()
    absolute_latest, deadline = absolute_window(start)
    old_roots, _, old_groups, verified = direct.verified_controls()
    prior_path = direct.HERE / "evidence.json"
    prior = json.loads(prior_path.read_text())
    assert prior["exact"]["complete"] == sum(map(len, old_groups.values())) == 100
    assert not prior["qualifying_cohorts"] and prior["exact"]["interruption"] is None
    verified["E355_evidence_sha256"] = roof.digest(prior_path)
    budget = Budget(16_000_000)
    boundary = direct.ground_maxima(old_roots, MEASURED, budget)
    old_x = boundary[MEASURED].get(measured.motion)
    evidence.update(old_x=old_x / 16 if old_x is not None else None, covered=old_x is not None and old_x >= measured.x)
    print(f"Pinned E310 reland X{measured.x / 16}, matching E355 bound {evidence['old_x']}", file=sys.stderr, flush=True)

    wider, relaxed = prelock.relaxed(start, FIRST, range(LOCK + 1, absolute_latest + 1), tiles)
    assert not relaxed["interrupted"]
    assert wider
    latest = max(date for date, *_ in wider)
    assert measured.x <= prelock.relaxed_ground(start, FIRST, absolute_latest + 1)[MEASURED][measured.motion[0]]
    print(f"Earlier relaxed root: {relaxed['qualifying_cohorts']} cohorts, last launch {latest}", file=sys.stderr, flush=True)
    ended = None
    rows = []
    overlap = {}
    follow = None
    try:
        if latest - 1 > MEASURED:
            budget.stage = "ground"
            for date in range(MEASURED + 1, latest):
                following = {}
                for motion, x in boundary[date - 1].items():
                    for after in jump.ground_moves(motion):
                        budget.move()
                        moved = min(x + after[0], jump.EDGE - 1)
                        following[after] = max(following.get(after, 0), moved)
                budget.layer(following)
                boundary[date] = following
        relands, rows = upper_relands(start, latest - 1, budget)
        relands[MEASURED][measured.motion] = max(relands[MEASURED].get(measured.motion, 0), measured.x)
        for date, states in sorted(relands.items()):
            prior = boundary[date]
            outside = [(motion, x) for motion, x in states.items() if x > prior.get(motion, 0)]
            overlap[date] = dict(states=len(states), not_covered=len(outside),
                                 missing_phase=sum(motion not in prior for motion, _ in outside),
                                 farthest_uncovered_x=max((x for _, x in outside), default=0) / 16)
        print(f"Reland overlap complete: {sum(row['not_covered'] for row in overlap.values())} uncovered phases", file=sys.stderr, flush=True)
    except direct.LimitReached as error:
        ended = dict(stage=budget.stage, reason=str(error))
    count = sum(row["not_covered"] for row in overlap.values())
    new_dates = sorted({date for date, *_ in wider} - {date for date, *_ in old_groups})
    new_cohorts = any(key not in old_groups.get(launch, {}) for launch, groups in wider.items() for key in groups)
    if ended is None and (count or new_cohorts):
        extra = Budget(15_000_000)
        try:
            follow = late_drop(relands, boundary, old_groups, wider, tiles, extra)
            follow["interrupted"] = None
        except direct.LimitReached as error:
            follow = dict(interrupted=dict(stage=extra.stage, reason=str(error)))
        follow.update(extra.receipt())
    return dict(controls=controls, prior_checks=verified, measured=evidence, deadline=deadline,
                latest_launch=latest, new_dates=new_dates, relaxed=relaxed, overlap=overlap,
                first_launches=rows, primary=budget.receipt(), interrupted=ended, followup=follow)


def report():
    path = OUT / "screen.json"
    full = json.loads(path.read_text())
    start, _, controls = prelock.controls()
    assert controls == full["controls"]
    assert absolute_window(start)[1] == full["deadline"]
    follow = full["followup"]
    summary = None
    if follow:
        rows = follow.get("reports", [])
        summary = {key: value for key, value in follow.items() if key != "reports"}
        summary.update(cohorts=len(rows), populated_cohorts=sum(row["exact_new_gates"] > 0 for row in rows),
                       new_gates=sum(row["exact_new_gates"] for row in rows),
                       supports=sum(row.get("supports", 0) for row in rows),
                       bypasses=sum(row.get("bypasses", 0) for row in rows),
                       qualifying_cohorts=[row for row in rows if row.get("best") and row["best"][0] <= jump.MOUTH])
    prior = full["prior_checks"]
    history = {key: value for key, value in prior["measured"].items() if key != "selected_movie_hashes"}
    return dict(screen_sha256=roof.digest(path), measured=full["measured"], prior_measured=history,
                E355_evidence_sha256=prior["E355_evidence_sha256"], controls=controls,
                deadline=full["deadline"], latest_launch=full["latest_launch"], new_dates=full["new_dates"],
                relaxed={key: value for key, value in full["relaxed"].items() if key != "reports"},
                overlap=full["overlap"], primary=full["primary"], interrupted=full["interrupted"],
                followup=summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "report"))
    stage = parser.parse_args().stage
    print(json.dumps(screen() if stage == "screen" else report(), indent=2))


if __name__ == "__main__":
    main()
