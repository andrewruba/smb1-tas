#!/usr/bin/env python3
"""Reconstruct the observed 4-2 route and its conditional timing bound."""
import argparse
import csv
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT / "local/experiments/E064/donor-001"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot(frame, a):
    actors = [
        dict(slot=i, x=256*a[0x6e+i]+a[0x87+i], y=a[0xcf+i],
             y_high=a[0xb6+i], fraction=a[0x417+i])
        for i in range(6) if a[0xf+i] and a[0x16+i] == 0x27
    ]
    return dict(frame=frame, x256=(256*a[0x6d]+a[0x86])*256+a[0x400],
                y=a[0xce], y_high=a[0xb5], camera=256*a[0x71a]+a[0x71c],
                speed=int.from_bytes(a[0x57:0x58], "big", signed=True),
                vertical_speed=int.from_bytes(a[0x9f:0xa0], "big", signed=True),
                state=a[0x1d], side_timer=a[0x785], facing=a[0x33], moving=a[0x45],
                crouch=a[0x714], size=a[0x754], power_status=a[0x756],
                area_pointer=a[0x750], entrance=a[0x751], lifts=actors)


def build():
    manifest = json.loads((RUN / "run.json").read_text())
    assert manifest["status"] == "complete" and manifest["trace_rows"] == 15000
    assert manifest["definition_sha256"] == digest(HERE / "definition.json")
    for filename, expected in manifest["outputs_sha256"].items():
        assert digest(RUN / filename) == expected, filename
    timeline = json.loads((RUN / "timeline.json").read_text())
    assert timeline["unowned_hooks"] == 0
    t = timeline["first_after_frame_events"]
    raw_pipes = timeline["accepted_4-2_pipe_hooks"]
    source, final = [point["frame"] for point in raw_pipes]
    donor_start = t["4-2-main-control"]["frame"]
    checkpoints = (13840, 13859, 13860, 13871, 13981, 13982, 14009, 14010, 14011,
                   *range(14020, 14031), 14045, 14186, 14261, 14740, 14943)
    trace, first_lift = {}, None
    with (RUN / "trace.csv").open() as stream:
        for row in csv.DictReader(stream):
            frame = int(row["frame"])
            if not donor_start <= frame <= 14943:
                continue
            state = snapshot(frame, bytes.fromhex(row["ram_hex"]))
            if first_lift is None and any(p["x"] == 940 for p in state["lifts"]):
                first_lift = state
            if frame in checkpoints:
                trace[frame] = state
    assert first_lift["frame"] == 13840 and first_lift["lifts"][0]["y"] == 80
    assert trace[14010]["y"] == 207 and trace[14010]["state"] == 0
    assert trace[14010]["lifts"][0]["y"] == 239 and trace[14011]["crouch"] == 4
    assert trace[14029]["y"] == 192 and trace[14029]["state"] == 0
    hooks = []
    with (RUN / "hooks.csv").open() as stream:
        for row in csv.DictReader(stream):
            frame = int(row["emulator_counter"])
            if (frame == 13860 or 14021 <= frame <= 14029) and row["site"] in ("impede", "land"):
                a = bytes.fromhex(row["ram_hex"])
                hooks.append(dict(site=row["site"], cpu_x=int(row["cpu_x"]), sampler=a[0xeb],
                                  scratch=[a[i] for i in range(5)], **snapshot(frame, a)))
    first_foot = next(row for row in hooks if row["frame"] == 14021)
    assert first_foot["x256"] == 1000*256+240 and first_foot["scratch"][0] == 1
    repeated = [row for row in hooks if row["site"] == "impede" and 14022 <= row["frame"] <= 14028]
    assert len(repeated) == 7
    assert all(row["sampler"] == 14 and row["scratch"][0] == 2 for row in repeated)
    e017 = json.loads((HERE / "definition.json").read_text())["r000_comparison"]
    timing = [
        ("main_control", donor_start, e017["main_4_2_control"]),
        ("source_pipe", source, e017["source_pipe"]),
        ("warp_area", t["4-2-warp-area-control"]["frame"], e017["warp_area_control"]),
        ("final_warp", final, e017["final_warp"]),
        ("world8_1", t["8-1-control"]["frame"], e017["world8_1_control"]),
    ]
    max_speed = Fraction(5, 2)
    earliest_load = 1+math.ceil(Fraction((625-3)+80-40)/max_speed)
    lift_steps = math.ceil(Fraction((239-80)*256-255, 240))
    min_travel = math.ceil((Fraction(1348)-Fraction(trace[14010]["x256"], 256))/max_speed)
    earliest_source = timing[0][2]+earliest_load+lift_steps+min_travel
    source_deadline = e017["conditional_final_warp_deadline"]-(e017["final_warp"]-e017["source_pipe"])
    assert (earliest_source, source_deadline) == (7164, 7159)
    return dict(
        original_start_commit=manifest["commit"], run_manifest_sha256=digest(RUN/"run.json"),
        checked_archive_sha256=manifest["outputs_sha256"],
        section_timing=[
            dict(event=label, donor_frame=d, r000_frame=r, donor_elapsed=d-donor_start,
                 r000_elapsed=r-timing[0][2], donor_elapsed_deficit=(d-donor_start)-(r-timing[0][2]))
            for label, d, r in timing
        ],
        after_frame=list(trace.values()), instruction_snapshots=hooks,
        conditional_timing_bound=dict(
            scope="Ordinary pre-lift movement and scrolling, same lift and launch X/Y, same warp-zone duration",
            lift_minimum_camera_x=625, max_camera_step=3, prior_min_player_screen_x=80,
            earliest_lift_load_elapsed=earliest_load, earliest_lift_descent_updates=lift_steps,
            minimum_remaining_horizontal_updates=min_travel, earliest_source_r000_axis=earliest_source,
            required_source_r000_axis=source_deadline, misses_by=earliest_source-source_deadline),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build(), indent=2)+"\n"
    path = HERE / "evidence.json"
    if args.write:
        with path.open("x") as stream:
            stream.write(text)
    else:
        assert path.read_text() == text
    print("E064 archive checks and conditional 4-2 timing bound passed.")


if __name__ == "__main__":
    main()
