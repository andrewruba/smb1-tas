#!/usr/bin/env python3
"""Match ordinary prelock 4-2 ground movement to the calibrated pipe-return gates."""

import argparse
from collections import Counter
import importlib.util
import json
from pathlib import Path
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E358"
prelock_path = ROOT / "experiments/E356-four-two-prelock-jump-composition/prelock.py"
spec = importlib.util.spec_from_file_location("grounded_prelock", prelock_path)
prelock = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prelock)
turn, jump, roof = prelock.turn, prelock.jump, prelock.roof
FIRST, LOCK = prelock.FIRST, prelock.LOCK
PHASE, DATES = 248, (7630, 7631)
MOVEMENT, WIDTH, SECONDS = 18_000_000, 180_000, 90
PAD = tuple(bytes((raw,)) for raw in range(128))


def backward_falls(tiles):
    gates, gate_sha, receipt_sha = turn.load_gates()
    broad = json.loads((jump.envelope.OUT / "envelope.json").read_text())["cohorts"]
    assert all(row["ground_from_lock"][str(PHASE)]["qualifiers"] == row["profiles"][str(PHASE)]["qualifiers"]
               for row in broad.values())
    assert broad["7633"]["roots_at_7620"] == 820
    allowed = json.loads((Path(turn.__file__).parent / "evidence.json").read_text())["phases"][str(PHASE)]
    exact, counts = {}, {}
    for date in DATES:
        targets, check = turn.reverse_falls(tiles, date, PHASE, gates[PHASE][date])
        assert json.loads(json.dumps(check)) == allowed["exact_qualifying_release_states"][str(date)]
        exact[date] = targets
        counts[date] = len(targets)
        print(f"Release {date}: {len(targets)} exact drop states", file=sys.stderr, flush=True)
    return exact, dict(gate_sha256=gate_sha, envelope_receipt_sha256=receipt_sha, counts=counts)


def search(root, prior, exact):
    pairs = {date: {(x, motion[0]) for x, motion in goals} for date, goals in exact.items()}
    required = turn.reverse(pairs, start=FIRST)
    assert (root.x, root.motion[0]) in required[FIRST]
    active = {(root.x, root.motion): b""}
    matches = {}
    layers = []
    totals = Counter()
    maximum = root.x + (LOCK - FIRST) * jump.CAP
    lock = None
    nearest = None
    end = monotonic() + SECONDS
    interrupted = None
    try:
        for date in range(FIRST + 1, max(DATES) + 1):
            following = {}
            release_pairs, targets = pairs.get(date, set()), exact.get(date, {})
            motion_at_pair = {(x, h[0], h[3], h[5]) for x, h in targets}
            for (x, motion), path in active.items():
                for after, raw in turn.ground_moves(motion):
                    if totals["advances"] == MOVEMENT:
                        raise prelock.direct.LimitReached("movement limit")
                    if totals["advances"] % 4096 == 0 and monotonic() >= end:
                        raise prelock.direct.LimitReached("time limit")
                    totals["advances"] += 1
                    moved = x + after[0]
                    node = moved, after
                    if moved < jump.EDGE:
                        if (moved, after[0]) not in required[date] or node in following:
                            continue
                        following[node] = path + PAD[raw]
                        if len(following) > WIDTH:
                            raise prelock.direct.LimitReached("layer width limit")
                        continue
                    if (moved, after[0]) not in release_pairs:
                        continue
                    totals["target_position_speed"] += 1
                    matched = targets.get((moved, (*after[:6], 0)))
                    if matched is None:
                        if (moved, after[0], after[3], after[5]) in motion_at_pair:
                            totals["target_position_speed_facing_running"] += 1
                            if nearest is None:
                                nearest = dict(frame=date, x=moved / 16, motion=after, ground=list(path + PAD[raw]))
                        continue
                    (projected, support_date, support), descent = matched
                    matches.setdefault((date, node), dict(release=date, release_x=moved / 16, release_motion=after,
                                                          support_date=support_date, support=support, projected=projected / 16,
                                                          ground=list(path + PAD[raw]), fall=list(descent)))
                    print(f"Qualifying ordinary release {date} at {moved / 16}, projection {projected / 16}",
                          file=sys.stderr, flush=True)
            if date == LOCK:
                overlap = set(following) & prior.keys()
                for node in overlap:
                    del following[node]
                shifted = {x for x, _ in following if x != maximum}
                lock = dict(excluded_identical_roots=len(overlap),
                            new_at_old_X=sum(x == maximum for x, _ in following),
                            shifted_states=sum(x != maximum for x, _ in following),
                            distinct_shifted_positions=len(shifted),
                            shifted_X_range=[min(shifted) / 16, max(shifted) / 16] if shifted else None)
            active = following
            totals["peak"] = max(totals["peak"], len(active))
            layers.append(dict(date=date, live=len(active), advances=totals["advances"]))
            if date in (LOCK, 7612, 7620, *DATES):
                print(f"Frame {date}: {len(active):,} live, {totals['advances']:,} movement checks",
                      file=sys.stderr, flush=True)
            if not active:
                break
    except prelock.direct.LimitReached as err:
        interrupted = dict(date=date, reason=str(err))
    hits = sorted(matches.values(), key=lambda row: (row["projected"], row["support_date"], row["release_x"]))
    return dict(totals=totals, lock=lock, layers=layers, interruption=interrupted, match_count=len(hits),
                matches=hits[:8], near_diagnostic=nearest)


def screen():
    root, tiles, controls = prelock.controls()
    assert root.fraction == PHASE
    prior, evidence = turn.measured_roots()
    maximum = root.x + (LOCK - FIRST) * jump.CAP
    assert all(x == maximum for x, _ in prior)
    exact, falls = backward_falls(tiles)
    return dict(controls=controls, existing_roots=evidence, fall_targets=falls, exact=search(root, prior, exact))


def report():
    path = OUT / "screen.json"
    full = json.loads(path.read_text())
    assert full["controls"] == prelock.controls()[-1]
    checked = full["existing_roots"]
    exact = full["exact"]
    return dict(screen_sha256=roof.digest(path), controls=full["controls"],
                existing_roots={key: value for key, value in checked.items() if key != "selected_movie_hashes"},
                fall_targets=full["fall_targets"],
                exact={key: value for key, value in exact.items() if key not in ("layers", "matches", "near_diagnostic")},
                last_complete_frame=exact["layers"][-1]["date"] if exact["layers"] else FIRST)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "report"))
    stage = parser.parse_args().stage
    print(json.dumps(screen() if stage == "screen" else report(), indent=2))


if __name__ == "__main__":
    main()
