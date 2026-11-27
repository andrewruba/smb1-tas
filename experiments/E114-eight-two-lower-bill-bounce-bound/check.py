#!/usr/bin/env python3
"""Check the ordinary 8-2 Bill-bounce timing bound against saved replays."""

import csv
from hashlib import file_digest
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
BASE = LOCAL / "E017/physics-baseline-001"
DONOR = LOCAL / "E065/official-001"
SOURCE = ROOT / "external/smb1-disassembly/src/prg.asm"
FRACTION = 256
X_UNIT = 16
PROFILES = ((32, 112), (30, 96), (40, 144))
START, DEADLINE = 10979, 12455
CANNON_X, RIGHTWARD_X, SHAFT_X = 3056, 3097, 3446
FLOOR_Y, FULL_GRAB_MIN_Y = 176, 165
BILL_RAW, RUN_RAW = 24, 40


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read_rows(path, first, last):
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            frame = int(row["frame"])
            if frame > last:
                break
            if frame >= first:
                yield frame, row


def signed(value):
    return value if value < 128 else value - 256


def check_motion(trace, start, end):
    assert trace[start][1] // FRACTION == -3
    for frame in range(start + 1, end + 1):
        position, speed, _ = trace[frame - 1]
        y, next_speed, gravity = trace[frame]
        assert (y, next_speed) == (position + speed, speed + gravity), frame
    return end - start


def observed_motion(row):
    return (int(row["y"]) * FRACTION + int(row["y_dummy"]),
            signed(int(row["y_speed"])) * FRACTION + int(row["y_fraction"]),
            int(row["vertical_force"]))


def envelope(held, falling):
    # Maximize the numerical Y coordinate for identical future velocities.
    start_y = FLOOR_Y * FRACTION + FRACTION - 1
    states = {(velocity, gravity): start_y
              for velocity in range(-3 * FRACTION, -2 * FRACTION)
              for gravity in (held, falling)}
    maxima = []
    for elapsed in range(1, 27):
        following = {}
        for (velocity, gravity), position in states.items():
            for force in {gravity, falling}:
                next_velocity = velocity + force
                if next_velocity >= 0:
                    continue
                key = next_velocity, force
                following[key] = max(following.get(key, 0), position + velocity)
        if not following:
            break
        states = following
        maxima.append(dict(updates=elapsed, highest_numeric_y=max(states.values()) // FRACTION))
    return maxima


def ceil_div(n, d):
    return -(-n // d)


def latest_launch(delay):
    # An integer Bill X + 13 can meet integer Mario X + 3.
    # Mario may also have another 15/16 pixel within that integer position.
    overlap = (13 - 3) * X_UNIT + (X_UNIT - 1)
    bill_integer_x = ceil_div(SHAFT_X * X_UNIT - delay * RUN_RAW - overlap, X_UNIT)
    bill_origin = CANNON_X * FRACTION + (FRACTION - 1)
    flight_updates = ceil_div(bill_integer_x * FRACTION - bill_origin,
                              BILL_RAW * (FRACTION // X_UNIT))
    contact = DEADLINE - delay
    return dict(post_stomp_updates=delay, stomp_frame=contact, bill_x_at_least=bill_integer_x,
                bill_updates=flight_updates, latest_rightward_launch=contact - flight_updates + 1)


def ordinary_x_bound(frame):
    # Two raw units per update already exceeds the best ordinary friction adder.
    return 40 * X_UNIT + sum(min(2 * age, RUN_RAW) for age in range(1, frame - START + 1))


def main():
    base_manifest = json.loads((BASE / "validation.json").read_text())
    donor_report = DONOR / "run.json"
    donor_manifest = json.loads(donor_report.read_text())
    e065 = ROOT / "experiments/E065-minimum-a-late-contacts"
    donor_catalog = json.loads((e065 / "evidence.json").read_text())
    donor_definition = json.loads((e065 / "definition.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert base_manifest["status"] == donor_manifest["status"] == "complete"
    assert base_manifest["hashes"]["movie"] == digest(ROOT / "movies/reference/happylee-smb-warps-1715M.fm2")
    assert base_manifest["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert base_manifest["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert digest(SOURCE) == donor_definition["hashes_sha256"][str(SOURCE.relative_to(ROOT))]
    assert digest(donor_report) == donor_catalog["raw_report_sha256"]
    assert donor_manifest["original_start"] and donor_manifest["new_input_histories"] == 0
    base_trace = BASE / "trace.csv"
    donor_trace = DONOR / "trace.csv"
    assert digest(base_trace) == base_manifest["trace_sha256"]
    assert digest(donor_trace) == donor_manifest["outputs_sha256"]["trace.csv"]

    base = dict(read_rows(base_trace, START, 12475))
    opening = base[START]
    assert tuple(int(opening[k]) for k in ("world", "level", "engine", "state")) == (7, 1, 8, 0)
    assert tuple(int(opening[k]) for k in ("x_page", "x", "x_sub", "x_speed")) == (0, 40, 0, 0)
    r000 = {frame: observed_motion(base[frame]) for frame in range(12471, 12476)}
    minimum_a = {}
    for frame, row in read_rows(donor_trace, 24501, 24524):
        ram = bytes.fromhex(row["ram_hex"])
        minimum_a[frame] = (ram[0xCE] * FRACTION + ram[0x416],
                            signed(ram[0x9F]) * FRACTION + ram[0x433], ram[0x709])
    checks = {"R000_lower": check_motion(r000, 12471, 12475),
              "E065_upper": check_motion(minimum_a, 24501, 24512),
              "E065_lower": check_motion(minimum_a, 24521, 24524)}

    envelopes = {f"{held}/{fall}": envelope(held, fall) for held, fall in PROFILES}
    max_delay = max(row["updates"] for rows in envelopes.values() for row in rows
                    if row["highest_numeric_y"] >= FULL_GRAB_MIN_Y)
    launch = max((latest_launch(delay) for delay in range(max_delay + 1)),
                 key=lambda point: (point["latest_rightward_launch"], point["post_stomp_updates"]))
    extra = latest_launch(max_delay + 1)
    for point in (launch, extra):
        limit = ordinary_x_bound(point["latest_rightward_launch"])
        point.update(ordinary_mario_x_upper=limit / X_UNIT,
                     mario_shortfall=(RIGHTWARD_X * X_UNIT - limit) / X_UNIT)
    earliest = next(frame for frame in range(START, DEADLINE + 1)
                    if ordinary_x_bound(frame) >= RIGHTWARD_X * X_UNIT)
    assert (max_delay, launch["latest_rightward_launch"], earliest) == (8, 12208, 12212)
    return dict(
        source_sha256=digest(SOURCE),
        replay_traces=dict(R000=base_manifest["trace_sha256"],
                           E065=donor_manifest["outputs_sha256"]["trace.csv"]),
        checked_bounce_updates=checks, rising_envelopes=envelopes,
        conditional_flag_deadline=DEADLINE, rightward_mario_x_min=RIGHTWARD_X,
        max_rising_updates_at_grab_height=max_delay,
        airborne_bound=launch, extra_update_sensitivity=extra,
        earliest_ordinary_mario_at_rightward_x=earliest,
    )


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
