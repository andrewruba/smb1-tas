#!/usr/bin/env python3
"""Compare direct 4-2 roof jumps from the recorded horizontal movement phases."""

import argparse
from collections import Counter
import importlib.util
import json
from pathlib import Path
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E355"
E350 = ROOT / "experiments/E350-four-two-direct-roof-jumps"
sys.path.insert(0, str(E350))
import jump

turn_path = ROOT / "experiments/E345-four-two-roof-turn-composition/turn.py"
turn_spec = importlib.util.spec_from_file_location("roof_turn_e345", turn_path)
turn = importlib.util.module_from_spec(turn_spec)
turn_spec.loader.exec_module(turn)

ADVANCES, WIDTH, SECONDS = 45_000_000, 220_000, 120


class LimitReached(Exception):
    pass


class Budget:
    def __init__(self):
        self.counts = Counter()
        self.peak = Counter()
        self.advances = 0
        self.stage = None
        self.end = monotonic() + SECONDS

    def check_time(self):
        if monotonic() >= self.end:
            raise LimitReached("time limit")

    def move(self):
        if self.advances == ADVANCES:
            raise LimitReached("movement limit")
        if self.advances % 4096 == 0:
            self.check_time()
        self.advances += 1
        self.counts[self.stage] += 1

    def layer(self, states):
        self.check_time()
        width = len(states)
        self.peak[self.stage] = max(self.peak[self.stage], width)
        if width > WIDTH:
            raise LimitReached("layer width limit")


def verified_controls():
    root, tiles, controls = jump.roof_control()
    measured, evidence = turn.measured_roots()
    assert (root.x, root.motion) in measured
    assert len(measured) == 64 and all(x == root.x for x, _ in measured)
    assert {motion[1] for _, motion in measured} == set(range(0, 256, 4))

    saved_path = jump.OUT / "relaxed-bounds.json"
    retained_path = E350 / "evidence.json"
    receipt = json.loads(retained_path.read_text())
    saved = json.loads(saved_path.read_text())
    assert receipt["relaxed"]["sha256"] == jump.roof.digest(saved_path)
    assert receipt["controls"] == saved["controls"] == controls
    screened = saved["screen"]
    assert screened["admitted_profiles"] == screened["complete_profiles"] == len(screened["reports"])
    grounded = jump.relaxed_ground(root.x, root.motion[0])
    cohorts = jump.gate_cohorts(screened, grounded)
    assert sum(map(len, cohorts.values())) == receipt["exact"]["completed"] == 100
    roots = {motion: x for x, motion in measured}
    return roots, tiles, cohorts, dict(controls=controls, measured=evidence,
                                      E350_evidence_sha256=jump.roof.digest(retained_path),
                                      E350_relaxed_sha256=receipt["relaxed"]["sha256"])


def ground_maxima(initial, through, budget):
    layers = {jump.LOCK: initial}
    budget.stage = "ground"
    budget.layer(initial)
    for date in range(jump.LOCK + 1, through + 1):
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


def use_cohorts(roots, tiles, cohorts, budget):
    total = sum(map(len, cohorts.values()))
    reports = []
    interrupted = None
    launch = gate = None
    try:
        ground = ground_maxima(roots, max(date for date, *_ in cohorts) - 1, budget)
        for (launch, low, high), groups in sorted(cohorts.items()):
            gate = None
            maxima = jump.exact_gate_maxima(ground[launch - 1], {age for age, _ in groups}, low, high, budget)
            for (age, signature), (hold, gravity, vertical, targets) in sorted(groups.items()):
                gate = launch + age - 1
                admitted = jump.compare_gates(maxima[age], targets)
                report = dict(launch=launch, hold=hold, gate_frame=gate, gate_y=vertical[0], gravity=gravity,
                              relaxed_gates=len(targets), exact_phase_gates=len(admitted))
                if admitted:
                    best, supports, bypasses = jump.exact_drop(admitted, gate, vertical, gravity, len(signature), tiles, budget)
                    report.update(best=best, supports=supports, bypasses=bypasses)
                reports.append(report)
            print(f"launch {launch}: {len(reports)}/{total} cohorts, {budget.advances:,} movement checks",
                  file=sys.stderr, flush=True)
    except LimitReached as problem:
        interrupted = dict(reason=str(problem), stage=budget.stage, launch=launch, gate=gate)
    return dict(roots=len(roots), cohorts=total, complete=len(reports), movement_checks=budget.advances,
                advances_by_stage=budget.counts, peak_by_stage=budget.peak, interruption=interrupted, reports=reports)


def screen():
    roots, tiles, cohorts, controls = verified_controls()
    exact = use_cohorts(roots, tiles, cohorts, Budget())
    return dict(**controls, exact=exact)


def report():
    archive = OUT / "screen.json"
    full = json.loads(archive.read_text())
    exact = full["exact"]
    reports = exact["reports"]
    measured = {key: value for key, value in full["measured"].items() if key != "selected_movie_hashes"}
    survivors = [row for row in reports if row.get("best") and row["best"][0] <= jump.MOUTH]
    return dict(screen_sha256=jump.roof.digest(archive), controls=full["controls"], measured=measured,
                E350_evidence_sha256=full["E350_evidence_sha256"], E350_relaxed_sha256=full["E350_relaxed_sha256"],
                exact={key: value for key, value in exact.items() if key != "reports"},
                admitted_cohorts=sum(bool(row["exact_phase_gates"]) for row in reports),
                exact_phase_gates=sum(row["exact_phase_gates"] for row in reports),
                supports=sum(row.get("supports", 0) for row in reports),
                bypasses=sum(row.get("bypasses", 0) for row in reports), qualifying_cohorts=survivors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "report"))
    stage = parser.parse_args().stage
    print(json.dumps(screen() if stage == "screen" else report(), indent=2))


if __name__ == "__main__":
    main()
