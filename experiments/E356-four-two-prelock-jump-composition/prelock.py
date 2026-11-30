#!/usr/bin/env python3
"""Compare fresh 4-2 roof jumps before scroll lock using ordinary input movement."""

import argparse
from collections import defaultdict
import importlib.util
import json
from pathlib import Path
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E356"
FIRST, LOCK = 7584, 7596
EARLY = 7546
RELAXED_LIMIT = 8_000_000


def previous_module(name, experiment, file):
    path = ROOT / "experiments" / experiment / file
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


direct = previous_module("prelock_direct", "E355-four-two-direct-jump-movement-phases", "phases.py")
reland = previous_module("prelock_reland", "E354-four-two-running-roof-reland", "reland.py")
jump, turn = direct.jump, direct.turn
stairs, wall = jump.descent.stairs, jump.descent.wall
roof = jump.roof


def control(folder, movie, first, last):
    samples, trace_sha = stairs.pinned(folder, movie, first, last)
    poses = {date: stairs.pose(sample) for date, sample in samples.items()}
    for date in range(first + 1, last + 1):
        assert wall.step(poses[date - 1], samples[date][0x6FC]) == poses[date], (movie, date)
    return samples, poses, trace_sha


def controls():
    locked, tiles, evidence = jump.roof_control()
    stock, stock_poses, stock_sha = control(roof.CONTROL, roof.MOVIE, FIRST, 7660)
    source = ROOT / "experiments/E197-four-two-preactivation-roof-hop"
    reference = json.loads((source / "evidence.json").read_text())["pinned_replay"]
    movie = source / "candidates/prelock-pipe-support.fm2"
    changed, changed_poses, changed_sha = control(ROOT / "local/experiments/E197/fceux-prelock-pipe-support-001",
                                                movie, FIRST, 7660)
    assert reference["trace_sha256"] == changed_sha and reference["movie_sha256"] == roof.digest(movie)
    assert stock[FIRST] == changed[FIRST]
    root = stock_poses[FIRST]
    assert (root.x, root.y, root.state, root.motion, root.previous_a) == (
        852 * 16 + 1, 32, 0, (40, 152, 40, 1, 1, True, 10), False)
    assert root.x + jump.CAP * (LOCK - FIRST) == locked.x
    for samples in (stock, changed):
        assert (samples[FIRST][0x6D6], samples[FIRST][0x71A] * 256 + samples[FIRST][0x71C]) == (0, 740)
        assert (samples[LOCK][0x6D6], samples[LOCK][0x71A] * 256 + samples[LOCK][0x71C]) == (6, 770)
    support = changed_poses[7656]
    assert (support.x, support.y, support.state, support.motion[0]) == (951 * 16 + 8, 128, 0, -14)
    return root, tiles, dict(E350=evidence, unchanged_trace_sha256=stock_sha, changed_trace_sha256=changed_sha,
                             prelock_updates_matched=2 * (7660 - FIRST), E197_support_x=support.x / 16)


def earlier_control():
    source = ROOT / "experiments/E310-four-two-early-main-roof"
    movie = source / "candidates/early-main-roof.fm2"
    _, poses, trace = control(ROOT / "local/experiments/E310/fceux-pilot-001", movie, EARLY, 7600)
    root = poses[EARLY]
    assert (root.x, root.y, root.state, root.motion[0]) == (757 * 16 + 1, 32, 0, 40)
    assert root.x + jump.CAP * (FIRST - EARLY) == 852 * 16 + 1
    return root, dict(trace_sha256=trace, movie_sha256=roof.digest(movie), checks=7600 - EARLY)


def relaxed_ground(root, first, last):
    layers = {first: {root.motion[0]: root.x}}
    for date in range(first + 1, last):
        following = {}
        for speed, x in layers[date - 1].items():
            for moved in jump.envelope.ground_choices(speed):
                candidate = min(x + moved, jump.EDGE - 1)
                if candidate > following.get(moved, 0):
                    following[moved] = candidate
        layers[date] = following
    return layers


def profile_inputs(root, first, launches):
    profiles, limit_cache = {}, {}
    layers = relaxed_ground(root, first, max(launches))
    floor = (root.x + jump.EDGE - jump.CAP * (jump.LAST_GATE - first) + 1) // 2
    assert all(not wall.solid(x, y) for x in range(floor // 16, jump.WALL // 16 + 13) for y in (32, 48))
    schedules = 0
    for kind in jump.CLASSES:
        gravity, start_vy, rise, low, high = kind
        longest = (-256 * start_vy + rise - 1) // rise
        schedules += longest
        for hold in range(1, longest + 1):
            age, arc = jump.arc(kind, hold)
            later = tuple(y for y, *_ in arc[age:])
            signature = jump.collision_signature(later)
            _, roots, inputs = profiles.setdefault(signature, (later, {}, {}))
            for launch in launches:
                gate = launch + age - 1
                if not jump.FIRST_GATE <= gate <= jump.LAST_GATE:
                    continue
                key = launch, age, low, high
                if key not in limit_cache:
                    limit_cache[key] = jump.gate_limits(layers, launch, age, low, high)
                limits = limit_cache[key]
                admitted = False
                for speed, upper in limits.items():
                    for x in range(jump.EDGE, min(upper, jump.WALL - 1) + 1):
                        if not jump.viable(gate, x, speed, len(later)):
                            continue
                        candidate = gate, launch, gravity, hold
                        if (x, speed) not in roots or candidate < roots[x, speed]:
                            roots[x, speed] = candidate
                        admitted = True
                if admitted:
                    inputs[key] = hold, gravity, arc[age - 1], limits
    return profiles, schedules


def relaxed(root, first, launches, tiles):
    profiles, schedules = profile_inputs(root, first, launches)
    moves = 0
    reports, cohorts = [], defaultdict(dict)
    for signature, (samples, roots, inputs) in sorted(profiles.items(), key=lambda item: -len(item[1][1])):
        if not roots:
            continue
        report = jump.screen_profile(samples, roots, tiles, RELAXED_LIMIT - moves)
        moves += report["advances"]
        bounds = report.pop("gate_bounds")
        reports.append(dict(gate_pairs=len(bounds), fall_samples=list(samples), **report))
        if report.get("interrupted"):
            break
        if not bounds:
            continue
        assert jump.DEADLINE - jump.LAST_GATE - len(samples) >= 20
        for (launch, age, low, high), (hold, gravity, vertical, limits) in inputs.items():
            offset = (launch + age - 1 - jump.FIRST_GATE) * jump.CAP
            allowed = tuple((x, speed) for (x, speed), best in bounds
                            if best + offset <= jump.MOUTH and x <= limits.get(speed, 0))
            if allowed:
                cohorts[launch, low, high][age, signature] = hold, gravity, vertical, allowed
    return cohorts, dict(schedules=schedules, profiles=len(profiles), advances=moves, reports=reports,
                         qualifying_cohorts=sum(map(len, cohorts.values())),
                         interrupted=any(row.get("interrupted") for row in reports))


def exact_ground(root, start, through, budget):
    layers = {start: {root.motion: root.x}}
    budget.stage = "ground"
    for date in range(start + 1, through + 1):
        following = {}
        for motion, x in layers[date - 1].items():
            for after in jump.ground_moves(motion):
                budget.move()
                moved = min(x + after[0], jump.EDGE - 1)
                if moved > following.get(after, 0):
                    following[after] = moved
        budget.layer(following)
        layers[date] = following
    return layers


def exact(root, first, cohorts, tiles):
    budget = direct.Budget()
    rows = []
    stopped = launch = gate = None
    try:
        ground = exact_ground(root, first, max(date for date, *_ in cohorts) - 1, budget)
        for (launch, low, high), groups in sorted(cohorts.items()):
            gate = None
            gates = jump.exact_gate_maxima(ground[launch - 1], {age for age, _ in groups}, low, high, budget)
            for (age, signature), (hold, gravity, vertical, targets) in sorted(groups.items()):
                gate = launch + age - 1
                admitted = jump.compare_gates(gates[age], targets)
                row = dict(launch=launch, hold=hold, gate=gate, gravity=gravity, exact_gates=len(admitted))
                if admitted:
                    best, supports, bypasses = jump.exact_drop(admitted, gate, vertical, gravity, len(signature), tiles, budget)
                    row.update(best=best, supports=supports, bypasses=bypasses)
                rows.append(row)
                if row.get("best") and row["best"][0] <= jump.MOUTH:
                    print(f"Projected 7710 route: {row}", file=sys.stderr, flush=True)
            print(f"launch {launch}: {len(rows)} cohorts, {budget.advances:,} checks", file=sys.stderr, flush=True)
    except direct.LimitReached as error:
        stopped = dict(message=str(error), stage=budget.stage, launch=launch, gate=gate)
    return dict(advances=budget.advances, peak_by_stage=budget.peak, advances_by_stage=budget.counts,
                complete=len(rows), interrupted=stopped, reports=rows)


def direct_screen():
    root, tiles, checks = controls()
    first_cohorts, first_screen = relaxed(root, FIRST, range(FIRST + 1, LOCK + 1), tiles)
    print(f"E197 relaxed: {first_screen['qualifying_cohorts']} cohorts", file=sys.stderr, flush=True)
    compare = exact(root, FIRST, first_cohorts, tiles) if first_cohorts else None
    receipt = dict(controls=checks, E197=dict(relaxed=first_screen, exact=compare))
    if compare and any(row.get("best") and row["best"][0] <= jump.MOUTH for row in compare["reports"]):
        return receipt
    early, extra = earlier_control()
    earliest_age = max(jump.arc(kind, 35)[0] for kind in jump.CLASSES)
    earliest_launch = jump.FIRST_GATE - earliest_age + 1
    earlier_cohorts, earlier_screen = relaxed(early, EARLY, range(earliest_launch, FIRST + 1), tiles)
    print(f"E310 earlier relaxed: {earlier_screen['qualifying_cohorts']} cohorts", file=sys.stderr, flush=True)
    compare_earlier = exact(early, EARLY, earlier_cohorts, tiles) if earlier_cohorts else None
    receipt["E310"] = dict(control=extra, earliest_launch=earliest_launch, relaxed=earlier_screen, exact=compare_earlier)
    return receipt


class RelandBudget(reland.Budget):
    def __init__(self):
        super().__init__(42_000_000)
        self.end = monotonic() + 120

    def moves(self, stage, count):
        if self.total % 4096 < count and monotonic() >= self.end:
            raise reland.LimitReached(f"{stage} time limit")
        super().moves(stage, count)

    def layer(self, stage, following):
        if monotonic() >= self.end:
            raise reland.LimitReached(f"{stage} time limit")
        super().layer(stage, following)


def reland_screen():
    root, tiles, checks = controls()
    path = jump.envelope.OUT / "envelope.json"
    archived = json.loads(path.read_text())
    assert all(cohort["ground_from_lock"][phase]["qualifiers"] == cohort["profiles"][phase]["qualifiers"]
               for cohort in archived["cohorts"].values() for phase in ("0", "248"))
    assert archived["cohorts"]["7633"]["roots_at_7620"] == 820
    # Before a negative raw speed, grant the full grounded relation.
    # Even that allowance keeps an earlier eastward excursion short
    # of the lip when the reversing update must happen by 7631.
    predecessors = set(range(-40, 0))
    maxima = []
    for _ in range(7):
        predecessors = {speed for speed in range(-40, 41)
                        if any(moved in predecessors for moved in jump.envelope.ground_choices(speed))}
        maxima.append(max(predecessors))
    assert maxima == [10, 12, 14, 16, 18, 20, 22]
    ceiling = root.x + (reland.LAST_RELEASE - 1 - FIRST - len(maxima)) * jump.CAP + sum(maxima)
    assert ceiling / 16 == 956.5625 < jump.EDGE / 16
    targets, target_checks = reland.qualifying_falls(tiles)
    # The E354 module is loaded under a private name. Its frame origin
    # sets the index for controller masks and the relative reach bound.
    reland.LOCK = FIRST
    required = reland.backward_positions(root, targets)
    landing = reland.landing_holds()
    frontier = {(root.x, root.motion): reland.PathState(None, b"")}
    relands = defaultdict(dict)
    budget = RelandBudget()
    launches, matches, layers = [], [], []
    interrupted = None
    matched = 0
    try:
        for launch in range(FIRST + 1, LOCK + 1):
            counts = reland.hop(frontier, launch, landing, required, relands, budget)
            launches.append(dict(launch=launch, ground_roots=len(frontier), new_relands=counts))
            print(f"launch {launch}: {sum(counts.values())} new relands, {budget.total:,} checks", file=sys.stderr, flush=True)
            if launch < LOCK:
                frontier = reland.keep_ground(frontier, required[launch], budget, "pre_launch")
        matches, matched, layers = reland.post_landing(targets, relands, required, budget)
    except reland.LimitReached as error:
        interrupted = str(error)
    return dict(controls=checks, gates=target_checks, pre_reversal_x_ceiling=ceiling / 16,
                launches=launches, advances=budget.total, peak_by_stage=budget.peaks,
                advances_by_stage=budget.advances, matches=matches, matched=matched,
                interrupted=interrupted, post_land_layers=layers)


def report():
    direct_path, reland_path = OUT / "direct.json", OUT / "reland.json"
    jumps = json.loads(direct_path.read_text())
    landings = json.loads(reland_path.read_text())
    assert jumps["controls"] == landings["controls"] == controls()[-1]
    summaries = {}
    for source in ("E197", "E310"):
        if source not in jumps:
            continue
        screened = jumps[source]["relaxed"]
        solved = jumps[source]["exact"]
        summary = dict(relaxed={key: value for key, value in screened.items() if key != "reports"})
        if "control" in jumps[source]:
            summary["control"] = jumps[source]["control"]
            summary["earliest_relaxed_launch"] = jumps[source]["earliest_launch"]
        if solved is not None:
            reports = solved["reports"]
            summary["exact"] = {key: value for key, value in solved.items() if key != "reports"}
            summary["exact"].update(launch_dates=sorted({row["launch"] for row in reports}),
                                    admitted_cohorts=sum(bool(row["exact_gates"]) for row in reports),
                                    exact_gates=sum(row["exact_gates"] for row in reports),
                                    supports=sum(row.get("supports", 0) for row in reports),
                                    bypasses=sum(row.get("bypasses", 0) for row in reports),
                                    qualifying_cohorts=sum(bool(row.get("best")) and row["best"][0] <= jump.MOUTH
                                                           for row in reports))
        summaries[source] = summary
    by_phase = {phase: sum(row["new_relands"].get(phase, 0) for row in landings["launches"])
                for phase in ("0", "248")}
    gate_counts = {key: row["qualifying"] for key, row in landings["gates"]["cohorts"].items()}
    return dict(controls=jumps["controls"], direct_sha256=roof.digest(direct_path),
                direct=summaries, reland_sha256=roof.digest(reland_path),
                E197_reland=dict(advance_count=landings["advances"], peak_by_stage=landings["peak_by_stage"],
                                 advances_by_stage=landings["advances_by_stage"],
                                 launch_dates=[row["launch"] for row in landings["launches"]],
                                 interrupted=landings["interrupted"], matched=landings["matched"],
                                 gate_counts=gate_counts, reland_states=by_phase,
                                 pre_reversal_x_ceiling=landings["pre_reversal_x_ceiling"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("direct", "reland", "report"))
    stage = parser.parse_args().stage
    runners = {"direct": direct_screen, "reland": reland_screen, "report": report}
    print(json.dumps(runners[stage](), indent=2))


if __name__ == "__main__":
    main()
