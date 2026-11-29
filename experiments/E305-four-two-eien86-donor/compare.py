#!/usr/bin/env python3
"""Replay the public 4-2 pad rows with their matching R000 start."""

import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E305"
SOURCE = ROOT / "local/reference/eien86-four-two-637974469177028364.bk2"
OUTPUT = OUT / "eien86.fm2"
BASELINE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
FAST = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
SOURCE_HASH = "02b4625ee711b143623d58b0e43c8c91f5ba47e15f2729db47c88f09fec1d5a2"
BASELINE_HASH = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
FIRST_CHANGE = 6620
INPUT_ROWS = 7955
ROM_MD5 = "8e3630186e35d477231bf8fd50e54cdd"
LOG_KEY = (
    "LogKey:#Power|Reset|#P1 Up|P1 Down|P1 Left|P1 Right|P1 Start|"
    "P1 Select|P1 B|P1 A|#P2 Up|P2 Down|P2 Left|P2 Right|P2 Start|"
    "P2 Select|P2 B|P2 A|"
)
MEMBERS = {"Header.txt", "Comments.txt", "Subtitles.txt", "SyncSettings.json", "Input Log.txt"}
MILESTONES = {
    "playable_4_2": (8, 3, 1, 2, 65, 6),
    "source_pipe": (3, 3, 1, 2, 47, 0),
    "warp_room": (8, 3, 1, 1, 47, 0),
    "world_eight_pipe": (3, 7, 0, 1, 48, 0),
    "playable_8_1": (8, 7, 0, 1, 48, 0),
}
POSITION_KEYS = ("frame", "x_page", "x", "x_sub", "x_speed", "x_force", "y",
                 "camera_page", "camera_x", "interval")
MOVEMENT_KEYS = ("world", "level", "mode", "task", "engine", "area_type", "area_pointer", "entrance_page",
                 "x_page", "x", "x_sub", "x_speed", "x_force", "y", "camera_page", "camera_x", "saved_pad")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def fm_pad(pad):
    require(len(pad) == 8 and all(char in (".", button) for char, button in zip(pad, "UDLRSsBA")),
            "Unexpected NES controller encoding")
    return "".join(button if pad[index] != "." else "."
                   for index, button in zip((3, 2, 1, 0, 4, 5, 6, 7), "RLDUTSBA"))


def prepare():
    require(digest(SOURCE) == SOURCE_HASH, "Unexpected public BK2 checksum")
    require(digest(BASELINE) == BASELINE_HASH, "Unexpected R000 movie checksum")
    with ZipFile(SOURCE) as archive:
        names = archive.namelist()
        require(len(names) == len(MEMBERS) and set(names) == MEMBERS,
                "Unexpected BK2 layout or starting state")
        header = dict(line.split(" ", 1)
                      for line in archive.read("Header.txt").decode("ascii").splitlines() if line)
        require((header["Platform"], header["Core"], header["PAL"], header["MD5"], header["emuVersion"])
                == ("NES", "NesHawk", "0", ROM_MD5, "Version 2.7.0"), "Unexpected BK2 header")
        comments = archive.read("Comments.txt").decode("ascii")
        require("MovieOrigin .fm2 version 3" in comments and "emuOrigin FCEUX version 9828" in comments,
                "Unexpected source movie provenance")
        sync = json.loads(archive.read("SyncSettings.json"))["o"]
        require(sync["RegionOverride"] == 0 and sync["InitialWRamStatePattern"] is None
                and sync["Controls"] == {"Famicom": False, "NesLeftPort": "ControllerNES",
                                          "NesRightPort": "ControllerNES", "FamicomExpPort": "UnpluggedFam"},
                "Unexpected NES region, controllers, or initial WRAM")
        lines = archive.read("Input Log.txt").decode("ascii").splitlines()
    require(lines[:2] == ["[Input]", LOG_KEY] and lines[-1] == "[/Input]", "Unexpected BK2 log key")
    require(len(lines[2:-1]) == INPUT_ROWS, "Unexpected BK2 input length")
    header, _, first_input = BASELINE.read_bytes().partition(b"\n|")
    original = (b"|" + first_input).decode("ascii").splitlines()
    converted = []
    for frame, (source_row, original_row) in enumerate(zip(lines[2:-1], original), 1):
        before, system, p1, p2, after = source_row.split("|")
        require(not before and not after and system == ("r." if frame == 1 else ".."),
                f"Unexpected command or row at {frame}")
        pads = (fm_pad(p1), fm_pad(p2))
        original_pads = tuple(original_row.split("|")[2:4])
        if frame < FIRST_CHANGE:
            require(pads == original_pads, f"Movie differs inside the R000 prefix at {frame}")
            converted.append(original_row)
        else:
            require(frame != FIRST_CHANGE or pads != original_pads, "Missing first donor change")
            converted.append(f"|0|{pads[0]}|{pads[1]}||")
    payload = header + b"\ncomment E305 eien86 4-2 donor pad rows after the matching R000 prefix\n"
    payload += ("\n".join(converted) + "\n").encode("ascii")
    OUT.mkdir(parents=True, exist_ok=True)
    if OUTPUT.exists():
        require(OUTPUT.read_bytes() == payload, "Existing derived movie differs from the exact reconstruction")
    else:
        OUTPUT.write_bytes(payload)


def position(row):
    state = {key: row[key] for key in POSITION_KEYS}
    state["world_x_sixteenths"] = (256 * row["x_page"] + row["x"]) * 16 + row["x_sub"] // 16
    state["camera"] = 256 * row["camera_page"] + row["camera_x"]
    state["raw_speed"] = (row["x_speed"] + 128) % 256 - 128
    return state


def summarize(directory, movie):
    trace = directory / "trace.csv"
    measurement = json.loads((directory / "measurement.json").read_text())
    require(measurement["status"] == "complete" and measurement["hashes"]["movie"] == digest(movie)
            and measurement["trace_sha256"] == digest(trace), "Replay evidence does not match the movie")
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    require(measurement["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
            and measurement["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
            and measurement["settings"] == {"PAL": 0, "NewPPU": 0}, "Replay toolchain mismatch")
    with trace.open() as stream:
        rows = {int(row["frame"]): {key: int(value) for key, value in row.items()}
                for row in csv.DictReader(stream)}
    points = {}
    labels = {state: label for label, state in MILESTONES.items()}
    for frame, row in rows.items():
        previous = rows.get(frame - 1)
        if previous is None or row["mode"] != 1 or row["task"] != 3:
            continue
        values = tuple(row[key] for key in ("engine", "world", "level", "area_type", "area_pointer", "entrance_page"))
        if values in labels and previous["engine"] == (7 if row["engine"] == 8 else 8):
            points.setdefault(labels[values], position(row))
    warp = points.get("warp_room", {}).get("frame")
    aligned = {} if warp is None else {elapsed: position(rows[warp + elapsed])
                                      for elapsed in (32, 300, 360, 384, 393, 421, 423, 474)
                                      if warp + elapsed in rows}
    return {
        "movie_sha256": digest(movie), "trace_sha256": measurement["trace_sha256"],
        "frames_observed_through": max(rows), "milestones": points,
        "source_approach": {frame: position(rows[frame]) for frame in (6843, 7100, 7152)},
        "elapsed_from_warp_control": aligned,
    }, rows


def report():
    prepare()
    replays = {
        "R000": summarize(ROOT / "local/experiments/E001/calibration-001/baseline-a", BASELINE),
        "E122": summarize(ROOT / "local/experiments/E122/timing-retimed-roof-001", FAST),
        "eien86": summarize(OUT / "observe-001", OUTPUT),
    }
    cases = {label: result for label, (result, _) in replays.items()}
    for label, expected in {"R000": (6584, 7172, 7247, 7723, 7933),
                            "E122": (6584, 7161, 7236, 7711, 7933)}.items():
        actual = tuple(cases[label]["milestones"][key]["frame"] for key in MILESTONES)
        require(actual == expected, f"{label} control timing changed")
    baseline_rows, donor_rows = replays["R000"][1], replays["eien86"][1]
    same_prefix = sum(baseline_rows[frame] == donor_rows[frame] for frame in range(1, FIRST_CHANGE))
    require(same_prefix == FIRST_CHANGE - 1, "Donor replay diverged in the shared R000 start")
    baseline_warp = cases["R000"]["milestones"]["warp_room"]["frame"]
    donor_warp = cases["eien86"]["milestones"]["warp_room"]["frame"]
    donor_duration = cases["eien86"]["milestones"]["world_eight_pipe"]["frame"] - donor_warp
    changed_fields = {key: sum(baseline_rows[baseline_warp + elapsed][key] != donor_rows[donor_warp + elapsed][key]
                               for elapsed in range(donor_duration + 1)) for key in MOVEMENT_KEYS}
    print(json.dumps({"public_bk2_sha256": SOURCE_HASH, "first_changed_pad_row": FIRST_CHANGE,
                      "movie_input_rows": INPUT_ROWS, "matching_prefix_samples": same_prefix,
                      "aligned_warp_samples": donor_duration + 1, "warp_differences_by_field": changed_fields,
                      "replays": cases}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "report"))
    options = parser.parse_args()
    {"prepare": prepare, "report": report}[options.stage]()
