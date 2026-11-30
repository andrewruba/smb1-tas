#!/usr/bin/env python3
"""Compare direct dry-jump descents from the verified 4-2 warp roof."""

import argparse
from collections import Counter, defaultdict
from functools import cache
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E350"
sys.path[:0] = [
    str(ROOT / "experiments/E313-four-two-postlock-falling-jump"),
    str(ROOT / "experiments/E342-four-two-roof-release-envelope"),
]
import descent
import envelope

LOCK = 7596
EDGE = envelope.EDGE
WALL = envelope.WALL
MOUTH = envelope.roof.MOUTH
DEADLINE = envelope.roof.DEADLINE
CAP = envelope.CAP
LAST_GATE = DEADLINE - (EDGE - MOUTH + CAP - 1) // CAP
FIRST_GATE = 7626
SLACK = 16
LIMIT, WIDTH = 45_000_000, 120_000
EXACT_LIMIT, EXACT_WIDTH = 35_000_000, 150_000
CLASSES = ((144, -5, 40, 25, 40), (96, -4, 30, 16, 24), (112, -4, 32, 0, 15))
corner, roof = envelope.corner, envelope.roof
GROUND_ARGS = tuple(dict.fromkeys(roof.input_class(raw, True, True) for raw in range(128)))
LAUNCH_ARGS = tuple(dict.fromkeys(roof.input_class(raw, True, False) for raw in range(128)))


def advance_vertical(y, speed, force, fraction, gravity):
    whole, fraction = divmod(fraction + force, 256)
    y += speed + whole
    whole, force = divmod(force + gravity, 256)
    speed += whole
    if speed >= 4 and force >= 128:
        speed, force = 4, 0
    return y, speed, force, fraction


def arc(kind, held):
    gravity, velocity, rise, _, _ = kind
    previous = (32, velocity, 0, 0)
    samples = []
    while previous[0] < 128:
        age = len(samples) + 1
        accelerating = rise if age <= held and previous[1] < 0 else gravity
        previous = advance_vertical(*previous, accelerating)
        samples.append(previous)
    gate_index = next(index for index, (y, speed, _, _) in enumerate(samples)
                      if y >= 32 and speed >= 0)
    assert 32 <= samples[gate_index][0] <= 36
    return gate_index + 1, tuple(samples)


def collision_signature(samples):
    return tuple(((y + 32) // 16, (y + 24) // 16, y // 16, y % 16 < 5, y >= 128) for y in samples)


def roof_control():
    root, _, check = descent.source()
    clean, tiles, _, _, wall_checks = envelope.verified_setup()
    assert root.x == envelope.roof.position(clean[LOCK]) == 882 * 16 + 1
    assert wall_checks["wall_projection"] > MOUTH / 16
    assert all(tiles[x // 16, 4] for x in range(864, 960, 16))
    assert all(not tiles[x // 16, row] for x in range(864, 993, 16) for row in (2, 3)
               if x < 992)
    for x in (960, 976):
        assert not tiles[x // 16, 4]
    assert LAST_GATE == 7652
    assert root.x + CAP * (FIRST_GATE - 1 - LOCK) < EDGE <= root.x + CAP * (FIRST_GATE - LOCK)
    # A gate-bound path cannot reach farther west and still cover the
    # sum of its outbound and inbound distances within the raw cap.
    minimum_x = (root.x + EDGE - CAP * (LAST_GATE - LOCK) + 1) // 2
    assert all(not descent.wall.solid(x, y) for x in range(minimum_x // 16, (WALL // 16) + 13)
               for y in (32, 48))
    late_holds = {}
    for kind in CLASSES:
        gravity, velocity, rise, _, _ = kind
        saturation = (-256 * velocity + rise - 1) // rise
        for held in range(33, saturation + 1):
            earliest_gate = LOCK + arc(kind, held)[0]
            assert earliest_gate > LAST_GATE
            late_holds[f"{gravity}/{held}"] = earliest_gate
    fresh = {}
    for case in ("falling-lip", "support"):
        folder = ROOT / f"local/experiments/E315/fceux-{case}-001"
        movie = ROOT / f"experiments/E315-four-two-short-hop-corner/candidates/{case}.fm2"
        samples, digest = descent.stairs.pinned(folder, movie, LOCK, 7666)
        poses = {frame: descent.stairs.pose(ram) for frame, ram in samples.items()}
        for frame in range(LOCK + 1, 7667):
            assert descent.warp_locked(samples[frame])
            assert descent.wall.step(poses[frame - 1], samples[frame][0x6FC]) == poses[frame], (case, frame)
        takeoff = next(f for f in range(LOCK + 1, 7667) if samples[f][0x6FC] & 128 and poses[f - 1].state == 0)
        held = next(f for f in range(takeoff, 7667) if not samples[f][0x6FC] & 128) - takeoff
        class_for_launch = next(kind for kind in CLASSES if kind[3] <= poses[takeoff - 1].motion[2] <= kind[4])
        date, vertical = arc(class_for_launch, held)
        for offset in range(date - 1):
            pose = poses[takeoff + offset]
            assert (pose.y, pose.vy, pose.force, pose.fraction) == vertical[offset], (case, offset)
        gate = poses[takeoff + date - 1]
        assert (gate.y, gate.vy) == (32, 0) if gate.state == 0 else (gate.y, gate.vy) == vertical[date - 1][:2]
        fresh[case] = dict(trace_sha256=digest, matched_updates=70, launch=takeoff, hold=held,
                           gate_frame=takeoff + date - 1, gate_x=gate.x / 16, gate_y=gate.y,
                           gate_airborne=bool(gate.state))
    return root, tiles, dict(parent=check, fresh_controls=fresh, wall_projection=wall_checks["wall_projection"],
                             first_gate=FIRST_GATE, last_gate=LAST_GATE, pre_gate_x_floor=minimum_x / 16,
                             additional_holds_after_deadline=late_holds)


def relaxed_ground(x, speed):
    ground = {LOCK: {speed: x}}
    for frame in range(LOCK + 1, LAST_GATE):
        following = {}
        for previous, at in ground[frame - 1].items():
            for raw in envelope.ground_choices(previous):
                moved = min(at + raw, EDGE - 1)
                following[raw] = max(following.get(raw, 0), moved)
        ground[frame] = following
    return ground


@cache
def sky_options(raw):
    cap = CAP if abs(raw) >= 25 else envelope.AIR_CAP
    return range(max(-cap, raw - 2), min(cap, raw + 2) + 1)


def gate_limits(ground, launch, age, low, high):
    states = {v: x for v, x in ground[launch - 1].items() if low <= abs(v) <= high}
    for _ in range(age):
        next_states = {}
        for speed, x in states.items():
            for raw in sky_options(speed):
                next_states[raw] = max(next_states.get(raw, 0), x + raw)
        states = next_states
    return states


@cache
def free_return(current, air, ground, open_to_east):
    raw = current if open_to_east else min(0, current)
    west_cap = CAP if raw < -24 else 24
    distance = 0
    for _ in range(air):
        if raw > 2:
            raw -= 2
            distance += raw
            continue
        raw = max(-west_cap, raw - 2)
        distance += min(-16, raw)
    return distance + envelope.return_allowance(raw, ground)


def viable(frame, x, speed, remaining, slack=SLACK):
    return_frame = frame + remaining
    if return_frame > DEADLINE:
        return False
    return x + free_return(speed, remaining, DEADLINE - return_frame, x >= EDGE) <= MOUTH + slack


def profile_groups(ground):
    prepared = {}
    departures = {}
    counts = Counter()
    for kind in CLASSES:
        gravity, _, _, low, high = kind
        for held in range(1, 33):
            age, samples = arc(kind, held)
            later = tuple(y for y, *_ in samples[age:])
            signature = collision_signature(later)
            roots = prepared.setdefault(signature, (later, {}))[1]
            for launch in range(max(LOCK + 1, FIRST_GATE - age + 1), LAST_GATE - age + 2):
                frame = launch + age - 1
                if not (FIRST_GATE <= frame <= LAST_GATE):
                    continue
                key = launch, age, low, high
                if key not in departures:
                    departures[key] = gate_limits(ground, *key)
                for speed, upper in departures[key].items():
                    upper = min(upper, WALL - 1)
                    if upper < EDGE:
                        continue
                    counts["position_date_pairs"] += upper - EDGE + 1
                    for x in range(EDGE, upper + 1):
                        if not viable(frame, x, speed, len(later)):
                            continue
                        counts["admitted_date_pairs"] += 1
                        root = x, speed
                        saved = roots.get(root)
                        candidate = (frame, launch, gravity, held)
                        if saved is None or candidate < saved:
                            roots[root] = candidate
    return prepared, counts


@cache
def projected(frame, x, raw):
    return x + envelope.return_allowance(raw, DEADLINE - frame)


def screen_profile(samples, roots, tiles, budget):
    active = {state: (info, state) for state, info in roots.items()}
    totals = Counter(peak=len(active))
    best = {}
    passes = {}
    layers = []
    for elapsed, y in enumerate(samples, 1):
        layers.append(active)
        following = {}
        for (x, speed), (start, gate) in active.items():
            frame = start[0] + elapsed
            if frame > DEADLINE:
                continue
            for raw in sky_options(speed):
                if totals["advances"] == budget or len(following) >= WIDTH:
                    totals["interrupted"] = elapsed
                    break
                totals["advances"] += 1
                for moved, new_speed, contact in envelope.collision(x + raw, raw, y, tiles):
                    if contact in ("roof", "wall"):
                        continue
                    if contact == "air":
                        if not viable(frame, moved, new_speed, len(samples) - elapsed):
                            continue
                        state = moved, new_speed
                        history = start, gate
                        if state not in following or history < following[state]:
                            following[state] = history
                        continue
                    total_x = projected(frame, moved, new_speed)
                    entry = dict(projected_x=total_x / 16, frame=frame, x=moved / 16,
                                 raw=new_speed, gate_frame=start[0], gate_x=gate[0] / 16,
                                 gate_raw=gate[1], launch=start[1], gravity=start[2], hold=start[3])
                    totals[contact] += 1
                    if contact not in best or total_x < round(best[contact]["projected_x"] * 16):
                        best[contact] = entry
                    if total_x <= MOUTH:
                        passes.setdefault(start, entry)
            if totals["interrupted"]:
                break
        totals["peak"] = max(totals["peak"], len(following))
        active = following
        if totals["interrupted"] or not active:
            break
    root_bounds = {}
    if passes and not totals["interrupted"]:
        future = {}
        for elapsed, active_layer in reversed(list(enumerate(layers, 1))):
            frame = FIRST_GATE + elapsed
            y = samples[elapsed - 1]
            earlier = {}
            for x, speed in active_layer:
                lower = None
                for raw in sky_options(speed):
                    if totals["advances"] == budget:
                        totals["interrupted"] = -elapsed
                        break
                    totals["advances"] += 1
                    for moved, new_speed, contact in envelope.collision(x + raw, raw, y, tiles):
                        if contact in ("roof", "wall"):
                            continue
                        elif contact == "air":
                            projection = future.get((moved, new_speed))
                        else:
                            projection = projected(frame, moved, new_speed)
                        if projection is not None and (lower is None or projection < lower):
                            lower = projection
                if totals["interrupted"]:
                    break
                if lower is not None:
                    earlier[x, speed] = lower
            if totals["interrupted"]:
                break
            future = earlier
        if not totals["interrupted"]:
            root_bounds = {state: value for state, value in future.items()
                           if value + (roots[state][0] - FIRST_GATE) * CAP <= MOUTH}
            assert root_bounds
    return dict(totals, best=best, qualifying_roots=len(passes), gate_bounds=sorted(root_bounds.items()),
                leads=sorted(passes.values(), key=lambda row: row["projected_x"])[:8])


def screen(root, tiles):
    groups, counts = profile_groups(relaxed_ground(root.x, root.motion[0]))
    reports = []
    moved = 0
    groups = sorted(groups.values(), key=lambda pair: -len(pair[1]))
    for samples, roots in groups:
        if not roots:
            continue
        result = screen_profile(samples, roots, tiles, LIMIT - moved)
        moved += result.get("advances", 0)
        reports.append(dict(gate_roots=len(roots), fall_samples=list(samples), **result))
        if result.get("interrupted"):
            break
    return dict(vertical_profiles=len(groups), admitted_profiles=sum(bool(roots) for _, roots in groups),
                complete_profiles=sum(not result.get("interrupted") for result in reports), advances=moved,
                counts=counts, reports=reports)


def gate_cohorts(screened, ground):
    selected = {collision_signature(report["fall_samples"]): report["gate_bounds"]
                for report in screened["reports"] if report["gate_bounds"]}
    cohorts = defaultdict(dict)
    for kind in CLASSES:
        gravity, _, _, low, high = kind
        for held in range(1, 33):
            age, samples = arc(kind, held)
            signature = collision_signature(tuple(y for y, *_ in samples[age:]))
            if signature not in selected:
                continue
            assert DEADLINE - LAST_GATE - len(signature) >= 20
            for launch in range(max(LOCK + 1, FIRST_GATE - age + 1), LAST_GATE - age + 2):
                gate = launch + age - 1
                key = launch, low, high
                offset = (gate - FIRST_GATE) * CAP
                targets = [(x, speed) for (x, speed), at in selected[signature]
                           if at + offset <= MOUTH]
                if not targets:
                    continue
                upper = gate_limits(ground, launch, age, low, high)
                allowed = tuple((x, speed) for x, speed in targets if x <= upper.get(speed, 0))
                if allowed:
                    # Equivalent collision suffixes share an exact horizontal gate.
                    cohorts[key][age, signature] = held, gravity, samples[age - 1], allowed
    return cohorts


class Budget:
    def __init__(self):
        self.counts = Counter()
        self.peak = Counter()
        self.advances = 0
        self.stage = None

    def move(self):
        self.advances += 1
        self.counts[self.stage] += 1
        if self.advances > EXACT_LIMIT:
            raise RuntimeError("exact movement budget reached")

    def layer(self, states):
        self.peak[self.stage] = max(self.peak[self.stage], len(states))
        if len(states) > EXACT_WIDTH:
            raise RuntimeError("exact layer width reached")


@cache
def ground_moves(motion):
    return tuple(set(roof.advance(motion, args) for args in GROUND_ARGS))


@cache
def launch_moves(motion):
    return tuple({(*roof.advance(motion, args)[:6], 0) for args in LAUNCH_ARGS})


@cache
def sky_moves(motion):
    return tuple(set(corner.lateral(motion, raw, 255) for raw in range(4)))


def ground_maxima(root, last, budget):
    budget.stage = "ground"
    layers = {LOCK: {root.motion: root.x}}
    for frame in range(LOCK + 1, last + 1):
        following = {}
        for motion, x in layers[frame - 1].items():
            for moved in ground_moves(motion):
                budget.move()
                # Retain a maximum only. Clipping at the edge grants every
                # smaller position, including holes in the reachable set.
                candidate = min(x + moved[0], EDGE - 1)
                if candidate > following.get(moved, 0):
                    following[moved] = candidate
        budget.layer(following)
        layers[frame] = following
    return layers


def exact_gate_maxima(ground, ages, low, high, budget):
    budget.stage = "launch"
    at_age = {}
    frontier = {}
    for motion, x in ground.items():
        if not low <= motion[2] <= high:
            continue
        for moved in launch_moves(motion):
            budget.move()
            frontier[moved] = max(frontier.get(moved, 0), x + moved[0])
    budget.layer(frontier)
    budget.stage = "ascent"
    last = max(ages)
    if 1 in ages:
        at_age[1] = frontier
    for age in range(2, last + 1):
        following = {}
        for motion, x in frontier.items():
            if x + (last - age + 1) * CAP < EDGE:
                continue
            for moved in sky_moves(motion):
                budget.move()
                candidate = x + moved[0]
                if candidate > following.get(moved, 0):
                    following[moved] = candidate
        budget.layer(following)
        frontier = following
        if age in ages:
            at_age[age] = frontier
    return at_age


def compare_gates(maxima, targets):
    positions_by_speed = defaultdict(list)
    for x, speed in targets:
        positions_by_speed[speed].append(x)
    return {(x, motion) for motion, upper in maxima.items() for x in positions_by_speed[motion[0]] if x <= upper}


def exact_drop(gates, gate, vertical, gravity, remaining, tiles, budget):
    budget.stage = "descent"
    active = {(x, h, 1, *vertical, 255) for x, h in gates}
    budget.layer(active)
    best = None
    supports = bypasses = 0
    for depth in range(1, remaining + 1):
        date = gate + depth
        following = set()
        for state in active:
            for raw in range(4):
                budget.move()
                if state[0] + corner.lateral(state[1], raw, state[-1])[0] >= WALL:
                    continue
                moved = corner.step(state, raw, tiles, gravity)
                assert moved is not None, (depth, state, raw)
                x, h, player_state, y, *_ = moved
                if not player_state and y == 32:
                    continue
                if y >= 128:
                    supports += not player_state
                    bypasses += bool(player_state)
                    entry = (projected(date, x, h[0]), date, x, h[0], bool(player_state))
                    if best is None or entry < best:
                        best = entry
                elif viable(date, x, h[0], remaining - depth, 0):
                    following.add(moved)
        budget.layer(following)
        active = following
        if not active:
            break
    return best, supports, bypasses


def exact(root, tiles, screened):
    assert len(screened["reports"]) == screened["complete_profiles"]
    relaxed = relaxed_ground(root.x, root.motion[0])
    cohorts = gate_cohorts(screened, relaxed)
    budget = Budget()
    reports = []
    try:
        ground = ground_maxima(root, max(launch for launch, *_ in cohorts) - 1, budget)
        for (launch, low, high), groups in sorted(cohorts.items()):
            maxima = exact_gate_maxima(ground[launch - 1], {age for age, _ in groups}, low, high, budget)
            for (age, signature), (hold, gravity, vertical, targets) in sorted(groups.items()):
                gate = launch + age - 1
                admitted = compare_gates(maxima[age], targets)
                report = dict(launch=launch, hold=hold, gate_frame=gate, gate_y=vertical[0],
                              gravity=gravity, relaxed_gates=len(targets), exact_phase_gates=len(admitted))
                if admitted:
                    best, support, bypass = exact_drop(admitted, gate, vertical, gravity, len(signature), tiles, budget)
                    report.update(best=best, supports=support, bypasses=bypass)
                reports.append(report)
    except RuntimeError as interrupted:
        return dict(cohorts=sum(map(len, cohorts.values())), completed=len(reports), reports=reports,
                    advances=budget.counts, peaks=budget.peak, interrupted=str(interrupted), stage=budget.stage)
    return dict(cohorts=len(reports), completed=len(reports), reports=reports,
                advances=budget.counts, peaks=budget.peak, interrupted=None)


def evidence_report(controls):
    relaxed_path = OUT / "relaxed-bounds.json"
    exact_path = OUT / "exact.json"
    relaxed = json.loads(relaxed_path.read_text())
    finished = json.loads(exact_path.read_text())
    assert relaxed["controls"] == finished["controls"] == controls
    screened = relaxed["screen"]
    checked = finished["exact"]
    profiles = screened["reports"]
    cohorts = checked["reports"]
    positive = [profile for profile in profiles if profile["gate_bounds"]]
    best = min((row for profile in positive for row in profile["best"].values()),
               key=lambda row: (row["projected_x"], row["frame"], row["launch"]))
    return dict(controls=controls,
                relaxed=dict(sha256=roof.digest(relaxed_path),
                             vertical_choices=32 * len(CLASSES), vertical_profiles=screened["vertical_profiles"],
                             admitted_profiles=screened["admitted_profiles"],
                             completed_profiles=screened["complete_profiles"],
                             positive_profiles=len(positive), advances=screened["advances"],
                             gate_pairs_by_positive_profile=[len(profile["gate_bounds"]) for profile in positive],
                             best=best),
                exact=dict(sha256=roof.digest(exact_path),
                           **{key: value for key, value in checked.items() if key != "reports"},
                           admitted_cohorts=sum(bool(row["exact_phase_gates"]) for row in cohorts),
                           exact_phase_gates=sum(row["exact_phase_gates"] for row in cohorts),
                           qualified_supports=sum(row.get("supports", 0) for row in cohorts),
                           qualified_bypasses=sum(row.get("bypasses", 0) for row in cohorts),
                           first_launch=min(row["launch"] for row in cohorts),
                           last_launch=max(row["launch"] for row in cohorts),
                           first_gate=min(row["gate_frame"] for row in cohorts),
                           last_gate=max(row["gate_frame"] for row in cohorts)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "exact", "report"))
    stage = parser.parse_args().stage
    root, tiles, controls = roof_control()
    evidence = dict(controls=controls)
    if stage == "screen":
        evidence["screen"] = screen(root, tiles)
    elif stage == "exact":
        saved = json.loads((OUT / "relaxed-bounds.json").read_text())
        assert saved["controls"] == controls
        evidence["exact"] = exact(root, tiles, saved["screen"])
    elif stage == "report":
        evidence = evidence_report(controls)
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
