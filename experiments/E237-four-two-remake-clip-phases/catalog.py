#!/usr/bin/env python3
"""Rebuild the measured E237 control, excluded native batch, and FCEUX phases."""

import json

from fallback import FORCES, movies, observation
from remainder import CHECKPOINT, DEEP, OUT, SUPPORT, course, digest, pace, read_native, rows


DEFINITION = "89f57795a448c8d75f7f5b642b116e6286b7a8b0"
AMENDMENT = "4c2a0c78bb632b9d34541c013d35ed875e7f564f"


def main():
    baseline, plans = movies()
    support = pace(baseline, [])
    assert support["transitions"] == 26_256
    assert len(support["supports"]) == 1 and support["supports"][0]["modeled_x"] == 563.5
    assert not support["supports"][0]["qualifies"]
    native, report, trace = read_native("phase", "trace.csv")
    assert report["source"]["commit"] == DEFINITION and report["counters"]["episodes"] == 64
    row = next(row for row in rows(trace) if row["episode_id"] == "baseline" and row["frame"] == "6632")
    rejected = bytes.fromhex(row["ram_hex"])
    assert (rejected[0x770], rejected[0x75f], course(rejected)[0]) == (0, 0, 640)
    assert (baseline[6632][0x770], baseline[6632][0x75f], course(baseline[6632])[0]) == (1, 3, 1409)
    checked = []
    for force in FORCES:
        folder = OUT / f"fceux-force-{force}-001"
        measured = observation(force, plans[force][0], baseline, folder)
        assert measured["first_prefix_mismatch"] is None and measured["actual_preclip_force"] == force
        assert measured["after_brake"][2] == 40 and not measured["qualifies"]
        assert measured["separation"] == 111
        path = folder / "trace.csv"
        contact = next(bytes.fromhex(row["ram_hex"]) for row in rows(path) if row["frame"] == "6786")
        assert contact[0xce] == 121 and contact[0x490] == 254 and contact[0x57] == 0
        measured["stop_6786"] = course(contact)
        checked.append(measured)
    assert max(row["checkpoint"][0] for row in checked) == 7466
    paths = OUT / "fceux-source-001"
    facts = dict(definition=DEFINITION, fallback_definition=AMENDMENT,
                 control_trace_sha256=digest(paths / "trace.csv"),
                 control_report_sha256=digest(paths / "validation.json"),
                 control_checkpoints={f: course(baseline[f]) for f in (6632, 6771, 6772, 6786, DEEP, SUPPORT, CHECKPOINT)},
                 support_bound=support, excluded_native={
                     "manifest_sha256": digest(native / "run.json"), "title_mode_on_6632": rejected[0x770],
                     "title_pose_6632": course(rejected)},
                 original_start_phases=checked, advanced_source_candidates=0)
    print(json.dumps(facts, indent=2))


if __name__ == "__main__":
    main()
