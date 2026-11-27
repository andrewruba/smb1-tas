#!/usr/bin/env python3
"""Compare the original-start observations on a shared room timeline."""
import csv
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E082"
ROOMS = {
    "first_ready": (8, 101, 8, 40),
    "second_ready": (8, 229, 7, 1848),
    "second_pipe": (3, 101, 12, 2436),
    "fish_ready": (8, 101, 12, 3128),
    "water_ready": (8, 2, 0, 56),
}


def read_rows(path):
    with path.open() as stream:
        return [{key: value if key == "site" else int(value) for key, value in row.items()}
                for row in csv.DictReader(stream)]


def world_x(row, page, x):
    return 256 * row[page] + row[x]


def observations(case):
    out = LOCAL / f"{case}-001"
    timeline = {row["frame"]: row for row in read_rows(out / "trace.csv")}
    ready = {}
    after = 0
    for name, goal in ROOMS.items():
        after = next(frame for frame, row in timeline.items()
                     if frame > after
                     and (row["world"], row["level"], row["mode"], row["task"]) == (7, 3, 1, 3)
                     and (row["engine"], row["area_pointer"], row["entrance"],
                          world_x(row, "x_page", "x")) == goal)
        ready[name] = after
    # Include initial rendering and subsequent Piranha erasures through the second pipe.
    first, last = ready["second_ready"] - 115, ready["second_pipe"]
    events = []
    for row in read_rows(out / "events.csv"):
        if not first <= row["frame"] <= last:
            continue
        site, slot = row["site"], row["cpu_x"]
        event = {"relative_frame": row["frame"] - ready["second_ready"], "site": site,
                 "slot": slot, "carry": row["carry"]}
        if site == "pipe_slot_return":
            event["plant_x"] = row["parser_page"] * 256 + row["parser_column"] * 16 + 8
            event["normal_slots"] = [[row[f"flag{i}"], row[f"id{i}"],
                                      world_x(row, f"page{i}", f"x{i}")] for i in range(5)]
        else:
            event.update(plant_x=world_x(row, f"page{slot}", f"x{slot}"),
                         plant_y=row[f"y{slot}"],
                         camera_x=world_x(row, "camera_page", "camera_x"))
        events.append(event)
    hashes = json.loads((out / "validation.json").read_text())
    return timeline, ready, events, hashes["file_sha256"]["movie"], hashes["output_sha256"]


def masks(relative):
    return [line.split("|")[2] for line in (ROOT / relative).read_text().splitlines()
            if line.startswith("|")]


def main():
    control, baseline, events, control_hash, control_outputs = observations("r000")
    donor, test, donor_events, donor_hash, donor_outputs = observations("asumeh")
    offset = test["second_ready"] - baseline["second_ready"]
    assert baseline == dict(first_ready=15223, second_ready=15917, second_pipe=16184,
                            fish_ready=16354, water_ready=16719)
    assert offset == 168 and all(test[key] - baseline[key] == offset for key in baseline)
    assert donor_events == events and len(events) == 11
    enemy_fields = [key for key in control[baseline["second_ready"]] if key[-1].isdigit()]
    frames = range(15805, baseline["fish_ready"] + 1)
    for frame in frames:
        assert all(control[frame][key] == donor[frame + offset][key] for key in enemy_fields)
    control_masks = masks("movies/reference/happylee-smb-warps-1715M.fm2")
    donor_masks = masks("local/reference/asumeh-zero-coins-49264598218034495.fm2")
    changed = [frame for frame in range(baseline["second_ready"], baseline["second_pipe"])
               if control_masks[frame - 1] != donor_masks[frame + offset - 1]]
    assert len(changed) == 39
    report = {
        "movie_sha256": {"r000": control_hash, "asumeh": donor_hash},
        "output_sha256": {"r000": control_outputs, "asumeh": donor_outputs},
        "observations": {"r000": baseline, "asumeh": test},
        "donor_offset": offset,
        "second_ready_to_pipe_frames": baseline["second_pipe"] - baseline["second_ready"],
        "second_ready_to_fish_frames": baseline["fish_ready"] - baseline["second_ready"],
        "differing_controller_rows_aligned_to_r000": changed,
        "matching_enemy_ram_frames": len(frames),
        "enemy_ram_fields": enemy_fields,
        "matching_second_room_events": events,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
