#!/usr/bin/env python3
"""Compare the first hop and high-pipe departure in stock NES SMB1."""

import argparse
import csv
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E189"
PARENT = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
TRACE = ROOT / "local/experiments/E085/r000-001/trace.csv"
MODEL = ROOT / "experiments/E108-eight-four-final-acceleration-bound/model.py"
HARNESS = ROOT / "scripts/try_inputs_v2.py"
sys.path.insert(0, str(MODEL.parent))
from model import RAW_MASKS, digest, input_class, key_for, position, step  # noqa: E402


PINS = {
    PARENT: "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b",
    TRACE: "75759d0e0d79149176729c11f512d7e0ccff705213e44e91c06074b28c444c60",
    MODEL: "8cbb0a9f067f1f82e8c4c2dbc4a6b5dbdb87eb24cd1c406cb340cb2b44b7bed2",
    HARNESS: "07ecd93be8ae9d95252d8dbef9f5d01f26a57892f14695f63b66189afa3de06a",
}
BRANCH, FIRST_LANDING, LAST_LAUNCH, CAP, END = 16356, 16376, 16379, 16386, 16449
WEST_FOOT, EAST_FOOT = 3108 * 16, 3149 * 16 - 1
REFERENCE = 50652  # X3165.75 in sixteenths.
CUT = REFERENCE - 16
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3,
        "0x000e": 8, "0x006d": 12, "0x00b5": 1}


def pinned_rows():
    for source, expected in PINS.items():
        assert digest(source) == expected, source
    with TRACE.open(newline="") as stream:
        rows = {int(row["frame"]): {key: int(value) for key, value in row.items()}
                for row in csv.DictReader(stream) if BRANCH <= int(row["frame"]) <= END}
    assert (rows[BRANCH]["state"], rows[BRANCH]["y"], rows[FIRST_LANDING]["state"],
            rows[FIRST_LANDING]["y"], position(rows[CAP])) == (1, 140, 0, 144, REFERENCE)
    for frame in range(BRANCH + 1, CAP + 1):
        before, after = rows[frame - 1], rows[frame]
        assert before["side_timer"] == after["side_timer"] == 0
        assert before["collision"] == after["collision"] == 255
        ground = before["state"] == 0
        launch = ground and after["state"] == 1
        expected = step(key_for(before), *input_class(after["saved_pad"], ground, ground and not launch))
        assert expected == key_for(after) and position(before) + expected[0] == position(after), frame
    return rows


def prefer_right(speed, frame):
    return sum(min(40, max(0, speed) + 2 * age) for age in range(1, CAP - frame + 1))


def input_choices(filter_ground, ground, masks):
    choices = {}
    for raw in masks:
        choices.setdefault(input_class(raw, filter_ground, ground), raw)
    return tuple((raw, args) for args, raw in choices.items())


def support_prefixes(rows):
    air = input_choices(False, False, (0, 1, 2))
    ground = input_choices(True, True, RAW_MASKS)
    active = {(position(rows[BRANCH]), key_for(rows[BRANCH])): b""}
    transitions, peak, ranks = 0, 1, []
    for frame in range(BRANCH + 1, LAST_LAUNCH):
        options = air if frame <= FIRST_LANDING else ground
        following = {}
        optimism = {speed: prefer_right(speed, frame) for speed in range(-40, 41)}
        for (x, motion), pads in active.items():
            for raw, choice in options:
                after = step(motion, *choice)
                pos = x + after[0]
                transitions += 1
                if WEST_FOOT <= pos <= EAST_FOOT and pos + optimism[after[0]] >= CUT:
                    following.setdefault((pos, after), pads + bytes((raw,)))
        active = following
        peak = max(peak, len(active))
        assert transitions <= 20_000_000 and peak <= 400_000, (frame, transitions, peak)
        if frame >= FIRST_LANDING:
            ranks.append((frame, active))
    return ranks, transitions, peak


def launches(rows):
    ranks, transitions, peak = support_prefixes(rows)
    jump = input_choices(True, False, RAW_MASKS)
    right = input_class(1, False, False)
    candidates = {}
    for frame, starts in ranks:
        for (x, motion), pads in starts.items():
            for raw, choice in jump:
                after = step(motion, *choice)
                pos = x + after[0]
                while_air = after
                for _ in range(frame + 2, CAP + 1):
                    while_air = step(while_air, *right)
                    pos += while_air[0]
                transitions += CAP - frame
                if pos >= CUT:
                    key = frame + 1, pos, while_air, x, motion[2]
                    candidates.setdefault(key, pads + bytes((raw | 128,)))
        assert transitions <= 20_000_000, transitions
    order = sorted(candidates, key=lambda key: (-key[1], -key[2][0], key[0], key[3], key[2]))
    leaders = []
    for (launch, final_x, final_motion, departure_x, cache) in order[:24]:
        pads = candidates[(launch, final_x, final_motion, departure_x, cache)]
        leaders.append(dict(launch=launch, departure_x=departure_x / 16, pre_jump_cache=cache,
                            predicted_x=final_x / 16, predicted_motion=list(final_motion), pads=list(pads)))
    return dict(archived_horizontal_checks=CAP - BRANCH, supported_states={frame: len(states) for frame, states in ranks},
                transitions=transitions, peak=peak, schedules_within_one_pixel=len(candidates), leaders=leaders)


def configuration(report):
    trials = []
    for (index, leader), hold in product(enumerate(report["leaders"], 1), (26, 30, 34)):
        launch = leader["launch"]
        pads = leader["pads"] + [129] * (hold - 1) + [65] * (END - launch - hold + 1)
        assert len(pads) == END - BRANCH
        spans, frame = [], BRANCH + 1
        for raw, group in groupby(pads):
            length = sum(1 for _ in group)
            buttons = "".join(key if raw & (1 << bit) else "." for bit, key in enumerate("RLDUTSBA"))
            spans.append(dict(frame=frame, length=length, buttons=buttons))
            frame += length
        trials.append(dict(id=f"launch-{index:02d}-hold-{hold}", edits=spans))
    if not trials:
        return None
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id="high-pipe", kind="diagnostic", start_frame=16415, end_frame=16438,
                                 when={**ROOM, "0x0086": {"min": 180, "max": 221},
                                       "0x00ce": 96, "0x001d": 0})],
                references={}, continuations=[], trace_windows=[dict(start_frame=16375, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "play"))
    args = parser.parse_args()
    rows = pinned_rows()
    report_path, job_path = OUT / "model.json", OUT / "start.json"
    if args.stage == "check":
        print(CAP - BRANCH, "archived horizontal checks")
    elif args.stage == "screen":
        report = launches(rows)
        OUT.mkdir(parents=True, exist_ok=True)
        with report_path.open("x") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        print({key: value for key, value in report.items() if key != "leaders"})
    else:
        job = configuration(json.loads(report_path.read_text()))
        if job is None:
            print("The screen has no predicted schedules within one pixel.")
            return
        with job_path.open("x") as stream:
            json.dump(job, stream, indent=2)
            stream.write("\n")
        subprocess.run([sys.executable, str(HARNESS), "--movie", str(PARENT), "--config", str(job_path),
                        "--out", str(OUT / "start-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
