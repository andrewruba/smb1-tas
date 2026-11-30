#!/usr/bin/env python3
"""Check the reland envelope from the pinned earliest 4-2 roof support."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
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


def upper_first(early, last, allowed_loss, budget, maxima, dates_done, required=None):
    landing_ages = reland.landing_holds()
    ground = {early.motion: early.x}
    all_launches = range(FIRST + 1, END_LAUNCH + 1)
    ground_by_launch = {}
    if required is not None:
        for launch in all_launches:
            ground_by_launch[launch] = ground
            ground = before_first(early, launch, ground, budget, allowed_loss, required)
    launch_order = list(range(7567, END_LAUNCH + 1)) + list(range(FIRST + 1, 7567)) if required else all_launches
    for launch in launch_order:
        if required is not None:
            ground = ground_by_launch[launch]
        budget.stage = "first_air"
        air = {}
        for motion, x in ground.items():
            if motion[2] < 25:
                continue
            for after in jump.launch_moves(motion):
                budget.move()
                moved = x + after[0]
                minimum = required[launch].get(after[0], EDGE) if required else pace(early, launch) - allowed_loss
                if moved >= minimum and moved > air.get(after, 0):
                    air[after] = moved
        for date in range(launch + 1, min(last + 1, launch + max(landing_ages))):
            following = {}
            for motion, x in air.items():
                for after in jump.sky_moves(motion):
                    budget.move()
                    moved = x + after[0]
                    minimum = required[date].get(after[0], EDGE) if required else pace(early, date) - allowed_loss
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
        if required is None:
            ground = before_first(early, launch, ground, budget, allowed_loss, required)
        dates_done.append(launch)
        if launch % 5 == 0 or launch == END_LAUNCH:
            print(f"First launch {launch}: {budget.advances:,} checks", file=sys.stderr, flush=True)
    return ground_by_launch


def before_first(early, date, ground, budget, allowed_loss, required):
    budget.stage = "before_first"
    following = {}
    for motion, x in ground.items():
        for after in jump.ground_moves(motion):
            budget.move()
            moved = min(x + after[0], EDGE - 1)
            minimum = required[date].get(after[0], EDGE) if required else pace(early, date) - allowed_loss
            if moved >= max(WEST, minimum) and moved > following.get(after, 0):
                following[after] = moved
    budget.layer(following)
    return following


def predecessors(choices):
    parents = defaultdict(set)
    for raw in range(-CAP, CAP + 1):
        for after in choices(raw):
            parents[after].add(raw)
    return parents


def new_minima(into, seeds):
    for raw, x in seeds.items():
        if x < into.get(raw, EDGE * 2):
            into[raw] = x


def inverse_minima(seeds, parents, budget):
    previous = {}
    for raw, x in seeds.items():
        candidate = x - raw
        for predecessor in parents[raw]:
            budget.move()
            if candidate < previous.get(predecessor, EDGE * 2):
                previous[predecessor] = candidate
    return previous


def earlier_minima(seeds, parents, budget):
    minima = defaultdict(dict)
    for date in range(max(seeds), FIRST - 1, -1):
        new_minima(minima[date], seeds.get(date, {}))
        if minima[date] and date > FIRST:
            minima[date - 1] = inverse_minima(minima[date], parents, budget)
    return minima


def requirements(targets, relaxed_count):
    ground_parents = predecessors(jump.envelope.ground_choices)
    air_parents = predecessors(jump.sky_options)
    budget = Budget(8_000_000 - relaxed_count, 120_000, 120)
    budget.stage = "ordinary_backward"
    archive = Path(reland.turn.__file__).parent / "evidence.json"
    checked = json.loads(archive.read_text())["phases"]
    ordinary_points = defaultdict(dict)
    for phase, dates in ORDINARY_DATES.items():
        for date in dates:
            row = checked[str(phase)]["exact_qualifying_release_states"][str(date)]
            for x, raw in row["release_position_speed_pairs"]:
                new_minima(ordinary_points[date], {raw: round(x * 16)})
    ordinary_needed = earlier_minima(ordinary_points, ground_parents, budget)
    budget.stage = "jump_backward"
    direct_points = defaultdict(dict)
    air_needed = {}
    for (launch, low, high), groups in targets.items():
        exact_ages = defaultdict(dict)
        for (age, _), (_, _, _, gates) in groups.items():
            minimum = {}
            for x, raw in gates:
                new_minima(minimum, {raw: x})
            for remaining in range(age, 0, -1):
                new_minima(exact_ages[remaining], minimum)
                minimum = inverse_minima(minimum, air_parents, budget)
            compatible = {raw: x for raw, x in minimum.items() if low <= abs(raw) <= high}
            new_minima(direct_points[launch - 1], compatible)
        air_needed[launch, low, high] = exact_ages
    direct_needed = earlier_minima(direct_points, ground_parents, budget)
    combined = defaultdict(dict, {date: row.copy() for date, row in ordinary_needed.items()})
    for date, row in direct_needed.items():
        new_minima(combined[date], row)
    return combined, direct_needed, air_needed, budget.receipt()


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


def bounded_add_relands(seeds, baseline, required, budget):
    changed = {}
    prev = {}
    budget.stage = "added_ground"
    for date, old in baseline.items():
        minimum = required[date]
        following = {motion: x for motion, x in seeds.get(date, {}).items()
                     if x >= minimum.get(motion[0], EDGE) and x > old.get(motion, 0)}
        for motion, x in prev.items():
            for after in jump.ground_moves(motion):
                budget.move()
                moved = min(x + after[0], EDGE - 1)
                if moved >= minimum.get(after[0], EDGE) and moved > max(old.get(after, 0), following.get(after, 0)):
                    following[after] = moved
        budget.layer(following)
        changed[date] = following
        prev = following
    return changed


def bounded_gate_maxima(ground, ages, low, high, budget, needed):
    at = {}
    frontier = {}
    budget.stage = "launch"
    for motion, x in ground.items():
        if not low <= motion[2] <= high:
            continue
        for after in jump.launch_moves(motion):
            budget.move()
            moved = x + after[0]
            if moved >= needed[1].get(after[0], jump.WALL) and moved > frontier.get(after, 0):
                frontier[after] = moved
    if 1 in ages:
        at[1] = frontier
    budget.stage = "ascent"
    for age in range(2, max(ages) + 1):
        following = {}
        for motion, x in frontier.items():
            for after in jump.sky_moves(motion):
                budget.move()
                moved = x + after[0]
                if moved >= needed[age].get(after[0], jump.WALL) and moved > following.get(after, 0):
                    following[after] = moved
        budget.layer(following)
        frontier = following
        if age in ages:
            at[age] = frontier
    return at


def direct(early, maxima, wider, baseline, covered, tiles, need=None, air_needed=None, earlier_spent=None):
    earlier_only = earlier_spent is not None
    budget = Budget(30_000_000 - earlier_spent, 150_000, 120) if earlier_only else Budget(15_000_000, 150_000, 90)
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
    wholly_covered = 0
    broadened = []
    if need is not None:
        for key, groups in wider.items():
            if key[0] <= prelock.LOCK:
                continue
            for cell, (_, _, _, pairs) in groups.items():
                prior = covered.get(key, {}).get(cell)
                if prior is None or not set(pairs) <= set(prior[3]):
                    broadened.append((key[0], cell[0]))
    try:
        if need is None:
            changes = second.add_relands(seeds, all_dates, budget)
        else:
            subtract = {date: {} for date in all_dates} if broadened or earlier_only else all_dates
            changes = bounded_add_relands(seeds, subtract, need, budget)
        for (launch, low, high), groups in sorted(wider.items(), reverse=True):
            stage = changes[launch - 1]
            gate = None
            if not stage:
                continue
            ages = {age for age, _ in groups}
            equivalent = covered.get((launch, low, high), {})
            start_overlap = earlier_only and all(key in equivalent and set(row[3]) <= set(equivalent[key][3])
                                                for key, row in groups.items())
            if start_overlap:
                original = all_dates[launch - 1]
                stage = {motion: x for motion, x in stage.items() if x > original.get(motion, 0)}
                if not stage:
                    wholly_covered += len(groups)
            if need is None:
                delta = jump.exact_gate_maxima(stage, ages, low, high, budget)
                known = jump.exact_gate_maxima(all_dates[launch - 1], ages, low, high, budget) if equivalent else {}
            else:
                needed = air_needed[launch, low, high]
                delta = bounded_gate_maxima(stage, ages, low, high, budget, needed)
                known = bounded_gate_maxima(all_dates[launch - 1], ages, low, high, budget, needed) if equivalent else {}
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
    outcome = dict(reports=reports, changed_by_date={date: len(rows) for date, rows in changes.items() if rows},
                   interrupted=failed, **budget.receipt())
    if need is not None:
        outcome["broadened_postlock_cells"] = broadened
    if earlier_only:
        outcome["covered_before_launch"] = wholly_covered
    return outcome


def model(tight=False):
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
    before_launch = None
    needed = direct_needed = air_needed = checked = None
    try:
        baseline, covered, stock_history = covered_second(stock, tiles, latest - 1, budget)
        if tight:
            needed, direct_needed, air_needed, checked = requirements(targets, relaxed["advances"] + stock_history["relaxed_checks"])
        before_launch = upper_first(early, max(7630, latest - 1), allowed_loss, budget, maxima, dates, needed)
        stopped = None
    except prelock.direct.LimitReached as error:
        stopped = dict(stage=budget.stage, reason=str(error))
    result = dict(controls=controls, source=source, window=window, earlier_relaxed=relaxed,
                  latest_second_launch=latest, last_downward=last_downward, pace_loss_cap=allowed_loss,
                  slow_first_gate_pairs=slow, first_launches_completed=dates, first_interruption=stopped,
                  first_movement=budget.receipt(), compared_prior=stock_history,
                  maximum_reland_states={phase: {f: len(rows) for f, rows in sorted(years.items())} for phase, years in maxima.items()})
    if tight:
        result["necessary_gates"] = checked
    return result, (stock, early, tiles, maxima, targets, baseline, covered, direct_needed, air_needed, before_launch, needed)


def screen(tight=False):
    result, context = model(tight)
    _, early, tiles, maxima, targets, baseline, covered, direct_needed, air_needed, _, _ = context
    if maxima[0] or maxima[248]:
        result["ordinary"] = ordinary(early, maxima, tiles)
        if baseline is not None:
            result["second"] = direct(early, maxima, targets, baseline, covered, tiles, direct_needed, air_needed)
    return result


def earlier_controls(stock, early, tiles, needed, before_launch):
    arch = ROOT / "experiments/E356-four-two-prelock-jump-composition/evidence.json"
    direct_check = json.loads(arch.read_text())["direct"]
    for report in direct_check.values():
        assert report["relaxed"]["qualifying_cohorts"] == report["exact"]["complete"]
        assert report["exact"]["interrupted"] is None and report["exact"]["qualifying_cohorts"] == 0
    old_start = jump.FIRST_GATE - max(jump.arc(kind, 35)[0] for kind in jump.CLASSES) + 1
    earlier, a = prelock.relaxed(early, FIRST, range(old_start, prelock.FIRST + 1), tiles)
    later, b = prelock.relaxed(stock, prelock.FIRST, range(prelock.FIRST + 1, prelock.LOCK + 1), tiles)
    assert a["qualifying_cohorts"] == direct_check["E310"]["exact"]["complete"]
    assert b["qualifying_cohorts"] == direct_check["E197"]["exact"]["complete"]
    baseline = {date - 1: row for date, row in before_launch.items()}
    baseline[prelock.FIRST] = {stock.motion: stock.x}
    budget = Budget(30_000_000, 150_000, 120)
    for date in range(prelock.FIRST + 1, 7592):
        baseline[date] = before_first(early, date, baseline[date - 1], budget, 0, needed)
    return baseline, earlier | later, dict(relaxed_advances=a["advances"] + b["advances"],
                                           ground_advances=budget.advances, E356_evidence_sha256=roof.digest(arch))


def remaining():
    result, context = model(True)
    stock, early, tiles, maxima, targets, _, _, _, _, before_launch, needed = context
    retained_path = OUT / "tight.json"
    retained = json.loads(retained_path.read_text())
    checked_fields = ("first_launches_completed", "first_interruption", "first_movement", "maximum_reland_states",
                      "necessary_gates", "latest_second_launch", "last_downward")
    for key in checked_fields:
        assert json.loads(json.dumps(result[key])) == retained[key], key
    assert result["first_interruption"] is None
    digest = sha256()
    for phase, rows in sorted(maxima.items()):
        for date, maximum in sorted(rows.items()):
            for motion, x in sorted(maximum.items()):
                digest.update(repr((phase, date, motion, x)).encode())
    completed = Counter((row["launch"], row["hold"], row["gate"]) for row in retained["second"]["reports"])
    original = Counter((launch, hold, launch + age - 1)
                       for (launch, _, _), groups in targets.items()
                       for (age, _), (hold, _, _, _) in groups.items())
    assert all(original[key] == count == 1 for key, count in completed.items())
    pending = {}
    for launch_key, groups in targets.items():
        launch = launch_key[0]
        if launch > 7592:
            continue
        outstanding = {key: row for key, row in groups.items() if (launch, row[0], launch + key[0] - 1) not in completed}
        if outstanding:
            pending[launch_key] = outstanding
    count = sum(map(len, pending.values()))
    assert count == result["earlier_relaxed"]["qualifying_cohorts"] - sum(completed.values()) == 153
    relaxed_count = (result["necessary_gates"]["advances"] + result["earlier_relaxed"]["advances"]
                     + result["compared_prior"]["relaxed_checks"])
    _, direct_needed, air_needed, refined = requirements(pending, max(0, relaxed_count - 4_000_000))
    baseline, covered, controls = earlier_controls(stock, early, tiles, needed, before_launch)
    assert relaxed_count + refined["advances"] + controls["relaxed_advances"] <= 12_000_000
    final = direct(early, maxima, pending, baseline, covered, tiles, direct_needed, air_needed,
                   earlier_spent=controls["ground_advances"])
    return dict(first_reland_sha256=digest.hexdigest(), retained_tight_sha256=roof.digest(retained_path),
                reconstructed_fields=list(checked_fields), reconstructed_first_advances=result["first_movement"]["advances"],
                extra_relaxed_and_backward=refined["advances"] + controls["relaxed_advances"],
                earlier_controls=controls, necessary_pending_count=count, second=final)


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


def remaining_report():
    path = OUT / "remaining.json"
    full = json.loads(path.read_text())
    assert roof.digest(OUT / "tight.json") == full["retained_tight_sha256"]
    descents = full.pop("second")
    rows = descents.pop("reports")
    successes = [row for row in rows if row.get("best") and row["best"][0] <= jump.MOUTH]
    descents.update(completed_cohorts=len(rows), new_gates=sum(row["admitted"] for row in rows),
                    distinct_launch_dates=sorted({row["launch"] for row in rows}), qualifying=successes)
    return dict(screen_sha256=roof.digest(path), **full, second=descents)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "report", "tight", "tight-report", "remaining", "remaining-report"))
    stage = parser.parse_args().stage
    if stage in ("screen", "tight"):
        result = screen(stage == "tight")
    elif stage == "remaining":
        result = remaining()
    elif stage == "remaining-report":
        result = remaining_report()
    else:
        result = report(OUT / ("tight.json" if stage == "tight-report" else "screen.json"))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
