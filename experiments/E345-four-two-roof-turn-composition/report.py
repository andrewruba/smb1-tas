#!/usr/bin/env python3
"""Verify the pinned turn witness and summarize the bounded E345 comparisons."""

import csv
import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("e345_turn", HERE / "turn.py")
turn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(turn)


def read(name):
    return json.loads((turn.OUT / f"{name}.json").read_text())


def branches(replays):
    return {date: {"setups": branch["setups"], "admitted": branch["admitted"],
                   "ground_updates": branch["advances"], "interrupt_frame": branch["interrupted"],
                   "peak_completed_layer": max((r["live"] for r in branch["layers"]), default=0),
                   "last_completed_frame": max((r["frame"] for r in branch["layers"]), default=None)}
            for date, branch in replays.items()}


def envelope(model):
    return {"granted": model["granted"], "total_air_updates": model["air"]["advances"],
            "dates": {date: {"granted": row["releases"], "advances": row["advances"],
                             "interrupted": row["interrupted"], "qualifiers": row["qualifiers"],
                             "best": {k: row["best"][k] for k in (
                                 "frame", "x", "speed", "projection", "release_x", "release_motion",
                             )} if row["best"] else None}
                      for date, row in model["air"]["dates"].items()}}


def checks(witness, tiles):
    trace = turn.OUT / "fceux-witness-01/trace.csv"
    validation = turn.OUT / "fceux-witness-01/validation.json"
    manifest = json.loads(validation.read_text())
    selected_movie = HERE / "candidates/facing-three-return.fm2"
    runtime = json.loads((turn.ROOT / "toolchain.json").read_text())
    assert manifest["status"] == "complete"
    assert manifest["hashes"]["movie"] == turn.roof.digest(selected_movie) == witness["movie_sha256"]
    assert manifest["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert manifest["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert manifest["trace_sha256"] == turn.roof.digest(trace) == witness["trace_sha256"]
    with trace.open(newline="") as stream:
        ram = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    candidate = witness["candidate"]
    release, support = candidate["release"], candidate["frame"]
    assert list(ram) == list(range(turn.LOCK, support + 1))
    for frame in range(turn.LOCK + 1, release + 1):
        turn.check_ground(ram[frame - 1], ram[frame])
    for frame in range(release + 1, support + 1):
        before, after = ram[frame - 1], ram[frame]
        assert turn.corner.step(turn.corner.pose(before), after[0x6FC] & 3, tiles, 144) == turn.corner.pose(after)
    for data in ram.values():
        assert tuple(data[a] for a in (0x6D6, 0x723, 0x71A, 0x71C, 0x70A)) == (6, 1, 3, 2, 144)
    return {"ground_updates": release - turn.LOCK, "air_updates": support - release,
            "original_start_movie_sha256": witness["movie_sha256"], "trace_sha256": witness["trace_sha256"],
            "release_frame": release, "release": witness["release"],
            "support_frame": support, "support": witness["support"],
            "support_projection": candidate["projection"],
            "projected_shortfall": witness["projected_miss_pixels"]}


def late_release_bound():
    raw = turn.envelope.OUT / "envelope.json"
    reference = json.loads((turn.envelope.HERE / "evidence.json").read_text())
    assert turn.roof.digest(raw) == reference["relaxed_report_sha256"]
    report = json.loads(raw.read_text())
    first = report["cohorts"]["7633"]
    geometric_pairs = sum(range(1, turn.envelope.CAP + 1))
    assert first["roots_at_lock"] == geometric_pairs
    profiles = {}
    for phase in turn.PHASES:
        observed = first["ground_from_lock"][str(phase)]
        assert observed["roots"] == geometric_pairs and not observed["qualifiers"]
        profiles[phase] = observed["best"]["projected_x16"] / 16
    return {"first_fully_granted_release": 7633, "all_geometric_release_pairs": geometric_pairs,
            "relaxed_projection_by_phase": profiles, "mouth": turn.roof.MOUTH / 16}


def main():
    tiles, _, _, _, controls = turn.setup()
    lock, grants, matches, measured, replay = [read(name) for name in (
        "screen", "fall-envelope", "match", "measured", "replay",
    )]
    assert replay["exported"] == 1 and measured["matching_supports"] == 0
    assert all(data["distinct_matching_supports"] == 0 for data in matches["phases"].values())
    phases = {}
    for phase, data in matches["phases"].items():
        phases[phase] = {"initial_ground_search": branches({"7596": lock["phases"][phase]["ground"]})["7596"],
                         "fall_envelope": envelope(grants["phases"][phase]),
                         "exact_qualifying_release_states": data["reversed"],
                         "pinned_parent_ground_match": branches(data["branches"]),
                         "controller_reachable_qualifiers": data["distinct_matching_supports"]}
    origins = measured["measured"]
    selected = replay["witnesses"][0]
    receipt = {"controls": controls, "envelope_receipt_sha256": grants["envelope_receipt_sha256"],
               "gate_sha256": grants["gate_sha256"], "phases": phases,
               "late_ordinary_release_bound": late_release_bound(),
               "measured_preparation": {k: v for k, v in origins.items() if k != "selected_movie_hashes"},
               "measured_preparation_ground_match": branches(measured["branches"]),
               "measured_preparation_reachable_qualifiers": measured["matching_supports"],
               "measured_preparation_nearest_release": measured["branches"]["7596"]["nearest"],
               "diagnostic_movie": checks(selected, tiles)}
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
