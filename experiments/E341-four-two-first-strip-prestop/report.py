#!/usr/bin/env python3
"""Verify and summarize the E341 model and pinned movie receipts."""

import csv
import json

import prestop
import recovery

ROOT, OUT = prestop.ROOT, prestop.OUT
digest = prestop.handoff.carry.digest


def json_at(path):
    return json.loads(path.read_text())


def samples(path, episode=None):
    with path.open(newline="") as stream:
        return {int(row["frame"]): bytes.fromhex(row["ram_hex"])
                for row in csv.DictReader(stream)
                if episode is None or row["episode_id"] == episode}


def main():
    tools = json_at(ROOT / "toolchain.json")
    native = json_at(OUT / "scout-001/run.json")
    native_trace = OUT / "scout-001/trace.csv"
    movie = ROOT / "experiments/E341-four-two-first-strip-prestop/candidates/rising-side-stop.fm2"
    assert native["status"] == "complete" and native["outputs_sha256"][native_trace.name] == digest(native_trace)
    assert digest(movie) == native["candidate_sha256"]["prestop-052.fm2"]
    pinned = json_at(OUT / "fceux-stop-001/validation.json")
    trace = OUT / "fceux-stop-001/trace.csv"
    assert pinned["status"] == "complete" and pinned["trace_sha256"] == digest(trace)
    assert pinned["hashes"]["movie"] == digest(movie)
    assert pinned["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
    assert pinned["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
    observed = samples(trace)
    assert observed == samples(native_trace, "prestop-052")
    assert list(observed) == list(range(6896, 6983))
    observations = []
    for frame in (6912, 6913, 6914, 6921, 6924, 6982):
        ram = observed[frame]
        pose, camera, timer = recovery.side.state(ram)
        observations.append(dict(frame=frame, x=pose.x16 / 16, y=ram[0xce], camera=camera,
                                 gap=pose.x16 // 16 - camera, speed=pose.speed, side_timer=timer))
    native_log = (OUT / "native.log").read_text()
    scout = json.loads(native_log[native_log.index("{"):])
    assert scout["counters"] == native["counters"]
    timing = json_at(OUT / "timing-e311-001/measurement.json")
    assert timing["full_completion"] and timing["published_convention_frame"] == 17868
    timing_trace = OUT / "timing-e311-001/trace.csv"
    with timing_trace.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    after_four_two = [row for row in rows if int(row["frame"]) >= 7000]
    source = next(int(row["frame"]) for row in after_four_two
                  if (row["world"], row["level"], row["engine"], row["area_pointer"]) == ("3", "1", "3", "47"))
    warp = next(int(row["frame"]) for row in after_four_two
                if (row["world"], row["level"], row["engine"], row["area_pointer"]) == ("7", "0", "3", "48"))
    ready = next(int(row["frame"]) for row in after_four_two
                 if (row["world"], row["level"], row["mode"], row["task"], row["engine"]) == ("7", "0", "1", "3", "8"))
    assert (source, warp, ready) == (7161, 7711, 7933)
    receipt = dict(
        relaxed=json_at(OUT / "screen.json"),
        descending=json_at(OUT / "descending.json")["screen"],
        scout=scout,
        exact=json_at(OUT / "exact.json"),
        witness=dict(movie_sha256=digest(movie), trace_sha256=pinned["trace_sha256"],
                     matching_full_ram_updates=len(observed), observations=observations),
        timing_control=dict(source_pipe=source, world_eight_pipe=warp, playable_eight_one=ready,
                            displayed_axe=timing["published_convention_frame"], events=timing["events"],
                            trace_sha256=digest(timing_trace)),
    )
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
