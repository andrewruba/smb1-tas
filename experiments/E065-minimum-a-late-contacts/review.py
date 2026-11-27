#!/usr/bin/env python3
"""Recheck the saved donor replay and its selected late-route observations."""
import argparse
import csv
import hashlib
import json

from observe import ROOT, HERE, sha, validate


def build():
    out = ROOT / "local/experiments/E065/official-001"
    report = json.loads((out / "run.json").read_text())
    assert report["status"] == "complete" and report["actual_completed_frames"] == 37525
    assert report["definition_sha256"] == sha(HERE / "definition.json")
    for name, expected in report["outputs_sha256"].items():
        assert sha(out / name) == expected, name
    _, raw = validate(out)
    assert raw == json.loads((out / "timeline.json").read_text())
    assert not raw["unowned_hook_counts"]
    flag = raw["eight_two_flag_attachments"][0]
    bill_hits = [p for p in raw["eight_two_bill_stomp_or_applied_bounce"]
                 if 0 <= flag["frame"]-p["frame"] <= 24]
    spawns = [p for p in raw["eight_two_cannon_allocation_or_acceptance"]
              if p["site"] == "cannon_accept" and p["enemy"]["x"] == 3056.5
              and p["frame"] in (24275, 24288)]
    fish_hits = [p for p in raw["fish_room_cheep_stomp_or_applied_bounce"]
                 if p["site"] == "enemy_stomped"]
    water_entry = [p for p in raw["pipe_entry_hooks"]
                   if p["state"][1] == 3 and p["pointer"] == 2 and p["entrance"] == 0]
    assert len(spawns) == 2 and len(water_entry) == 1
    assert len(bill_hits) == 4 and len(fish_hits) == 9
    assert flag["frame"] == 24524 and water_entry[0]["frame"] == 34260
    assert raw["donor_elapsed_frames"] == {
        "8-2-control_to_8-3-control":3720,
        "fish-room-control_to_water-control":1310,
    }

    fish_start = raw["first_after_frame_events"]["fish-room-control"]["frame"]
    paused = 0
    with (out / "trace.csv").open() as stream:
        for row in csv.DictReader(stream):
            if fish_start <= int(row["frame"]) <= water_entry[0]["frame"]:
                paused += bytes.fromhex(row["ram_hex"])[0x776] & 1
    assert paused == 315

    # Apply the donor's observed cannon-to-contact travel times to the existing
    # E050 loaded-star/clock339 hypothesis, leaving the physical path intact.
    flag_deadline = 12455
    lower_spawn, upper_spawn = spawns
    upper_hit, lower_hit = [p for p in bill_hits if p["site"] == "enemy_stomped"]
    lower_age = int(lower_hit["frame"]) - int(lower_spawn["frame"])
    upper_age = int(upper_hit["frame"]) - int(upper_spawn["frame"])
    latest_lower = flag_deadline - (flag["frame"]-lower_hit["frame"]) - lower_age
    reference = ROOT / "local/experiments/E025/fresh-r000-001/trace.csv"
    expected_reference = json.loads((HERE / "definition.json").read_text())["hashes_sha256"]
    assert sha(reference) == expected_reference[str(reference.relative_to(ROOT))]
    with reference.open() as stream:
        r000 = next(row for row in csv.DictReader(stream) if int(row["frame"]) == latest_lower)
    r000_x256 = (256*int(r000["x_page"])+int(r000["x"]))*256+int(r000["x_sub"])
    return {
        "observation_commit": report["commit"],
        "raw_report_sha256": hashlib.sha256((out / "run.json").read_bytes()).hexdigest(),
        "raw_timeline_sha256": report["outputs_sha256"]["timeline.json"],
        "completed_frames": report["actual_completed_frames"],
        "retained_trace_rows": report["trace_rows"],
        "hook_counts": raw["hook_counts"],
        "first_events": raw["first_after_frame_events"],
        "donor_elapsed_frames": raw["donor_elapsed_frames"],
        "final_bill_acceptances": spawns,
        "final_bill_stomps_and_bounces": bill_hits,
        "eight_two_flag_contact": flag,
        "eight_two_ending_phases": [p for p in raw["eight_two_ending_phases"] if p["frame"] > flag["frame"]],
        "fish_spawns": [{k:p[k] for k in ("frame","x","y","enemy","frenzy_timer")}
                        for p in raw["fish_room_cheep_spawns"]],
        "fish_room_paused_before_pipe_entry": paused,
        "fish_contact_sequence": [{k:p[k] for k in ("frame","x","y","x_speed","y_speed","pose",
            "fall_gravity","pointer","entrance","enemy")} for p in fish_hits],
        "fish_room_water_pipe_entry": water_entry[0],
        "conditional_e050_path_bill_requirements": {
            "latest_flag_frame": flag_deadline,
            "upper_bill_age_at_stomp": upper_age,
            "lower_bill_age_at_stomp": lower_age,
            "latest_acceptance_upper": flag_deadline - (flag["frame"]-upper_hit["frame"]) - upper_age,
            "latest_acceptance_lower": latest_lower,
            "r000_x256_on_lower_deadline": r000_x256,
            "right_flight_player_x_min": 3097,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    p = HERE / "evidence.json"
    output = json.dumps(build(), indent=2)+"\n"
    if args.write:
        with p.open("x") as stream:
            stream.write(output)
    else:
        assert p.read_text() == output
    print("E065 original-start late-route evidence reproduced.")


if __name__ == "__main__":
    main()
