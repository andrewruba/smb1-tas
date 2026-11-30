#!/usr/bin/env python3
"""Match one fresh running jump and roof reland to the verified 4-2 fall gates."""

import argparse
from collections import Counter, defaultdict
from functools import cache
import importlib.util
import json
from pathlib import Path
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E354"
sys.path.insert(0, str(ROOT / "experiments/E350-four-two-direct-roof-jumps"))
import jump

turn_path = ROOT / "experiments/E345-four-two-roof-turn-composition/turn.py"
turn_spec = importlib.util.spec_from_file_location("roof_turn_e345", turn_path)
turn = importlib.util.module_from_spec(turn_spec)
turn_spec.loader.exec_module(turn)

envelope, roof, corner = turn.envelope, turn.roof, turn.corner
LOCK, EDGE = turn.LOCK, roof.EDGE
LAST_RELEASE = 7631
ADVANCE_LIMIT, WIDTH_LIMIT = 42_000_000, 220_000
COHORTS = {0: (7630,), 248: (7630, 7631)}
LAUNCH = {roof.input_class(raw, True, False): raw for raw in turn.GROUND.values()}
PAD = tuple(bytes((raw,)) for raw in range(256))


class PathState(NamedTuple):
    source: str | None
    pads: bytes
    launch: int | None = None
    hold: int | None = None
    landing: int | None = None
    fraction: int | None = None

    def extend(self, raw):
        return self._replace(pads=self.pads + PAD[raw])


class LimitReached(Exception):
    pass


class Budget:
    def __init__(self, limit):
        self.limit = limit
        self.total = 0
        self.advances = Counter()
        self.peaks = Counter()

    def moves(self, stage, count):
        if self.total + count > self.limit:
            raise LimitReached(f"{stage} movement limit")
        self.total += count
        self.advances[stage] += count

    def layer(self, stage, following):
        width = len(following)
        self.peaks[stage] = max(self.peaks[stage], width)
        if width > WIDTH_LIMIT:
            raise LimitReached(f"{stage} width limit")


@cache
def takeoff_moves(motion):
    choices = {}
    for args, raw in LAUNCH.items():
        after = roof.advance(motion, args)
        choices.setdefault((*after[:6], 0), raw)
    return tuple(choices.items())


@cache
def air_moves(motion):
    choices = {}
    for raw in range(4):
        choices.setdefault(corner.lateral(motion, raw, 255), raw)
    return tuple(choices.items())


def qualifying_falls(tiles):
    gates, sha, pinned = turn.load_gates()
    expected = json.loads((Path(turn.__file__).parent / "evidence.json").read_text())["phases"]
    exact, checked = {}, {}
    for phase, dates in COHORTS.items():
        for date in dates:
            roots, evidence = turn.reverse_falls(tiles, date, phase, gates[phase][date])
            retained = expected[str(phase)]["exact_qualifying_release_states"][str(date)]
            assert json.loads(json.dumps(evidence)) == retained
            assert all(h[3:6] == (3, 1, True) for _, h in roots)
            exact[phase, date] = roots
            checked[f"{phase}/{date}"] = evidence
            print(f"fall fraction {phase}, release {date}: {len(roots)} target states", file=sys.stderr, flush=True)
    return exact, dict(envelope_report_sha256=sha, envelope_evidence_sha256=pinned, cohorts=checked)


def backward_positions(root, exact):
    # Air may briefly cross the roof edge while still above it. The
    # necessary position/speed screen therefore permits east-of-edge X.
    required = defaultdict(set)
    for (_, date), gate in exact.items():
        required[date].update((x, h[0]) for x, h in gate)
    predecessors = defaultdict(set)
    for raw in range(-40, 41):
        for moved in envelope.ground_choices(raw):
            predecessors[moved].add(raw)
    for date in range(LAST_RELEASE, LOCK, -1):
        remaining = date - 1 - LOCK
        west, east = root.x - 40 * remaining, root.x + 40 * remaining
        for x, raw in required[date]:
            before = x - raw
            if west <= before <= east:
                required[date - 1].update((before, old) for old in predecessors[raw])
    return required


def landing_holds():
    profiles = {envelope.falls.signature(fraction): fraction for fraction in COHORTS}
    landing = defaultdict(dict)
    for held in range(1, 33):
        age, arc = jump.arc(jump.CLASSES[0], held)
        fraction = arc[age - 1][3]
        phase = profiles[envelope.falls.signature(fraction)]
        landing[age].setdefault(phase, (held, fraction))
    assert min(landing) == 21
    return landing


def keep_ground(frontier, positions, budget, stage):
    following = {}
    for (x, motion), path in frontier.items():
        moves = turn.ground_moves(motion)
        budget.moves(stage, len(moves))
        for after, raw in moves:
            moved = x + after[0]
            key = moved, after
            if moved < EDGE and (moved, after[0]) in positions and key not in following:
                following[key] = path.extend(raw)
    budget.layer(stage, following)
    return following


def hop(frontier, launch, landing, required, relands, budget):
    stage = "air"
    flying = {}
    for (x, motion), path in frontier.items():
        if motion[2] < 25:
            continue
        choices = takeoff_moves(motion)
        budget.moves(stage, len(choices))
        for after, raw in choices:
            moved = x + after[0]
            if (moved, after[0]) in required[launch] and (moved, after) not in flying:
                flying[moved, after] = path.extend(raw)
    budget.layer(stage, flying)
    admitted = Counter()
    for date in range(launch + 1, LAST_RELEASE):
        age = date - launch + 1
        following = {}
        positions = required[date]
        for (x, motion), path in flying.items():
            choices = air_moves(motion)
            budget.moves(stage, len(choices))
            for after, raw in choices:
                moved = x + after[0]
                key = moved, after
                if (moved, after[0]) in positions and key not in following:
                    following[key] = path.extend(raw)
        budget.layer(stage, following)
        flying = following
        if not flying:
            break
        for phase, (held, fraction) in landing.get(age, {}).items():
            if date >= max(COHORTS[phase]):
                continue
            at = relands[phase, date]
            for key, path in flying.items():
                if key[0] >= EDGE or key in at:
                    continue
                start = launch - LOCK - 1
                pads = bytearray(path.pads)
                for j in range(start, start + held):
                    pads[j] |= 128
                at[key] = PathState(path.source, bytes(pads), launch, held, date, fraction)
                admitted[phase] += 1
            budget.layer("reland", at)
    return admitted


def post_landing(exact, landing, required, budget):
    matches = {}
    layers = []
    for phase, dates in COHORTS.items():
        ground = {}
        for date in range(LOCK + 1, max(dates) + 1):
            following = {}
            targets = exact.get((phase, date), {})
            positions = required[date]
            for (x, motion), path in ground.items():
                moves = turn.ground_moves(motion)
                budget.moves("post_land", len(moves))
                for after, raw in moves:
                    moved = x + after[0]
                    if (moved, after[0]) not in positions:
                        continue
                    key = moved, after
                    if moved < EDGE and key not in following:
                        following[key] = path.extend(raw)
                    elif moved >= EDGE:
                        hit = targets.get((moved, (*after[:6], 0)))
                        if hit is None:
                            continue
                        (projection, support_date, support), fall = hit
                        group = phase, date, moved, after
                        matches.setdefault(group, dict(source=path.source, launch=path.launch, hold=path.hold,
                                                       landing=path.landing, fraction=path.fraction, release=date,
                                                       release_x=moved / 16, release_motion=after,
                                                       support=support, support_date=support_date,
                                                       projection=projection / 16, pads=list(path.pads + PAD[raw] + fall)))
            for key, path in landing.get((phase, date), {}).items():
                following.setdefault(key, path)
            budget.layer("post_land", following)
            if following or targets:
                layers.append(dict(phase=phase, date=date, states=len(following)))
            ground = following
    ordered = sorted(matches.values(), key=lambda row: (row["projection"], row["support_date"], row["release_x"]))
    return ordered[:16], len(matches), layers


def search(initial, exact, required, limit):
    landing = landing_holds()
    budget = Budget(limit)
    relands = defaultdict(dict)
    frontier = initial
    launches = []
    interruption = None
    matches, matched, layers = [], 0, []
    last_launch = LAST_RELEASE - min(landing)
    try:
        for launch in range(LOCK + 1, last_launch + 1):
            counts = hop(frontier, launch, landing, required, relands, budget)
            launches.append(dict(launch=launch, ground_roots=len(frontier), new_relands=counts))
            print(f"launch {launch}: {sum(counts.values())} new relands, {budget.total:,} movement checks",
                  file=sys.stderr, flush=True)
            if launch < last_launch:
                frontier = keep_ground(frontier, required[launch], budget, "pre_launch")
        matches, matched, layers = post_landing(exact, relands, required, budget)
    except LimitReached as err:
        interruption = str(err)
    return dict(initial_roots=len(initial), launch_results=launches, width=budget.peaks, advances=budget.advances,
                total_checks=budget.total, interruption=interruption, post_land_layers=layers,
                matched=matched, matches=matches)


def screen():
    root, tiles, controls = jump.roof_control()
    assert root.x + envelope.CAP * (LAST_RELEASE - LOCK) < envelope.WALL
    exact, gates = qualifying_falls(tiles)
    required = backward_positions(root, exact)
    pinned = {(root.x, root.motion): PathState(None, b"")}
    assert (root.x, root.motion[0]) in required[LOCK]
    checked = {"E122": search(pinned, exact, required, ADVANCE_LIMIT)}
    remaining = ADVANCE_LIMIT - checked["E122"]["total_checks"]
    measured = None
    if not checked["E122"]["interruption"] and not checked["E122"]["matched"] and remaining:
        states, measured = turn.measured_roots()
        assert (root.x, root.motion) in states
        other = {key: PathState(trial, b"") for key, (_, _, trial) in states.items() if key not in pinned}
        checked["E132"] = search(other, exact, required, remaining)
    return dict(controls=controls, gates=gates, registered_measured_roots=measured,
                searches=checked, necessary_positions={f: len(states) for f, states in sorted(required.items())})


def compact_report():
    path = OUT / "screen.json"
    full = json.loads(path.read_text())
    assert jump.roof_control()[-1] == full["controls"]
    gates = full["gates"]
    roots = full["registered_measured_roots"]
    cohorts = {key: result["qualifying"] for key, result in gates["cohorts"].items()}
    searches = {}
    for source, report in full["searches"].items():
        launches = report["launch_results"]
        relands = Counter()
        for launch in launches:
            relands.update(launch["new_relands"])
        searches[source] = dict(roots=report["initial_roots"], advances=report["advances"],
                                total_checks=report["total_checks"], peak_by_stage=report["width"],
                                completed_launches=[row["launch"] for row in launches],
                                relands_by_phase=relands, interruption=report["interruption"],
                                matched_releases=report["matched"])
    return dict(screen_sha256=roof.digest(path), controls=full["controls"],
                gates=dict(envelope_report_sha256=gates["envelope_report_sha256"],
                           envelope_evidence_sha256=gates["envelope_evidence_sha256"],
                           counts_by_phase_and_date=cohorts,
                           total=sum(cohorts.values())),
                registered_measured_roots={key: value for key, value in roots.items() if key != "selected_movie_hashes"}
                if roots else None, searches=searches)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "report"))
    stage = parser.parse_args().stage
    print(json.dumps(screen() if stage == "screen" else compact_report(), indent=2))


if __name__ == "__main__":
    main()
