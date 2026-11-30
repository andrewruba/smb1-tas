#!/usr/bin/env python3
"""Compare the pinned fraction-zero roof reland separately from extra phase grants."""

import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E364"
previous = ROOT / "experiments/E362-four-two-earlier-ground-phase-overlap/phases.py"
spec = importlib.util.spec_from_file_location("zero_earlier_ground", previous)
phases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(phases)
turn, roof, jump = phases.turn, phases.roof, phases.jump
FIRST, RELEASE = 7558, 7630


def source():
    tiles, stock, zero, _, verified = turn.setup()
    before, landed, active = (zero[date] for date in (FIRST - 1, FIRST, turn.LOCK))
    position, motion, *pose = turn.corner.pose(landed)
    assert position == 787 * 16 + 1 and before[0x1D]
    assert pose == [0, 32, 0, 0, 0, 255] and landed[0x70A] == 144
    assert (motion[0], motion[2:]) == (40, (40, 1, 1, True, 0))
    assert (active[0x6D6], active[0x723], active[0x71A] * 256 + active[0x71C]) == (6, 1, 770)
    assert (landed[0x6D6], landed[0x723], landed[0x71A] * 256 + landed[0x71C]) == (0, 0, 675)
    old = set(turn.cap_roots(stock, zero, 0))
    assert len(old) == 71
    receipt = dict(controls=verified, start_x=position / 16, motion=motion,
                   movie_sha256=roof.digest(turn.ZERO_MOVIE), excluded_family_size=len(old))
    return position, motion, tiles, old, receipt


def backwards(tiles):
    gates, sha, prior_sha = turn.load_gates()
    archive = json.loads((jump.envelope.OUT / "envelope.json").read_text())["cohorts"]
    assert all(row["profiles"]["0"]["qualifiers"] == row["ground_from_lock"]["0"]["qualifiers"]
               for row in archive.values())
    assert archive["7633"]["roots_at_7620"] == 820
    retained = json.loads((Path(turn.__file__).parent / "evidence.json").read_text())
    retained = retained["phases"]["0"]["exact_qualifying_release_states"][str(RELEASE)]
    hits, evidence = turn.reverse_falls(tiles, RELEASE, 0, gates[0][RELEASE])
    assert json.loads(json.dumps(evidence)) == retained and len(hits) == 56
    return {RELEASE: hits}, dict(gate_sha256=sha, envelope_evidence_sha256=prior_sha, cohort=evidence)


def use(position, origins, fixed, targets, cap, width):
    # The E362 solver is imported under a private name for this single
    # origin and fraction. Keep its exact positions and input classes.
    phases.FIRST, phases.X, phases.DATES = FIRST, position, (RELEASE,)
    phases.MOVEMENT, phases.WIDTH, phases.SECONDS = cap, width, 90
    return phases.search(origins, {turn.LOCK: fixed}, targets)


def screen():
    position, exact_motion, tiles, fixed, controls = source()
    targets, backward = backwards(tiles)
    pinned = use(position, {exact_motion: "pinned E162 zero-fraction-roof.fm2"}, fixed, targets, 16_000_000, 250_000)
    print(f"Pinned origin complete: {pinned['totals']['advances']:,} checks, {pinned['releases']} releases",
          file=sys.stderr, flush=True)
    expanded = None
    coasts = {(exact_motion[1] + 28 * updates) % 256: updates for updates in range(16)}
    if not pinned["releases"]:
        grants = {(exact_motion[0], force, *exact_motion[2:]): str(force) for force in range(0, 256, 4)
                  if force != exact_motion[1]}
        expanded = use(position, grants, fixed, targets, 30_000_000, 300_000)
        for match in expanded["paths"]:
            match["documented_E162_coast"] = coasts.get(int(match["source"]))
    return dict(controls=controls, fall_gate=backward, pinned=pinned, additional_forces=expanded, E162_coasts=coasts)


def report():
    path = OUT / "screen.json"
    full = json.loads(path.read_text())
    controls = source()[-1]
    assert json.loads(json.dumps(controls)) == full["controls"]
    results = {}
    for arm in ("pinned", "additional_forces"):
        checked = full[arm]
        if checked is None:
            results[arm] = None
            continue
        results[arm] = {key: value for key, value in checked.items() if key not in ("layers", "paths")}
        results[arm]["last_layer"] = checked["layers"][-1] if checked["layers"] else None
    fall = full["fall_gate"]
    return dict(screen_sha256=roof.digest(path), controls=controls,
                gates=dict(gate_sha256=fall["gate_sha256"], envelope_evidence_sha256=fall["envelope_evidence_sha256"],
                           qualifying=fall["cohort"]["qualifying"],
                           required_position_speed_pairs=fall["cohort"]["release_position_speed_pairs"]),
                E162_coasts=full["E162_coasts"], **results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "report"))
    stage = parser.parse_args().stage
    print(json.dumps(screen() if stage == "screen" else report(), indent=2))


if __name__ == "__main__":
    main()
