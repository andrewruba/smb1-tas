#!/usr/bin/env python3
"""Verify the first castle's low-pipe destination and test bounded NES inputs."""

import argparse
import csv
from hashlib import file_digest
from itertools import product
import json
from pathlib import Path
import re
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E238"
OBSERVED = ROOT / "local/experiments/E025/fresh-r000-001"
SOURCE = ROOT / "external/smb1-disassembly/src"
sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs_v2 import h, validate_config


BRANCH, END = 15535, 15922
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3}
RB, DOWN, NEUTRAL = "R.....B.", "..D.....", "........"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def coord(row, page, low):
    return 256 * int(row[page]) + int(row[low])


def references():
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    report = json.loads((OBSERVED / "validation.json").read_text())
    assert report["status"] == "complete" and report["start_frame"] == 1
    assert report["settings"] == {"PAL": 0, "NewPPU": 0} and report["input_interventions"] == 0
    assert report["hashes"]["movie"] == runtime["baseline"]["movie_sha256"] == digest(MOVIE)
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    paths = {OBSERVED / name: report["output_sha256"][name] for name in ("trace.csv", "columns.csv")}
    source = runtime["game_disassembly"]["verification"]
    listing = ROOT / source["assembly_listing_path"]
    paths[SOURCE / "prg.asm"] = source["source_files_sha256"]["src/prg.asm"]
    paths[listing] = source["assembly_listing_sha256"]
    assert all(digest(path) == sha for path, sha in paths.items())

    enemies = (SOURCE / "levels/enemies.asm").read_text().split("E_CastleArea6:\n")[1].split("\n\n")[0]
    data = [int(value, 16) for value in re.findall(r"\$([0-9a-f]{2})", enemies)]
    assert data[:14] == [0x0f, 0x03, 0x8e, 0x65, 0xe1, 0xbb, 0x38, 0x6d, 0xa8,
                        0x3e, 0xe5, 0xe7, 0x0f, 0x08]
    listing_label = re.search(r"^([0-9A-F]{5}) +E_CastleArea6:", listing.read_text(), re.MULTILINE)
    assert listing_label
    prg_offset = int(listing_label[1], 16) - 0x8000 + 16
    rom = ROOT / runtime["baseline"]["local_rom_path"]
    assert digest(rom) == report["hashes"]["rom"]
    with rom.open("rb") as stream:
        stream.seek(prg_offset)
        assert stream.read(14) == bytes(data[:14])
    return_page = data[1]
    platform_page = return_page + (data[8] >> 7)
    forward_page = platform_page + (data[10] >> 7)
    gates = [(return_page * 256 + (data[2] & 0xf0), data[3], data[4] & 31),
             (forward_page * 256 + (data[9] & 0xf0), data[10], data[11] & 31)]
    assert gates == [(896, 0x65, 1), (1328, 0xe5, 7)]
    platform_x = platform_page * 256 + (data[7] & 0xf0)
    assert platform_x == 1120 and data[8] & 63 == 40

    coordinates = (51, 52, 81, 82)
    tiles = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
             for row in rows(OBSERVED / "columns.csv")
             if row["visit"] == "14" and int(row["world_column"]) in coordinates}
    assert (tiles[51][9], tiles[52][9], tiles[81][6], tiles[82][6]) == (16, 17, 16, 17)
    mouth = {x for x in range(800, 848) if (x + 3) // 16 == 51 and (x + 12) // 16 == 52}
    assert mouth == set(range(820, 829))

    trace = {int(row["frame"]): row for row in rows(OBSERVED / "trace.csv")
             if 15455 <= int(row["frame"]) <= 15917}
    checked = []
    for (column, area, entrance), frame in zip(gates, (15509, 15682)):
        before, row = trace[frame - 1], trace[frame]
        assert (int(row["area_pointer"]), int(row["entrance"])) == (area, entrance)
        assert (int(before["area_pointer"]), int(before["entrance"])) != (area, entrance)
        camera = coord(row, "camera_page", "camera_x")
        assert ((coord(before, "right_page", "right_x") + 48) & ~15) < column
        assert ((coord(row, "right_page", "right_x") + 48) & ~15) == column
        assert camera == column - 48 - 255
        checked.append(dict(column=column, area=area, entrance=entrance, frame=frame, camera=camera))
    assert (coord(trace[15564], "x_page", "x"), int(trace[15564]["x_sub"]), trace[15564]["y"]) == (842, 144, "144")
    assert (trace[15747]["engine"], trace[15917]["visit"], trace[15917]["engine"]) == ("3", "15", "8")
    descent_camera = max(mouth) + 48 * 3
    return dict(hashes={str(path.relative_to(ROOT)): sha for path, sha in paths.items()},
                movie_sha256=report["hashes"]["movie"], selectors=checked, mouth=[min(mouth), max(mouth)],
                platform_birth_x=platform_x, descent_camera_limit=descent_camera,
                descent_camera_shortfall=checked[1]["camera"] - descent_camera)


def early_trials():
    trials = [dict(id="stock-repeat", edits=[])]
    for launch, hold, pad in product(range(15536, 15544), (1, 3, 5, 7), (".......A", "R.....BA")):
        edits = []
        for start, end, mask in ((15536, launch, RB), (launch, launch + hold, pad),
                                 (launch + hold, 15554, NEUTRAL), (15554, 15559, DOWN),
                                 (15559, 15564, NEUTRAL)):
            if start < end:
                edits.append(dict(frame=start, length=end - start, buttons=mask))
        trials.append(dict(id=f"j{launch}-h{hold}-{'rb' if pad[0] == 'R' else 'neutral'}", edits=edits))
    assert len(trials) == 65
    return trials


def wait_trials():
    trials = [dict(id="stock-repeat", edits=[])]
    seed = next(trial["edits"] for trial in early_trials() if trial["id"] == "j15536-h1-neutral")
    for delay, hold, phase in product(range(0, 25, 4), (8, 12, 16, 20, 24), range(3)):
        launch = 15614 + delay
        controls = dict.fromkeys(range(15614, 15696), RB)
        controls.update(dict.fromkeys(range(launch, launch + hold), "R.....BA"))
        for frame in range(15635 + phase, 15693, 3):
            controls[frame] = "..D....A" if launch <= frame < launch + hold else DOWN
        edits = [*seed, dict(frame=15564, length=15614 - 15564, buttons=NEUTRAL)]
        edits.extend(dict(frame=frame, length=1, buttons=mask) for frame, mask in controls.items())
        trials.append(dict(id=f"wait-d{delay}-a{hold}-p{phase}", edits=edits))
    assert len(trials) == 106
    return trials


def config(wait=False):
    trials = wait_trials() if wait else early_trials()
    low_start, low_end = (15635, 15693) if wait else (15554, 15559)
    trace_start, trace_end = (15608, 15741) if wait else (15551, 15610)
    milestones = [
        dict(id="low-pipe", kind="diagnostic", start_frame=low_start, end_frame=low_end,
             when={**ROOM, "0x000e": 3, "0x006d": 3, "0x0086": {"min": 52, "max": 60}, "0x00ce": 144},
             previous={"0x000e": 8}),
        dict(id="room-one-reload", kind="diagnostic", start_frame=15690, end_frame=END,
             when={**ROOM, "0x000e": 8, "0x0750": 101, "0x0751": 1, "0x006d": 1},
             previous={"0x000e": 7}),
        dict(id="room-two", kind="section", start_frame=15690, end_frame=END,
             when={**ROOM, "0x000e": 8, "0x0750": 229, "0x0751": 7, "0x006d": 7},
             previous={"0x000e": 7}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, milestones=milestones,
                continuations=[], references={}, trace_windows=[dict(start_frame=trace_start, end_frame=trace_end)],
                limits=dict(max_episodes=107 if wait else 66, max_emulated_frames=58_000 if wait else 42_000))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "play"))
    parser.add_argument("--wait", action="store_true")
    args = parser.parse_args()
    source = references()
    job = config(args.wait)
    checked = validate_config(job, h.read_movie(MOVIE)[3])
    print(json.dumps(dict(source=source, bounds=checked["bounds"]), indent=2), flush=True)
    if args.action == "play":
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / ("wait-config.json" if args.wait else "config.json")
        output = OUT / ("wait-001" if args.wait else "run-001")
        with path.open("x") as stream:
            json.dump(job, stream, indent=2)
        subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(MOVIE),
                        "--config", str(path), "--out", str(output), "--timeout", "150"],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
