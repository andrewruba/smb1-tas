#!/usr/bin/env python3
"""Compare early running hops from the pinned left-facing 4-2 roof start."""

from collections import defaultdict
import importlib.util
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "experiments"
LOCAL = ROOT / "local/experiments"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


prior_hops = module("ordinary_roof_hops", EXP / "E374-four-two-earlier-first-hop-relands/early.py")
start_model = module("pinned_left_roof", EXP / "E402-four-two-left-facing-zero-roof/left_roof.py")
jump = prior_hops.jump
stairs = start_model.stairs
FIRST, LAST_LAUNCH = prior_hops.FIRST, prior_hops.END_LAUNCH
PHASES = (0, 248)


def authenticated_case(experiment, folder, movie, first, last, fields):
    source = EXP / experiment
    archive = LOCAL / experiment.split("-")[0] / folder
    evidence = json.loads((source / "evidence.json").read_text())["observation"]
    path = source / "candidates" / movie
    samples, trace = stairs.pinned(archive, path, first, last)
    movie_sha, trace_sha = fields
    assert start_model.floor.digest(path) == evidence[movie_sha] and trace == evidence[trace_sha]
    return samples, evidence, dict(movie_sha256=evidence[movie_sha], trace_sha256=trace)


def roots_and_controls():
    frames, observation, root_receipt = authenticated_case(
        "E402-four-two-left-facing-zero-roof", "fceux-left-b-001", "left-facing-zero-roof.fm2", 7534, FIRST,
        ("changed_movie_sha256", "changed_trace_sha256"))
    start = stairs.pose(frames[FIRST])
    assert (start.x, start.y, start.state, start.fraction) == (757 * 16 + 1, 32, 0, 56)
    assert start.motion == (40, 164, 40, 2, 1, True, 0) and not start.previous_a
    terrain = stairs.setup_terrain()
    assert terrain == observation["terrain_sha256"]
    prepared = json.loads((EXP / "E402-four-two-left-facing-zero-roof/evidence.json").read_text())
    phases = {int(force) for force in prepared["paths"]}
    assert phases == set(range(0, 256, 4))
    result = {"E402": dict(root_receipt, motion=start.motion, phases=len(phases), terrain_sha256=terrain)}
    holds = prior_hops.reland.landing_holds()
    for hold, phase, exp, movie, finish in (
            (1, 0, "E405-four-two-early-left-roof-reland", "early-left-reland.fm2", 7567),
            (2, 248, "E406-four-two-early-248-roof-reland", "early-left-248.fm2", 7569)):
        replay, _, receipt = authenticated_case(exp, "fceux-reland-001", movie, FIRST, finish,
                                                ("movie_sha256", "trace_sha256"))
        assert replay[FIRST] == frames[FIRST]
        assert holds[finish - FIRST][phase]
        for date in range(FIRST + 1, finish + 1):
            before, current = stairs.pose(replay[date - 1]), stairs.pose(replay[date])
            available = jump.launch_moves(before.motion) if date == FIRST + 1 else jump.sky_moves(before.motion)
            assert current.motion in available
            assert stairs.wall.step(before, replay[date][0x6FC]) == current
        measured = stairs.pose(replay[finish])
        assert measured.state == 0 and measured.y == 32
        result[exp[:4]] = dict(receipt, hold=hold, reland=finish, motion=measured.motion, fraction=measured.fraction,
                               phase=phase, matched_updates=finish - FIRST)
    return start, phases, result


def first_roof_hops(start, phases, needed):
    holds = prior_hops.reland.landing_holds()
    budget = prior_hops.Budget(32_000_000, 180_000, 120)
    ground = {(start.motion[0], force, *start.motion[2:]): start.x for force in sorted(phases)}
    maxima = {phase: defaultdict(dict) for phase in PHASES}
    finished, interrupted = [], None
    try:
        for launch in range(FIRST + 1, LAST_LAUNCH + 1):
            air = {}
            budget.stage = "takeoff"
            for motion, x in ground.items():
                if motion[2] < 25:
                    continue
                for after in jump.launch_moves(motion):
                    budget.move()
                    moved = x + after[0]
                    if moved >= needed[launch].get(after[0], jump.EDGE) and moved > air.get(after, 0):
                        air[after] = moved
            budget.stage = "first_air"
            for date in range(launch + 1, min(7632, launch + max(holds))):
                following = {}
                for motion, x in air.items():
                    for after in jump.sky_moves(motion):
                        budget.move()
                        moved = x + after[0]
                        if moved >= needed[date].get(after[0], jump.EDGE) and moved > following.get(after, 0):
                            following[after] = moved
                budget.layer(following)
                air = following
                if not air:
                    break
                for phase in holds.get(date - launch + 1, {}):
                    if date >= max(prior_hops.ORDINARY_DATES[phase]):
                        continue
                    arrivals = maxima[phase][date]
                    for motion, x in air.items():
                        if x >= prior_hops.WEST:
                            arrivals[motion] = max(arrivals.get(motion, 0), min(x, jump.EDGE - 1))
            ground = prior_hops.before_first(start, launch, ground, budget, 0, needed)
            finished.append(launch)
            if launch % 5 == 0 or launch == LAST_LAUNCH:
                print(f"First jump {launch}: {budget.advances:,} moves", file=sys.stderr, flush=True)
    except prior_hops.prelock.direct.LimitReached as error:
        interrupted = dict(launch=launch, stage=budget.stage, limit=str(error))
    return maxima, dict(**budget.receipt(), completed_launches=finished, interrupted=interrupted)


def ordinary_requirements():
    receipt_path = Path(prior_hops.reland.turn.__file__).with_name("evidence.json")
    receipt = json.loads(receipt_path.read_text())["phases"]
    starts = defaultdict(dict)
    for phase, dates in prior_hops.ORDINARY_DATES.items():
        for date in dates:
            records = receipt[str(phase)]["exact_qualifying_release_states"][str(date)]
            for x, raw in records["release_position_speed_pairs"]:
                prior_hops.new_minima(starts[date], {raw: round(x * 16)})
    parent = prior_hops.predecessors(jump.envelope.ground_choices)
    budget = prior_hops.Budget(1_500_000, 120_000, 120)
    budget.stage = "backward_ordinary"
    needed = prior_hops.earlier_minima(starts, parent, budget)
    return needed, budget.receipt()


def compare():
    start, phases, pins = roots_and_controls()
    needed, backwards = ordinary_requirements()
    assert backwards["advances"] <= 1_500_000
    maxima, first = first_roof_hops(start, phases, needed)
    assert maxima[0][7567][(40, 68, 40, 2, 1, True, 0)] == round(809.5625 * 16)
    assert maxima[248][7569][(40, 212, 40, 2, 1, True, 0)] == round(814.5625 * 16)
    prior, tiles, pinned_geometry = prior_hops.first.prelock.controls()
    assert prior.fraction == 248
    stock, stock_pin = prior_hops.first.support()
    assert (stock.x, stock.state, stock.y) == (start.x, start.state, start.y)
    # Use the old completed east-facing control for overlap, not the
    # new left-facing root with a different vertical signature.
    ordinary = prior_hops.ordinary(stock, maxima, tiles)
    sizes = {phase: {date: len(states) for date, states in sorted(maxima[phase].items())} for phase in PHASES}
    return dict(checked_controls=pins, roof_controls=pinned_geometry, prior_ordinary_root=stock_pin,
                backward=backwards, first=first, reland_states_by_date=sizes, ordinary=ordinary)


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
