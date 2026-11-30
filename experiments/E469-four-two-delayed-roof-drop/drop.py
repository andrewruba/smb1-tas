#!/usr/bin/env python3
"""Check changed NES warp-roof drop heights from measured A8 relands."""

import importlib.util
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E430 = HERE.parent / "E430-four-two-a8-cap-phase-union"
spec = importlib.util.spec_from_file_location("coasts", E430 / "coast_union.py")
coasts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(coasts)
prior, jump, stairs, floor = coasts.prior, coasts.jump, coasts.stairs, coasts.floor
prelock = prior.prelock
LAND, FIRST, LATER = 7578, 7579, 7580
HOLDS = {FIRST: range(24, 30), LATER: range(24, 33)}
OUT = ROOT / "local/experiments/E469"


def sources():
    base, base_proof = coasts.baseline()
    observed = floor.load(E430 / "evidence.json")
    proof = observed["observation"]
    controls, tiles, terrain = prelock.controls()
    assert controls.y == 32
    runner_dir = coasts.OUT / "coasts-001"
    run = floor.load(runner_dir / "run.json")
    traces = runner_dir / "trace.csv"
    assert floor.digest(traces) == proof["native_trace_sha256"] == run["outputs_sha256"]["trace.csv"]
    assert stairs.trace(traces, coasts.FIRST, LAND, "baseline") == base
    poses = {100: stairs.pose(base[LAND])}
    for n, speed_force in coasts.COASTS.items():
        case = f"coast-{n}"
        movie = runner_dir / "candidates" / f"{case}.fm2"
        rows = stairs.trace(traces, coasts.FIRST, LAND, case)
        assert floor.digest(movie) == run["candidate_sha256"][movie.name] == proof["phases"][str(speed_force)]["movie_sha256"]
        floor.compare_control(rows)
        pose = stairs.pose(rows[LAND])
        assert pose == poses[100]._replace(motion=(40, speed_force, 40, 2, 1, True, 0))
        if speed_force == 236:
            kept = E430 / "candidates/coast-force-236.fm2"
            replay, checker = stairs.pinned(coasts.OUT / "fceux-representative-001", kept, coasts.FIRST, LAND)
            assert floor.digest(kept) == floor.digest(movie) and replay == rows
            assert checker == observed["representative"]["trace_sha256"]
        poses[speed_force] = pose

    earliest = HERE.parent / "E131-four-two-interleaved-roof-turn"
    early_movie = earliest / "candidates/earlier-clean-drop.fm2"
    archive = ROOT / "local/experiments/E131/fceux-early-001"
    early, early_sha = stairs.pinned(archive, early_movie, 7654, 7660)
    e131 = floor.load(earliest / "evidence.json")["replays"]["early"]
    assert (early_sha, floor.digest(early_movie)) == (e131["trace_sha256"], e131["hashes"]["movie"])
    fall = {f: stairs.pose(ram) for f, ram in early.items()}
    assert (fall[7657].x / 16, fall[7657].y, fall[7657].state, fall[7657].motion[0]) == (944.0625, 128, 0, -24)
    assert all(stairs.wall.step(fall[f - 1], early[f][0x6fc]) == fall[f] for f in range(7655, 7658))
    return poses, tiles, dict(base=base_proof, E430_trace_sha256=proof["native_trace_sha256"],
                              matched_force_236_trace_sha256=observed["representative"]["trace_sha256"],
                              e122=terrain, e131_trace_sha256=early_sha)


def hypotheses(start, tiles, holds):
    # Construct the broad arithmetic gate from the actual cap reland;
    # retain only the stated running launch dates and held A windows.
    options, receipt = prelock.relaxed(start, LAND, tuple(holds), tiles)
    assert receipt["advances"] <= 8_000_000
    assert not receipt["interrupted"]
    cells = {launch: {key: row for key, row in options.get((launch, 25, 40), {}).items() if row[0] in holds[launch]}
             for launch in holds}
    return cells, receipt


def compare(cells, launches, tiles, work, spent):
    evidence, incomplete = [], None
    try:
        for launch, ground in launches.items():
            cohort = cells[launch]
            if not cohort:
                continue
            coasts.relay.a6.earlier.LAND = launch - 1
            _, minima, back = coasts.relay.a6.earlier.required(cohort, spent)
            spent += back["advances"]
            advance = prior.bounded_gate_maxima(ground, {age for age, _ in cohort}, 25, 40, work, minima)
            for (age, signature), (hold, gravity, vertical, targets) in sorted(cohort.items(), key=lambda row: row[1][0]):
                frame = launch + age - 1
                eligible = jump.compare_gates(advance[age], targets)
                exact_positions = sum(advance[age][motion] == x for x, motion in eligible)
                best, support, bypass = jump.exact_drop(eligible, frame, vertical, gravity, len(signature), tiles, work)
                evidence.append(dict(launch=launch, hold=hold, gate=frame, vertical=vertical,
                                     relaxed_gate_pairs=len(targets), admitted=len(eligible),
                                     maximum_positions=exact_positions, first_pipe_supports=support,
                                     bypasses=bypass, best=best))
                print(f"{launch} A{hold}: gate {frame}, exact phases {len(eligible)}, best {best}",
                      file=sys.stderr, flush=True)
    except prior.prelock.direct.LimitReached as error:
        incomplete = dict(launch=launch, stage=work.stage, reason=str(error))
    return evidence, spent, incomplete


def run():
    poses, tiles, control = sources()
    root = poses[100]
    assert (root.x, root.y, root.state, root.previous_a) == (13393, 32, 0, False)
    cells, relaxed = hypotheses(root, tiles, HOLDS)
    phases = {pose.motion: pose.x for pose in poses.values()}
    after = {}
    work = prior.Budget(8_000_000, 150_000, 120)
    work.stage = "extra_ground_update"
    for motion, x in phases.items():
        for candidate in jump.ground_moves(motion):
            work.move()
            after[candidate] = max(after.get(candidate, 0), x + candidate[0])
    work.layer(after)
    launches = {FIRST: phases, LATER: after}
    evidence, spent, incomplete = compare(cells, launches, tiles, work, relaxed["advances"])
    diagnostic = None
    if incomplete is None and not any(row["best"] for row in evidence):
        before = jump.MOUTH
        jump.MOUTH += 4 * 16
        try:
            near, near_relaxed = hypotheses(root, tiles, {launch: (29,) for launch in HOLDS})
            closest, spent, stopped = compare(near, launches, tiles, work, spent + near_relaxed["advances"])
            diagnostic = dict(projected_x_limit=jump.MOUTH / 16, comparisons=closest, incomplete=stopped)
        finally:
            jump.MOUTH = before
    assert spent <= 8_000_000
    return dict(controls=control, phases=sorted(poses), launch_counts={FIRST: len(phases), LATER: len(after)},
                relaxed_receipt=relaxed, backward_plus_relaxed_checks=spent,
                exact=work.receipt(), comparisons=evidence, incomplete=incomplete, diagnostic=diagnostic)


if __name__ == "__main__":
    report = run()
    OUT.mkdir(parents=True, exist_ok=True)
    data = json.dumps(report, indent=2) + "\n"
    (OUT / "report.json").write_text(data)
    sys.stdout.write(data)
