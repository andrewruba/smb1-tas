#!/usr/bin/env python3
"""Check the stock NES water-pipe return from an elevated outbound route."""

import argparse
import csv
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E185"
PARENT = ROOT / "experiments/E066-pipe-top-turn/candidates/early-floor-turn.fm2"
ARCHIVE = ROOT / "local/experiments/E066/refinement-001/trace.csv"
HARNESS = ROOT / "scripts/try_inputs_v2.py"
MOVEMENT = ROOT / "experiments/E121-four-two-opening-acceleration/opening.py"
TURN = ROOT / "experiments/E134-eight-four-shorter-turn-recovery/recover.py"
sys.path.insert(0, str(TURN.parent))
from recover import advance, camera_x, digest, input_class, mask, ram_state, remaining_motion, x_ticks  # noqa: E402


PINS = {
    PARENT: "393d5a2a82f14efc33b834c4f7dec700986460cacde1f95423bbc12bff7782a2",
    ARCHIVE: "2ea85c2870802060bfc5320edc1b499d49d6ff18d0602de426602d31d7941b5a",
    HARNESS: "07ecd93be8ae9d95252d8dbef9f5d01f26a57892f14695f63b66189afa3de06a",
    MOVEMENT: "939a7bae2a2c55bf490f3f910be15e231060bc66f1617748b8c85daa69f43dde",
    TURN: "85d997df00713071881e97925a205ad58367c3d6f536d875bef0ed866a637dc8",
}
BRANCH, FIRST, SCOUT_END, END, DEADLINE = 16480, 16500, 16518, 16532, 16548
RIGHT, LEFT, COAST = "R.....B.", ".L....B.", "......B."
WEST, EAST, MOUTH = 3422 * 16, 3506 * 16 + 15, 3404 * 16 + 15
LOADED = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3,
          "0x000e": 8, "0x006d": 13, "0x00b5": 1, "0x001d": 0, "0x00ce": 128,
          "0x0750": 2, "0x0751": 0, "0x0490": 255, "0x0785": 0, "0x0723": 0}
GROUND = tuple((raw, input_class(raw, True, True)) for raw in (*range(8), *range(64, 72)))


def check_pins():
    for path, expected in PINS.items():
        assert digest(path) == expected, path


def make_schedules():
    skips = ((0, 0), *product((3, 6, 9), (1, 2)))
    plans = {}
    for coast, brake, (skip, length) in product(range(9), range(16490, 16498), skips):
        pads = [RIGHT] * (brake - BRANCH - 1) + [LEFT] * (SCOUT_END - brake + 1)
        pads[:coast] = [COAST] * coast
        if length:
            start = brake + skip - BRANCH - 1
            pads[start:start + length] = [COAST] * length
        plans[f"c{coast}-b{brake}-s{skip}x{length}"] = pads
    assert len(plans) == len({tuple(pads) for pads in plans.values()}) == 504
    return plans


def edits(pads):
    result = []
    frame = BRANCH + 1
    for buttons, group in groupby(pads):
        count = sum(1 for _ in group)
        result.append(dict(frame=frame, length=count, buttons=buttons))
        frame += count
    return result


def configuration(plans, end):
    trials = [dict(id=label, edits=edits(pads)) for label, pads in plans.items()]
    assert all(len(pads) == end - BRANCH for pads in plans.values())
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=end, trials=trials,
                milestones=[dict(id="loaded-floor", kind="diagnostic", start_frame=FIRST,
                                 end_frame=end, when=LOADED)],
                references={}, continuations=[], trace_windows=[dict(start_frame=FIRST, end_frame=end)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (end - BRANCH)))


def read_trace(path):
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            yield row["episode_id"], int(row["frame"]), bytes.fromhex(row["ram_hex"])


def floor_position(ram):
    return (all(ram[int(address, 16)] == value for address, value in LOADED.items())
            and WEST <= x_ticks(ram) <= EAST and camera_x(ram) >= 3345)


def check_archived_motion():
    name = "c4-l16493-j16535-h10-d16546"
    measured = {frame: ram for label, frame, ram in read_trace(ARCHIVE)
                if label == name and 16510 <= frame <= END}
    assert len(measured) == 23
    for frame in range(16511, END + 1):
        before, after = measured[frame - 1], measured[frame]
        assert floor_position(before) and floor_position(after)
        choice = input_class(after[0x6FC], True, True)
        state = advance(ram_state(before), choice)
        assert state == ram_state(after) and x_ticks(before) + state[0] == x_ticks(after), frame
    last = measured[END]
    assert x_ticks(last) == 3441.375 * 16 and ram_state(last)[0] == -21
    return len(measured) - 1


def playback(name, job):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, str(HARNESS), "--movie", str(PARENT), "--config", str(path),
                    "--out", str(OUT / f"{name}-001"), "--timeout", "180"], cwd=ROOT, check=True)


def observed_roots(plans):
    folder = OUT / "scout-001"
    trace = folder / "trace.csv"
    report = json.loads((folder / "run.json").read_text())
    assert report["status"] == "complete" and digest(trace) == report["outputs_sha256"][trace.name]
    assert report["counters"]["episodes"] == len(plans) + 1
    roots = {}
    for label, frame, ram in read_trace(trace):
        if label in plans and label not in roots and floor_position(ram):
            roots[label] = frame, x_ticks(ram), ram_state(ram)
    return roots


def screen(plans):
    roots = observed_roots(plans)
    assert roots, "No qualifying ground was measured."
    by_frame = {frame: [] for frame in range(FIRST, END)}
    for label, (frame, x, motion) in roots.items():
        by_frame[frame].append((motion, x, label))
    active = {}
    transitions, peak = 0, 0
    margin = 8 * 16
    west_contact = None
    for frame in range(FIRST, END):
        for motion, x, label in by_frame[frame]:
            if motion not in active or x < active[motion][0]:
                active[motion] = x, label, b""
        following = {}
        projections = {speed: remaining_motion(speed, frame + 1) for speed in range(-40, 41)}
        for motion, (x, label, pads) in active.items():
            for raw, choice in GROUND:
                after = advance(motion, choice)
                pos = x + after[0]
                transitions += 1
                if pos < WEST:
                    if west_contact is None:
                        west_contact = dict(frame=frame + 1, x_ticks=pos, root=label, pads=[*pads, raw])
                    continue
                if pos > EAST or pos + projections[after[0]] > MOUTH + margin:
                    continue
                if after not in following or pos < following[after][0]:
                    following[after] = pos, label, pads + bytes((raw,))
        active = following
        peak = max(peak, len(active))
        assert transitions <= 20_000_000 and peak <= 750_000, (frame, transitions, peak)

    ranking = sorted((pos + remaining_motion(motion[0], END), pos, motion, label, pads)
                     for motion, (pos, label, pads) in active.items())
    leading = {}
    for projected, pos, motion, label, pads in ranking:
        leading.setdefault((pos, motion[0], motion[1], motion[3]),
                           dict(root=label, frame=END, x_ticks=pos, motion=list(motion),
                                pads=list(pads), projected_ticks=projected))
        if len(leading) == 12:
            break
    return dict(configured_input_schedules=len(plans), loaded_floor_roots=len(roots),
                earliest_loaded_floor=min(root[0] for root in roots.values()),
                pinned_archived_updates=check_archived_motion(), transitions=transitions, peak=peak,
                terminal_states=len(active), qualifying=sum(record[0] <= MOUTH for record in ranking),
                first_west_contact=west_contact, leaders=list(leading.values()))


def replay(plans, report):
    roots = observed_roots(plans)
    schedules = {}
    for index, leader in enumerate(report["leaders"], 1):
        root = leader["root"]
        start = roots[root][0]
        schedules[f"leader-{index:02d}"] = plans[root][:start - BRANCH] + [mask(raw) for raw in leader["pads"]]
    playback("replay", configuration(schedules, END))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "scout", "screen", "replay"))
    args = parser.parse_args()
    check_pins()
    plans = make_schedules()
    report_path = OUT / "steering.json"
    if args.stage == "check":
        job = configuration(plans, SCOUT_END)
        print(len(job["trials"]), "schedules and", check_archived_motion(), "archived motion checks")
    elif args.stage == "scout":
        playback("scout", configuration(plans, SCOUT_END))
    elif args.stage == "screen":
        report = screen(plans)
        with report_path.open("x") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        print({key: value for key, value in report.items() if key != "leaders"})
    else:
        replay(plans, json.loads(report_path.read_text()))


if __name__ == "__main__":
    main()
