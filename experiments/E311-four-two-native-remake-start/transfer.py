#!/usr/bin/env python3
"""Replay the 4-2 remake controls from R000's supported original start."""

import argparse
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E311"
BASE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
REMAKE = LOCAL / "E236/remake.fm2"
TRANSFER = OUT / "transfer.fm2"
RETAINED = HERE / "candidates/remake-from-r000.fm2"
PIN = OUT / "fceux-transfer-001"
NATIVE = OUT / "native-001"
START, LAST, BRANCH, SHELF, END = 6584, 7933, 6770, 6843, 7940
STATE = (0x75F, 0x75C, 0x770, 0x772, 0x0E, 0x74E, 0x750, 0x751)
EVENTS = {
    "playable_4_2": (3, 1, 1, 3, 8, 2, 65, 6),
    "source_pipe": (3, 1, 1, 3, 3, 2, 47, 0),
    "warp_room": (3, 1, 1, 3, 8, 1, 47, 0),
    "world_eight_pipe": (7, 0, 1, 3, 3, 1, 48, 0),
    "playable_8_1": (7, 0, 1, 3, 8, 1, 48, 0),
}
MOTION = (0x6D, 0x86, 0x400, 0xCE, 0x57, 0x700, 0x705, 0x33, 0x45, 0x1D, 0x490, 0x785,
          0x71A, 0x71C, 0x6FF, 0x75F, 0x75C, 0x750, 0x751)
sys.path.insert(0, str(ROOT / "experiments/E308-four-two-joint-first-clip"))
import search as clip


def timing_entry(folder, movie):
    trace = folder / "trace.csv"
    receipt = json.loads((folder / "measurement.json").read_text())
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == clip.digest(trace)
    assert receipt["hashes"]["movie"] == clip.digest(movie)
    assert receipt["hashes"]["rom"] == clip.TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == clip.TOOLCHAIN["fceux"]["binary_sha256"]
    entry = next(row for row in clip.rows(trace) if int(row["frame"]) == START)
    return tuple(int(entry[key]) for key in ("world", "level", "mode", "task", "engine", "area_type",
                                              "area_pointer", "entrance_page"))


def prepare():
    assert timing_entry(LOCAL / "E001/calibration-001/baseline-a", BASE) == EVENTS["playable_4_2"]
    assert timing_entry(LOCAL / "E236/remake-001", REMAKE) == EVENTS["playable_4_2"]
    _, source, source_indexes, source_inputs = clip.read_movie(REMAKE)
    _, base, base_indexes, base_inputs = clip.read_movie(BASE)
    for index in range(START, LAST):
        assert source_inputs[index][0] == base_inputs[index][0] == 0
        row = base[base_indexes[index]].split(b"|")
        row[2] = source[source_indexes[index]].split(b"|")[2]
        base[base_indexes[index]] = b"|".join(row)
    movie = b"".join(base)
    OUT.mkdir(parents=True, exist_ok=True)
    if TRANSFER.exists():
        assert TRANSFER.read_bytes() == movie
    else:
        TRANSFER.write_bytes(movie)
    if RETAINED.exists():
        assert RETAINED.read_bytes() == movie
    _, _, _, transferred = clip.read_movie(TRANSFER)
    assert transferred[:START] == base_inputs[:START] and transferred[LAST:] == base_inputs[LAST:]
    assert all(row[1] == donor[1] and (row[0], row[2]) == (prior[0], prior[2])
               for row, donor, prior in zip(transferred[START:LAST], source_inputs[START:LAST],
                                            base_inputs[START:LAST], strict=True))


def state(ram):
    x = 256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256
    camera = 256 * ram[0x71A] + ram[0x71C]
    return dict(x=x, y=ram[0xCE], camera=camera, separation=int(x)-camera, speed=ram[0x57], force=ram[0x705])


def observation():
    data = clip.archived(PIN, TRANSFER)
    assert list(data) == list(range(START, END + 1))
    remake_early = clip.archived(LOCAL / "E237/fceux-source-001", REMAKE)
    remake_late = clip.archived(LOCAL / "E288/remake", REMAKE)
    assert remake_early[SHELF] == remake_late[SHELF]
    remake = dict(remake_early)
    remake.update(remake_late)
    matched_motion = sum(all(data[frame][address] == expected[address] for address in MOTION)
                         for frame, expected in remake.items())
    matching_ram = sum(data[frame] == expected for frame, expected in remake.items())
    milestone = {label: next((frame for frame, ram in data.items()
                              if tuple(ram[address] for address in STATE) == expected), None)
                 for label, expected in EVENTS.items()}
    return dict(transferred_sha256=clip.digest(TRANSFER), remake_sha256=clip.digest(REMAKE),
                transferred_trace_sha256=clip.digest(PIN / "trace.csv"), milestones=milestone,
                compared_frames=len(remake), matching_movement_and_destination=matched_motion,
                matching_full_ram=matching_ram,
                remake_shelf=state(remake[SHELF]), transferred_shelf=state(data[SHELF]))


def search_setup():
    shelf = observation()["transferred_shelf"]
    assert shelf["x"] >= 563.5 and shelf["speed"] == 40 and shelf["separation"] >= 132
    return clip.setup_case((BRANCH, TRANSFER, PIN, clip.digest(TRANSFER)))


def run():
    first, anchor, _, _, inputs = search_setup()
    clip.run_case(OUT / "beam", first, anchor, inputs)


def native_control():
    split = {f"0x{address:04x}": value for address, value in zip(STATE, EVENTS["playable_8_1"], strict=True)}
    config = dict(schema_version=2, branch_frame=START, end_frame=END,
                  trials=[dict(id="same-input", edits=[])], references={}, continuations=[],
                  milestones=[dict(id="playable-eight-one", kind="diagnostic", start_frame=LAST - 21,
                                   end_frame=END, when=split)],
                  trace_windows=[dict(start_frame=START, end_frame=END)],
                  limits=dict(max_episodes=2, max_emulated_frames=START + 3 * (END - START)))
    path = OUT / "native.json"
    with path.open("x") as stream:
        json.dump(config, stream, indent=2)
    subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(TRANSFER),
                    "--config", str(path), "--out", str(NATIVE)], cwd=ROOT, check=True)


def native_report():
    receipt = json.loads((NATIVE / "run.json").read_text())
    path = NATIVE / "trace.csv"
    assert receipt["status"] == "complete" and receipt["outputs_sha256"][path.name] == clip.digest(path)
    assert receipt["hashes_sha256"]["movie"] == clip.digest(TRANSFER)
    assert receipt["counters"]["control_replays"] == 1
    pin = clip.archived(PIN, TRANSFER)
    episodes = {}
    for row in clip.rows(path):
        episodes.setdefault(row["episode_id"], {})[int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    assert list(episodes) == ["baseline", "same-input"]
    assert episodes["baseline"] == episodes["same-input"]
    assert list(episodes["baseline"]) == list(range(START, END + 1))
    matches = sum(episodes["baseline"][frame] == pin[frame] for frame in range(START, END + 1))
    return dict(confirmed_samples=matches, sampled_frames=END-START+1, trace_sha256=clip.digest(path))


def report():
    result = observation()
    if (NATIVE / "run.json").is_file():
        result["native_control"] = native_report()
    if (OUT / "beam/complete.txt").is_file():
        first, anchor, _, _, _ = search_setup()
        result["beam"], _ = clip.inspect_case(OUT / "beam", clip.digest(TRANSFER), first, anchor)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "native", "run", "report"))
    args = parser.parse_args()
    {"prepare": prepare, "native": native_control, "run": run, "report": report}[args.stage]()
