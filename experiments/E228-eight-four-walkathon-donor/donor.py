#!/usr/bin/env python3
"""Verify unchanged author archives and compare their 8-4 pipe contacts."""

import argparse
import csv
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import subprocess
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E228"
SOURCES = json.loads((HERE / "sources.json").read_text())
WORKER = ROOT / "experiments/E017-acceleration-physics/physics/trace.lua"
WORKER_SHA = "5ae9759abb3e9514dc92d15852bdd051a3cee4ff7530536218f73a404d2dd0b5"
COMPARATORS = {
    "E085": ("E085-eight-four-walkathon-pipes", "9062d9c7713b706bf2b1331fcfad933c5fb392e66473d0fa96e48cfee6417027"),
    "E129": ("E129-eight-four-raised-side-clearance", "2a09d241b68997c78f114207010857a1bd9acd0214a70834de4faf71a40c4519"),
    "E165": ("E165-eight-four-raised-pipe-approach", "550c74ccad224babc437ad9b6978c3d9fe7e8fac9dcd2a4eaf7c1cd73b32592c"),
}
LATER_MOVIE = ROOT / "experiments/E043-screen-edge-ending/source/mars608-happylee-10180S.fm2"
LATER_MOVIE_SHA = "5c0e6031e36509fc0638dfd0ff440162459a49a742441e3cdb9f02f602c3b59a"
LATER_TRACE = ROOT / "local/experiments/E085/newer-001/trace.csv"
LATER_TRACE_SHA = "cff9cafba1c8f27c43b22bb8170f9a4dc5d0be7043e82fa00e45799f5ec3334c"
LOG_COUNT, TIMEOUT = 5000, 145


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def movie_path(case, extract=False):
    source = SOURCES[case]
    archive = OUT / "source" / f"{case}.zip"
    movie = OUT / "source" / f"{case}.fm2"
    assert digest(archive) == source["archive_sha256"]
    with ZipFile(archive) as bundle:
        assert bundle.namelist() == [source["member"]] and bundle.testzip() is None
        movie_bytes = bundle.read(source["member"])
    assert sha256(movie_bytes).hexdigest() == source["movie_sha256"]
    lines = movie_bytes.splitlines()
    assert lines[0] == b"version 3" and not any(line.startswith(b"savestate ") for line in lines)
    assert all(line in lines for line in (b"palFlag 0", b"FDS 0", b"port0 1", b"port1 1", b"port2 0",
                                          b"romChecksum base64:jjYwGG411HcjG/j9UOVM3Q=="))
    pads = [line.split(b"|") for line in lines if line.startswith(b"|")]
    assert len(pads) == source["input_rows"] and all(pad[2][6:7] != b"B" for pad in pads)
    assert [[frame, int(row[1])] for frame, row in enumerate(pads, 1) if row[1] != b"0"] == source["commands"]
    if extract and not movie.exists():
        with movie.open("xb") as stream:
            stream.write(movie_bytes)
    assert digest(movie) == source["movie_sha256"]
    return movie


def runtime_pins():
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    binary = Path(toolchain["fceux"]["binary_path"])
    rom = ROOT / toolchain["baseline"]["local_rom_path"]
    assert digest(binary) == toolchain["fceux"]["binary_sha256"]
    assert digest(rom) == toolchain["baseline"]["rom_file_sha256"]
    assert digest(WORKER) == WORKER_SHA
    return binary, rom


def bounds(case):
    last = SOURCES[case]["input_rows"]
    return last - LOG_COUNT + 1, last


def rows(path):
    with path.open(newline="") as stream:
        return {int(row["frame"]): {name: int(value) for name, value in row.items()}
                for row in csv.DictReader(stream)}


def play(case, movie, binary, rom):
    first, last = bounds(case)
    out = OUT / f"{case}-001"
    out.mkdir(parents=True, exist_ok=False)
    config = out / "config"
    config.mkdir()
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    qt_config = out / "qt-config/TasEmulators.org"
    qt_config.mkdir(parents=True)
    (qt_config / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(WORKER), str(rom)]
    env = dict(os.environ, SMB1_PHYSICS_OUT=str(out), SMB1_PHYSICS_START=str(first),
               SMB1_PHYSICS_END=str(last), FCEUX_CONFIG_DIR=str(config), XDG_CONFIG_HOME=str(qt_config.parent))
    pins = {key: digest(path) for key, path in dict(movie=movie, rom=rom, emulator=binary, worker=WORKER).items()}
    receipt = dict(status="running", start_frame=first, end_frame=last, command=command, hashes=pins)
    try:
        with (out / "run.log").open("w") as log:
            subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                           check=True, timeout=TIMEOUT)
        assert (out / "complete.txt").read_text() == "ok\n"
        trace = out / "trace.csv"
        assert list(rows(trace)) == list(range(first, last + 1))
        receipt.update(status="complete", trace_sha256=digest(trace))
        print(json.dumps(dict(case=case, status="complete", first=first, last=last)))
    except Exception as error:
        receipt.update(status="failed", error=str(error))
        raise
    finally:
        (out / "validation.json").write_text(json.dumps(receipt, indent=2) + "\n")


def x(row):
    return row["x_page"] * 256 + row["x"] + row["x_sub"] / 256


def signed(value):
    return value if value < 128 else value - 256


def pose(row, start):
    return dict(frame=row["frame"], elapsed=row["frame"] - start, x=x(row), y=row["y"],
                raw_speed=signed(row["x_speed"]), cached_speed=row["x_absolute"], force=row["x_force"],
                y_speed=signed(row["y_speed"]), state=row["state"], side_timer=row["side_timer"],
                collision=row["collision"], camera=row["camera_page"] * 256 + row["camera_x"],
                effective_down=bool(row["ud"] & 4), pad=row["saved_pad"],
                destination=[row["area_pointer"], row["entrance_page"]])


def playable(row):
    return tuple(row[key] for key in ("world", "level", "mode", "task", "engine", "area_type")) == (7, 3, 1, 3, 8, 3)


def measure(case, binary, rom):
    out = OUT / f"{case}-001"
    receipt = json.loads((out / "validation.json").read_text())
    trace = out / "trace.csv"
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == digest(trace)
    assert receipt["hashes"] == {"movie": SOURCES[case]["movie_sha256"], "rom": digest(rom),
                                 "emulator": digest(binary), "worker": WORKER_SHA}
    observed = rows(trace)
    first, last = bounds(case)
    assert list(observed) == list(range(first, last + 1))
    start = next(frame for frame, row in observed.items() if playable(row) and x(row) == 1848)
    fish = next(frame for frame, row in observed.items() if frame > start and playable(row) and x(row) == 3128)
    latch = max(frame for frame in range(start + 1, fish) if playable(observed[frame - 1])
                and observed[frame]["engine"] == 3 and 2436 <= int(x(observed[frame])) <= 2444
                and observed[frame]["y"] == 64)
    assert observed[latch]["ud"] & 4
    foothold = next(frame for frame in range(start + 1, latch + 1) if 2417 <= x(observed[frame]) < 2446
                    and observed[frame]["state"] == 0 and observed[frame]["y"] in (64, 96, 112))
    top = next(frame for frame in range(foothold, latch + 1) if observed[frame]["state"] == 0
               and observed[frame]["y"] == 64)
    return dict(movie_sha256=receipt["hashes"]["movie"], trace_sha256=receipt["trace_sha256"],
                frames_logged=len(observed), room_control=pose(observed[start], start),
                first_wall_or_top_support=pose(observed[foothold], start),
                support_to_top=[pose(observed[frame], start) for frame in range(foothold - 1, top + 1)],
                top=pose(observed[top], start), before_latch=pose(observed[latch - 1], start),
                latch=pose(observed[latch], start),
                fish_room_control=pose(observed[fish], start),
                room_to_latch=latch - start, room_to_fish=fish - start, latch_to_fish=fish - latch)


def comparisons():
    data = {}
    for name, (folder, expected) in COMPARATORS.items():
        path = ROOT / "experiments" / folder / "evidence.json"
        assert digest(path) == expected
        data[name] = json.loads(path.read_text())
    return data


def later_donor_comparison(movie, measured):
    assert digest(LATER_MOVIE) == LATER_MOVIE_SHA
    assert digest(LATER_TRACE) == LATER_TRACE_SHA

    def masks(path):
        return [line.split(b"|")[2] for line in path.read_bytes().splitlines() if line.startswith(b"|")]

    old_start, later_start, shared = 88914, 22038, 420
    authored = masks(movie)[old_start:old_start + shared]
    assert authored == masks(LATER_MOVIE)[later_start:later_start + shared]
    result = dict(walkathon_2676M_controller_1_frames=[old_start + 1, old_start + shared],
                  walkathon_10180S_controller_1_frames=[later_start + 1, later_start + shared],
                  exact_controller_1_masks=shared, mask_sequence_sha256=sha256(b"\n".join(authored)).hexdigest(),
                  later_movie_sha256=LATER_MOVIE_SHA, later_trace_sha256=LATER_TRACE_SHA)

    old_trace = rows(OUT / "2676M-001/trace.csv")
    later_trace = rows(LATER_TRACE)
    fields = ("x_page", "x", "x_sub", "y", "y_high", "state", "engine", "x_speed", "x_force", "x_absolute",
              "facing", "moving", "side_timer", "collision", "y_speed", "y_fraction", "y_dummy",
              "camera_page", "camera_x", "area_pointer", "entrance_page", "saved_pad")
    actual_start = measured["room_control"]["frame"]
    comparable = min(shared, measured["room_to_latch"])
    differences = [offset for offset in range(1, comparable + 1)
                   if any(old_trace[actual_start + offset][key] != later_trace[later_start + offset][key]
                          for key in fields)]
    result.update(actual_2676M_room_two_control=actual_start, compared_movement_fields=list(fields),
                  compared_updates=comparable, matching_updates=comparable - len(differences),
                  differences_at_elapsed_updates=differences)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("extract", "check", "play", "inspect"))
    parser.add_argument("case", nargs="?", choices=tuple(SOURCES))
    args = parser.parse_args()
    if (args.action == "play") != (args.case is not None):
        parser.error("Select one public movie for play. Other actions check both movies.")
    movies = {case: movie_path(case, extract=args.action == "extract") for case in SOURCES}
    existing = comparisons()
    binary, rom = runtime_pins()
    if args.action == "play":
        play(args.case, movies[args.case], binary, rom)
        return
    if args.action in ("extract", "check"):
        print(json.dumps(dict(emulation=False, movie_rows={case: SOURCES[case]["input_rows"] for case in movies},
                              logged_frame_bounds={case: bounds(case) for case in movies}, max_playbacks=2,
                              max_logged_rows_per_movie=LOG_COUNT, timeout_seconds_per_movie=TIMEOUT)))
        return
    measured = {case: measure(case, binary, rom) for case in SOURCES}
    older, newer = measured["1895M"], measured["2676M"]
    reference = {key: source["rooms"]["second"] for key, source in existing["E085"]["observations"].items()}
    print(json.dumps(dict(
        sources=SOURCES, comparators_sha256={key: value[1] for key, value in COMPARATORS.items()},
        playbacks=measured, predecessor_delta={key: older[key] - newer[key] for key in ("room_to_latch", "room_to_fish")},
        later_donor_identity=later_donor_comparison(movies["2676M"], newer),
        e085_room_two=reference, e085_rebound=existing["E085"]["walkathon_same_elapsed_checkpoints"]["second"],
        e129_original_start=existing["E129"]["original_start"],
        e165_closest=existing["E165"]["reverse"]["closest_on_deadline"], changed_input_histories=0,
    ), indent=2))


if __name__ == "__main__":
    main()
