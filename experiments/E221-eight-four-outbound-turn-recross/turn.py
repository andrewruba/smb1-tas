#!/usr/bin/env python3
"""Compare water-turn hops from the measured alternate 8-4 outbound jump."""

import argparse
import importlib.util
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E221"
ARCHIVE = ROOT / "local/experiments/E213/east-001"
CAP = 3345
START, FLOOR_CHECK, DEADLINE, END = 16501, 16532, 16548, 16723
ARCHIVED_TRACE = "598f15506ca2b53a01c31fa53474720b0c2899c3f63515f4fa11560f92461411"
ARCHIVED_RUN = "d4c825219164971f6a5b76d4fc999f211f17a4c418cb29ac5a51bbc5f28d0a37"
APEX_WITNESS = "r1-j16449-a27-f1-c1-b16491"
LEFT, LEFT_A, RIGHT, BOTH = ".L....B.", ".L....BA", "R.......", "RL......"
COAST, DOWN, LEFT_DOWN = "......B.", "..D.....", ".LD...B."


def load_script(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


old = load_script("saved_e173_turn", "experiments/E173-eight-four-turn-ground-prep/turn.py")
hop = old.hop
scout = load_script("saved_e213_route", "experiments/E213-eight-four-earlier-west-floor/scout.py")


def archived_roots():
    original, trace = ARCHIVE / "run.json", ARCHIVE / "trace.csv"
    assert scout.digest(original) == ARCHIVED_RUN and scout.digest(trace) == ARCHIVED_TRACE
    run = json.loads(original.read_text())
    by_state, witness = {}, None
    for row in scout.read_rows(trace):
        label = row["episode_id"]
        if row["frame"] != str(START) or label == "baseline":
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if (ram[0x0e], ram[0x1d], ram[0xce], ram[0x785], ram[0x723], ram[0x490]) != (8, 0, 128, 0, 0, 255):
            continue
        assert (ram[0x750], ram[0x751], ram[0x755]) == (101, 1, 112)
        assert 3445 * 16 <= scout.x_ticks(ram) < 3454 * 16 and ram[0x0d] < 128
        state = scout.x_ticks(ram), scout.camera_x(ram), hop.ram_state(ram)
        by_state.setdefault(state, (label, ram))
        if label == APEX_WITNESS:
            witness = ram
    assert len(by_state) == 85 and witness is not None
    rows = {}
    for label, ram in by_state.values():
        name = label + ".fm2"
        movie = ARCHIVE / "candidates" / name
        assert scout.digest(movie) == run["candidate_sha256"][name]
        rows[label] = ram
    return rows, witness


def checked_prefixes(histories):
    _, lines, indexes, parent = scout.h.read_movie(scout.PARENT)
    frame_rows = indexes[:START]
    expected = {}
    prefixes = {}
    for label in histories:
        movie = ARCHIVE / "candidates" / f"{label}.fm2"
        _, original_lines, original_indexes, inputs = scout.h.read_movie(movie)
        assert parent[:scout.BRANCH] == inputs[:scout.BRANCH]
        original_rows = tuple(original_lines[i] for i in original_indexes[:START])
        expected[label] = original_rows
        prefixes[label] = tuple(row.decode("ascii").split("|")[2].replace(" ", ".")
                                for row in original_rows[scout.BRANCH:])
    job = scout.configuration(prefixes, START, [], ())
    for trial in job["trials"]:
        rendered = scout.h.edited_movie(lines, frame_rows, trial).splitlines(keepends=True)
        assert tuple(rendered[i] for i in frame_rows) == expected[trial["id"]], trial["id"]
    return prefixes


def prerequisite(ram):
    x, camera, movement = scout.x_ticks(ram), scout.camera_x(ram), hop.ram_state(ram)
    assert (x, camera, movement[:5]) == (55133, 3333, (21, 20, 21, 2, 1))
    checks = {16515: (55296, 3344, 1, 148), 16516: (55295, 3344, -1, 244),
              FLOOR_CHECK: (55067, 3344, -26, 204)}
    for frame in range(START + 1, FLOOR_CHECK + 1):
        grounded = frame in (16502, 16503, FLOOR_CHECK)
        raw = {16502: 3, 16503: 0, FLOOR_CHECK: 66}.get(frame, 2)
        move = hop.advance(movement, hop.input_class(raw, grounded, grounded))
        pos = x + move[0]
        camera = hop.scroll(camera, x, pos)
        x, movement = pos, move
        if frame in checks:
            assert (x, camera, *movement[:2]) == checks[frame], frame
    assert x + hop.remaining_motion(movement[0], FLOOR_CHECK) == 54469


def screen(rows, hold):
    groups = old.launch_poses(rows.items(), old.PREPARATIONS, old.FLOOR_AGES[hold])
    arms = []
    for (jump, floor), poses in sorted(groups.items()):
        if floor - jump != old.FLOOR_AGES[hold][1]:
            continue
        assert len(poses) <= 85 * len(old.PREPARATIONS)
        try:
            result = hop.screen_group(jump, floor, poses, hold)
        except AssertionError as error:
            if len(error.args) != 1 or not isinstance(error.args[0], tuple) or len(error.args[0]) != 3:
                raise
            raise ValueError(f"Hold {hold}, jump {jump}: incomplete at {error.args[0][2]}") from error
        result["prepared"] = len(poses)
        arms.append(result)
        print({key: value for key, value in result.items() if key != "leaders"}, flush=True)
    assert len(arms) == 2
    return arms


def return_signals():
    castle = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3}
    selected = scout.event("water-selected", 16502, FLOOR_CHECK, {**scout.ROOM, **scout.WATER})
    latch = scout.event("water-pipe", 16546, 16556,
                        {**castle, **scout.WATER, "0x074e": 3, "0x000e": 3, "0x006d": 13,
                         "0x0086": {"min": 68, "max": 76}, "0x00ce": 80, "0x00b5": 1})
    latch["previous"] = {"0x000e": 8}
    playable = scout.event("playable-water", 16705, END,
                           {**castle, **scout.WATER, "0x074e": 0, "0x000e": 8, "0x006d": 0})
    playable["kind"] = "section"
    return [selected, latch, playable]


def replay_job(prefixes, reports):
    all_leaders = []
    for hold, arms in reports.items():
        for arm in arms:
            all_leaders.extend((leader["bound_ticks"], int(hold), arm["jump"], leader)
                               for leader in arm["leaders"])
    all_leaders.sort(key=lambda row: (*row[:3], row[3]["x_ticks"], row[3]["force"]))
    near = [row for row in all_leaders if row[0] <= hop.MOUTH + 32]
    if near:
        selected = near[:8]
    else:
        distinct = {}
        for row in all_leaders:
            distinct.setdefault(row[1:3], row)
        selected = list(distinct.values())
    plans = {}
    for index, (_, _, _, leader) in enumerate(selected, 1):
        prefix = prefixes[leader["root"]] + tuple(map(hop.mask, leader["pads"]))
        assert len(prefix) == FLOOR_CHECK - scout.BRANCH
        for setup, hold, coast, down in product(((), (RIGHT,), (BOTH,)), range(5, 9),
                                                (False, True), (DOWN, LEFT_DOWN)):
            jump = FLOOR_CHECK + len(setup) + 1
            fly = setup + (LEFT_A,) * hold
            release = jump + hold
            fly += tuple(COAST if coast and frame >= 16545 else LEFT
                         for frame in range(release, DEADLINE))
            ident = f"p{index}-s{('i' if not setup else 'r' if setup == (RIGHT,) else 'b')}"
            ident += f"-a{hold}-c{int(coast)}-d{int(down == DOWN)}"
            plans[ident] = prefix + fly + (down, DOWN, DOWN)
    job = scout.configuration(plans, END, return_signals(),
                              ((START, START), (16512, 16520), (16529, 16534), (16541, 16551)))
    assert len(plans) <= 384 and job["limits"]["max_emulated_frames"] <= 149_163
    descriptions = [dict(hold=hold, jump=jump, **leader) for _, hold, jump, leader in selected]
    return job, descriptions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "play"))
    stage = parser.parse_args().stage
    assert scout.digest(scout.PARENT) == scout.PARENT_HASH
    assert hop.CAMERA == CAP and hop.END == FLOOR_CHECK
    rows, witness = archived_roots()
    prerequisite(witness)
    prefixes = checked_prefixes(rows)
    if stage == "check":
        print(f"{len(rows)} archived approach movies and their original input rows checked.")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    report_path = OUT / "screen.json"
    if stage == "screen":
        report = {hold: screen(rows, hold) for hold in (4, 5)}
        with report_path.open("x") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        return
    report = json.loads(report_path.read_text())
    job, selected = replay_job(prefixes, report)
    if not selected:
        print("No camera-eligible return was selected.")
        return
    scout.validate_config(job, scout.h.read_movie(scout.PARENT)[3])
    job_path = OUT / "return.json"
    for path, data in ((job_path, job), (OUT / "selected.json", selected)):
        with path.open("x") as stream:
            json.dump(data, stream, indent=2)
            stream.write("\n")
    subprocess.run([sys.executable, str(scout.HARNESS), "--movie", str(scout.PARENT),
                    "--config", str(job_path), "--out", str(OUT / "return-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
