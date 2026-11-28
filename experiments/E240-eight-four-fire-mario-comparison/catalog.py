#!/usr/bin/env python3
"""Compare the 8-4 room and raised-pipe timing of the original movies."""

import json
from pathlib import Path

from observe import DRIVER, OUT, ROOT, SOURCES, WORKER, checked, digest, load, rows, window
import observe_long


BASELINE = ROOT / "local/experiments/E017/physics-baseline-001"
NEAR_MISS = ROOT / "local/experiments/E129/fceux-three-update-arc-001"
REFERENCE = {"castle": 15223, "room_two": 15917, "raised_latch": 16184, "fish": 16354,
             "fish_load": 16515, "fish_latch": 16549, "water": 16719, "final_room": 17589,
             "internal_axe": 17867}


def world_x(ram):
    return ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256


def signed(value):
    return value if value < 128 else value - 256


def sample(frame, ram):
    return dict(frame=frame, x=world_x(ram), y=ram[0xCE], state=ram[0x1D],
                raw_speed=signed(ram[0x57]), cached_speed=ram[0x700], force=ram[0x705],
                sides=ram[0x490], camera=ram[0x71A] * 256 + ram[0x71C], size=ram[0x754],
                status=ram[0x756], crouch=ram[0x714], effective_down=bool(ram[0x0B] & 4),
                engine=ram[0x0E], mode=ram[0x770], destination=[ram[0x750], ram[0x751]])


def capture(folder, movie_hash, runtime, worker=WORKER, driver=DRIVER):
    report = load(folder / "validation.json")
    path = folder / "trace.csv"
    assert report["status"] == "complete" and report["trace_sha256"] == digest(path)
    for name, value in dict(rom=runtime["baseline"]["rom_file_sha256"], movie=movie_hash,
                            emulator=runtime["fceux"]["binary_sha256"], worker=digest(worker),
                            driver=digest(driver)).items():
        assert report["hashes"][name] == value, (folder, name)
    frames = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)}
    assert list(frames) == list(range(report["start_frame"], report["end_frame"] + 1))
    return report, frames


def room(ram, area_type, x):
    return tuple(ram[address] for address in (0x75F, 0x75C, 0x770, 0x772, 0x0E, 0x74E, 0x57)) == (
        7, 3, 1, 3, 8, area_type, 0) and world_x(ram) == x


def controls(runtime):
    path = BASELINE / "trace.csv"
    report = load(BASELINE / "validation.json")
    assert report["status"] == "complete" and report["trace_sha256"] == digest(path)
    assert report["hashes"]["movie"] == runtime["baseline"]["movie_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    points = {int(row["frame"]): row for row in rows(path) if int(row["frame"]) in REFERENCE.values()}
    assert all((row["world"], row["level"]) == ("7", "3") for row in points.values())
    for label, x in (("castle", 40), ("room_two", 1848), ("fish", 3128), ("water", 56), ("final_room", 4152)):
        row = points[REFERENCE[label]]
        assert (row["engine"], row["task"], row["mode"]) == ("8", "3", "1")
        assert 256 * int(row["x_page"]) + int(row["x"]) == x
    assert points[16184]["engine"] == points[16549]["engine"] == "3" and points[17867]["mode"] == "2"
    assert (points[16515]["area_pointer"], points[16515]["entrance_page"]) == ("2", "0")
    receipt, near = capture(NEAR_MISS, digest(ROOT / "experiments/E129-eight-four-raised-side-clearance/candidates/three-update-arc.fm2"), runtime)
    attempt = sample(16183, near[16183])
    assert attempt["x"] == 2435.9375 and attempt["y"] == 64 and attempt["effective_down"]
    return dict(splits=REFERENCE, physics_sha256=report["trace_sha256"],
                down_witness=attempt, down_trace_sha256=receipt["trace_sha256"])


def one_movie(case, runtime):
    data, pads = checked(case)
    movie = OUT / "source" / f"{case}.fm2"
    assert movie.read_bytes() == data
    if case == "3665M":
        receipt, frames = capture(OUT / "3665M-001", digest(movie), runtime)
    else:
        receipt, frames = capture(OUT / "3728M-002", digest(movie), runtime,
                                  observe_long.WORKER, Path(observe_long.__file__))
    assert (receipt["start_frame"], receipt["end_frame"]) == window(case)
    splits = {}
    for label, area, x in (("castle", 3, 40), ("room_two", 3, 1848), ("fish", 3, 3128),
                           ("water", 0, 56), ("final_room", 3, 4152)):
        splits[label] = next(frame for frame, ram in frames.items() if room(ram, area, x))
    first, second, fish, water, dry = (splits[name] for name in ("castle", "room_two", "fish", "water", "final_room"))
    assert first < second < fish < water < dry
    splits["raised_latch"] = next(f for f in range(second + 1, fish)
                                  if frames[f][0x0E] == 3 and frames[f - 1][0x0E] == 8)
    splits["fish_latch"] = next(f for f in range(fish + 1, water)
                                if frames[f][0x0E] == 3 and frames[f - 1][0x0E] == 8 and frames[f][0x750] == 2)
    splits["fish_load"] = next(f for f in range(fish + 1, splits["fish_latch"] + 1)
                               if (frames[f][0x750], frames[f][0x751]) == (2, 0))
    for label, destination in (("raised_latch", [101, 12]), ("fish_latch", [2, 0])):
        row = sample(splits[label], frames[splits[label]])
        assert row["effective_down"] and row["destination"] == destination
    splits["internal_axe"] = next(f for f in range(dry + 1, max(frames))
                                   if frames[f - 1][0x770] == 1 and frames[f][0x770] == 2)
    splits["ending"] = next(f for f in range(splits["internal_axe"], max(frames) + 1)
                             if tuple(frames[f][a] for a in (0x75F, 0x75C, 0x770, 0x772, 0x7A1)) == (7, 3, 2, 4, 0))
    wall = next(f for f in range(second + 1, fish) if 2400 <= world_x(frames[f]) < 2432
                and frames[f][0x1D] == 0 and frames[f][0xCE] in (80, 96, 112))
    top = next(f for f in range(wall + 1, fish) if 2420 <= world_x(frames[f]) < 2445
               and frames[f][0x1D] == 0 and frames[f][0xCE] == 64)
    latch = splits["raised_latch"]
    detail = [dict(elapsed=f - second, p1=pads[f - 1][2].decode(), **sample(f, frames[f]))
              for f in range(wall, latch + 1)]
    rooms = (first, second, fish, water, dry, splits["internal_axe"])
    power = [dict(first_frame=a, status=sorted({frames[f][0x756] for f in range(a, b)}),
                  size=sorted({frames[f][0x754] for f in range(a, b)}))
             for a, b in zip(rooms[:-1], rooms[1:])]
    result = dict(trace_sha256=receipt["trace_sha256"], movie_sha256=digest(movie), splits=splits,
                  elapsed_rooms=[b - a for a, b in zip(rooms[:-1], rooms[1:])], power=power,
                  wall=sample(wall, frames[wall]), top=sample(top, frames[top]),
                  earlier_deadline=sample(second + 266, frames[second + 266]), raised=detail,
                  fish_turn={name: sample(fish + offset, frames[fish + offset])
                             for name, offset in (("load", splits["fish_load"] - fish), ("landing", 177),
                                                  ("launch-prep", 178), ("earlier-deadline", 194))})
    return result, pads[second:latch]


def main():
    runtime = load(ROOT / "toolchain.json")
    reference = controls(runtime)
    results, inputs = {}, []
    for case in SOURCES:
        result, moves = one_movie(case, runtime)
        results[case] = result
        inputs.append(moves)
    differences = [i for i, (one, two) in enumerate(zip(*inputs), 1) if one[2] != two[2]]
    failed = OUT / "3728M-001"
    assert load(failed / "validation.json")["status"] == "failed"
    assert (failed / "trace.csv").stat().st_size == 0
    print(json.dumps(dict(reference=reference, movies=results,
                          room_two_pad_rows_compared=min(map(len, inputs)),
                          differing_room_two_pad_updates=differences,
                          incomplete_first_3728M_sha256=digest(failed / "validation.json")), indent=2))


if __name__ == "__main__":
    main()
