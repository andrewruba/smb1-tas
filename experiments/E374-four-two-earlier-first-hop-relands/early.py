#!/usr/bin/env python3
"""Check the reland envelope from the pinned earliest 4-2 roof support."""

import argparse
from collections import Counter, defaultdict
import importlib.util
import json
from pathlib import Path
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E374"


def load(name, experiment, filename):
    path = ROOT / "experiments" / experiment / filename
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


second = load("earlier_second", "E360-four-two-prelock-reland-second-jump", "second.py")
first = load("earliest_support", "E371-four-two-first-roof-support-steering", "first.py")
prelock, jump, roof, reland = second.prelock, second.jump, second.roof, second.prelock.reland
FIRST, END_LAUNCH = 7546, 7584
CAP, EDGE, WEST = jump.CAP, jump.EDGE, (768 - 12) * 16
ORDINARY_DATES = {0: (7630,), 248: (7630, 7631)}


class Budget:
    def __init__(self, limit, width, seconds):
        self.limit, self.width = limit, width
        self.end = monotonic() + seconds
        self.advances = 0
        self.stage = None
        self.counts = Counter()
        self.peaks = Counter()

    def move(self):
        if self.advances >= self.limit:
            raise prelock.direct.LimitReached("movement limit")
        if self.advances % 4096 == 0 and monotonic() >= self.end:
            raise prelock.direct.LimitReached("time limit")
        self.advances += 1
        self.counts[self.stage] += 1

    def layer(self, states):
        self.size(len(states))

    def size(self, size):
        self.peaks[self.stage] = max(self.peaks[self.stage], size)
        if size > self.width:
            raise prelock.direct.LimitReached("width limit")

    def receipt(self):
        return dict(advances=self.advances, advances_by_stage=self.counts, peak_by_stage=self.peaks)


def pace(early, date):
    return early.x + (date - FIRST) * CAP


def upper_first(early, last, allowed_loss, budget, maxima, dates_done):
    landing_ages = reland.landing_holds()
    ground = {early.motion: early.x}
    for launch in range(FIRST + 1, END_LAUNCH + 1):
        budget.stage = "first_air"
        air = {}
        for motion, x in ground.items():
            if motion[2] < 25:
                continue
            for after in jump.launch_moves(motion):
                budget.move()
                moved = x + after[0]
                if moved >= pace(early, launch) - allowed_loss and moved > air.get(after, 0):
                    air[after] = moved
        for date in range(launch + 1, min(last + 1, launch + max(landing_ages))):
            following = {}
            minimum = pace(early, date) - allowed_loss
            for motion, x in air.items():
                for after in jump.sky_moves(motion):
                    budget.move()
                    moved = x + after[0]
                    if moved >= minimum and moved > following.get(after, 0):
                        following[after] = moved
            budget.layer(following)
            air = following
            if not air:
                break
            for phase in landing_ages.get(date - launch + 1, {}):
                if phase == 0 and date >= 7630:
                    continue
                at = maxima[phase][date]
                for motion, x in air.items():
                    if x >= WEST:
                        at[motion] = max(at.get(motion, 0), min(x, EDGE - 1))
        budget.stage = "before_first"
        following = {}
        for motion, x in ground.items():
            for after in jump.ground_moves(motion):
                budget.move()
                moved = min(x + after[0], EDGE - 1)
                if moved >= max(WEST, pace(early, launch) - allowed_loss) and moved > following.get(after, 0):
                    following[after] = moved
        budget.layer(following)
        ground = following
        dates_done.append(launch)
        if launch % 5 == 0 or launch == END_LAUNCH:
            print(f"First launch {launch}: {budget.advances:,} checks", file=sys.stderr, flush=True)


def add_maxima(early, current, maxima, positions, date):
    ceiling = pace(early, date)
    for motion, x in maxima.get(date, {}).items():
        # Bits stand for exact cap loss. The maximum grants all
        # smaller positions still allowed by the backward screen.
        target = positions.get(motion[0], 0)
        below = target & (-1 << (ceiling - x))
        if below:
            current[motion] = current.get(motion, 0) | below


def advance_bits(current, possible, release, budget, count):
    following = {}
    for motion, bits in current.items():
        for after in jump.ground_moves(motion):
            budget.move()
            moved = bits << (CAP - after[0])
            valid = moved & possible.get(after[0], 0)
            if valid:
                following[after] = following.get(after, 0) | valid
            if release and moved & release.get(after[:6], 0):
                count[after] = count.get(after, 0) | (moved & release[after[:6]])
    return following


def ordinary(early, maxima, tiles):
    exact, checked = reland.qualifying_falls(tiles)
    _, _, zero, _, controlled = reland.turn.setup()
    zero_sha = controlled["zero_trace_sha256"]
    zero_x, zero_motion = roof.pose(zero[7558])[:2]
    assert zero_x == pace(early, 7558)
    origin = first.phases
    origin.FIRST, origin.X = FIRST, early.x
    budget = Budget(20_000_000, 400_000, 120)
    results = {}
    for phase, dates in ORDINARY_DATES.items():
        result = dict(covered_overlap=0, matched=0, nearest_releases=[], last_frame=None)
        try:
            origin.DATES = dates
            goals = {date: exact[phase, date] for date in dates}
            possible, arrivals = first.roof_masks(goals)
            start = FIRST if phase == 248 else 7558
            base = {early.motion: 1} if phase == 248 else {
                (zero_motion[0], force, *zero_motion[2:]): 1 for force in range(0, 256, 4)
            }
            added = {}
            for date in range(start + 1, max(dates) + 1):
                win = {}
                budget.stage = f"ordinary_{phase}_baseline"
                base = advance_bits(base, possible[date], {}, budget, {})
                budget.stage = f"ordinary_{phase}_added"
                added = advance_bits(added, possible[date], arrivals.get(date, {}), budget, win)
                add_maxima(early, added, maxima[phase], possible[date], date)
                for motion in list(added):
                    extra, covered = added[motion], base.get(motion, 0)
                    overlap = extra & covered
                    result["covered_overlap"] += overlap.bit_count()
                    if overlap == extra:
                        del added[motion]
                    elif overlap:
                        added[motion] ^= overlap
                budget.size(sum(bits.bit_count() for bits in added.values()))
                result["last_frame"] = date
                for motion, bits in win.items():
                    result["matched"] += bits.bit_count()
                    if len(result["nearest_releases"]) < 8:
                        loss = (bits & -bits).bit_length() - 1
                        position = pace(early, date) - loss
                        (projection, frame, state), fall = goals[date][position, (*motion[:6], 0)]
                        result["nearest_releases"].append(dict(release=date, x=position / 16, motion=motion,
                                                              projection=projection / 16, contact_frame=frame,
                                                              contact=state, air=list(fall)))
        except prelock.direct.LimitReached as error:
            result["interrupted"] = dict(stage=budget.stage, reason=str(error))
        results[phase] = result
        print(f"Ordinary phase {phase}: {result['matched']} projected gates, {budget.advances:,} operations",
              file=sys.stderr, flush=True)
    return dict(comparisons=results, pinned_zero_trace_sha256=zero_sha, fall_checks=checked, **budget.receipt())


def slow_gate_check(early, wider):
    survivors = Counter()
    for (launch, _, _), groups in wider.items():
        for (age, _), (_, _, _, targets) in groups.items():
            date = launch + age - 1
            for x, raw in targets:
                late_loss = sum(max(0, CAP - raw - 2 * k) for k in range(age))
                for gravity, duration in ((96, 24), (112, 21)):
                    if x + late_loss + duration * (CAP - 24) <= pace(early, date):
                        survivors[gravity] += 1
    return survivors


def covered_second(stock, tiles, last, envelope_budget):
    starts, _, older, verified = prelock.direct.verified_controls()
    original = prelock.direct.ground_maxima(starts, last, envelope_budget)
    earlier, _ = second.upper_relands(stock, last, envelope_budget)
    measured, control = second.measured_reland()
    if second.MEASURED <= last:
        earlier[second.MEASURED][measured.motion] = max(earlier[second.MEASURED].get(measured.motion, 0), measured.x)
    delta = second.add_relands(earlier, original, envelope_budget)
    baseline = {date: layer | delta[date] for date, layer in original.items()}
    wider, summary = prelock.relaxed(stock, prelock.FIRST, range(prelock.LOCK + 1, last + 2), tiles)
    assert not summary["interrupted"]
    return baseline, wider, dict(measured=control, existing_direct_cohorts=sum(map(len, older.values())),
                                 controls=verified, relaxed_checks=summary["advances"])


def direct(early, maxima, wider, baseline, covered, tiles):
    budget = Budget(15_000_000, 150_000, 90)
    final = max(date for date, *_ in wider) - 1
    all_dates = {date: baseline.get(date, {}) for date in range(FIRST, final + 1)}
    seeds = defaultdict(dict)
    for relands in maxima.values():
        for date, states in relands.items():
            if date > final:
                continue
            for motion, x in states.items():
                seeds[date][motion] = max(seeds[date].get(motion, 0), x)
    reports = []
    failed = None
    launch = gate = None
    changes = {}
    try:
        changes = second.add_relands(seeds, all_dates, budget)
        for (launch, low, high), groups in sorted(wider.items(), reverse=True):
            stage = changes[launch - 1]
            gate = None
            if not stage:
                continue
            ages = {age for age, _ in groups}
            delta = jump.exact_gate_maxima(stage, ages, low, high, budget)
            equivalent = covered.get((launch, low, high), {})
            known = jump.exact_gate_maxima(all_dates[launch - 1], ages, low, high, budget) if equivalent else {}
            for key, (hold, gravity, vertical, targets) in sorted(groups.items()):
                age, signature = key
                gate = launch + age - 1
                admitted = jump.compare_gates(delta[age], targets)
                if key in equivalent:
                    checked_pairs = set(equivalent[key][3])
                    admitted = {(x, motion) for x, motion in admitted
                                if x > known[age].get(motion, 0) or (x, motion[0]) not in checked_pairs}
                row = dict(launch=launch, hold=hold, gate=gate, admitted=len(admitted))
                if admitted:
                    best, support, bypass = jump.exact_drop(admitted, gate, vertical, gravity, len(signature), tiles, budget)
                    row.update(best=best, supports=support, bypasses=bypass)
                    if best and best[0] <= jump.MOUTH:
                        print(f"Projected second jump: {row}", file=sys.stderr, flush=True)
                reports.append(row)
            print(f"Second launch {launch}: {len(reports)} cohorts, {budget.advances:,} checks", file=sys.stderr, flush=True)
    except prelock.direct.LimitReached as error:
        failed = dict(stage=budget.stage, launch=launch, gate=gate, reason=str(error))
    return dict(reports=reports, changed_by_date={date: len(rows) for date, rows in changes.items() if rows},
                interrupted=failed, **budget.receipt())


def screen():
    stock, tiles, controls = prelock.controls()
    early, source = first.support()
    absolute, window = second.absolute_window(stock)
    assert pace(early, prelock.FIRST) == stock.x
    targets, relaxed = prelock.relaxed(early, FIRST, range(FIRST + 22, absolute + 1), tiles)
    assert not relaxed["interrupted"]
    assert targets
    latest = max(date for date, *_ in targets)
    last_downward = max(launch + age - 1 for (launch, *_), cases in targets.items() for age, _ in cases)
    allowed_loss = max(pace(early, last_downward), pace(early, 7631)) - EDGE
    slow = slow_gate_check(early, targets)
    print(f"Earlier relaxed result: last second launch {latest}, last downward sample {last_downward}, slow pairs {dict(slow)}",
          file=sys.stderr, flush=True)
    maxima = {0: defaultdict(dict), 248: defaultdict(dict)}
    budget = Budget(30_000_000, 150_000, 120)
    baseline = covered = stock_history = None
    dates = []
    try:
        baseline, covered, stock_history = covered_second(stock, tiles, latest - 1, budget)
        upper_first(early, max(7630, latest - 1), allowed_loss, budget, maxima, dates)
        stopped = None
    except prelock.direct.LimitReached as error:
        stopped = dict(stage=budget.stage, reason=str(error))
    result = dict(controls=controls, source=source, window=window, earlier_relaxed=relaxed,
                  latest_second_launch=latest, last_downward=last_downward, pace_loss_cap=allowed_loss,
                  slow_first_gate_pairs=slow, first_launches_completed=dates, first_interruption=stopped,
                  first_movement=budget.receipt(), compared_prior=stock_history,
                  maximum_reland_states={phase: {f: len(rows) for f, rows in sorted(years.items())} for phase, years in maxima.items()})
    if maxima[0] or maxima[248]:
        result["ordinary"] = ordinary(early, maxima, tiles)
        if baseline is not None:
            result["second"] = direct(early, maxima, targets, baseline, covered, tiles)
    return result


def report(path):
    full = json.loads(path.read_text())
    assert full["controls"] == prelock.controls()[-1]
    assert full["source"] == json.loads(json.dumps(first.support()[-1]))
    compact = {key: value for key, value in full.items() if key not in ("earlier_relaxed", "ordinary", "second")}
    compact["earlier_relaxed"] = {key: value for key, value in full["earlier_relaxed"].items() if key != "reports"}
    ordinary_result = full.get("ordinary")
    if ordinary_result:
        compact["ordinary"] = {key: value for key, value in ordinary_result.items() if key != "fall_checks"}
    second_result = full.get("second")
    if second_result:
        rows = second_result["reports"]
        compact["second"] = {key: value for key, value in second_result.items() if key != "reports"}
        compact["second"].update(cohorts=len(rows), new_gates=sum(row["admitted"] for row in rows),
                                 qualified=sum(bool(row.get("best")) and row["best"][0] <= jump.MOUTH for row in rows))
    return dict(screen_sha256=roof.digest(path), **compact)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "report"))
    stage = parser.parse_args().stage
    print(json.dumps(screen() if stage == "screen" else report(OUT / "screen.json"), indent=2))


if __name__ == "__main__":
    main()
