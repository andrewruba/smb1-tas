#!/usr/bin/env python3
"""Verify the 4-2 approach, earlier entry, and equal-time NES replay evidence."""

from collections import Counter
import csv
import json

import return_route
from pipe import camera, position
from scout import HERE, OUT, ROOT, digest


APPROACH = "p6816-h4-offset0"
CORRECTION = "p6818-h4-offset1"
LATCH = "coast00-entry-7161-00"


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def observation(ram, frame):
    x, camera_x = position(ram) / 16, camera(ram)
    speed = ram[0x57]
    return dict(frame=frame, x=x, y=ram[0xCE], camera=camera_x, integer_separation=int(x) - camera_x,
                raw_x=speed if speed < 128 else speed - 256, force=ram[0x705], facing=ram[0x33],
                moving=ram[0x45], grounded=ram[0x1D] == 0, side_timer=ram[0x785], scroll=ram[0x6FF],
                world=ram[0x75F] + 1, level=ram[0x75C] + 1, engine=ram[0x0E], task=ram[0x772],
                area_type=ram[0x74E], pointer=ram[0x750], entrance=ram[0x751], frame_counter=ram[0x09])


def batch(name, changed):
    folder = OUT / f"{name}-001"
    path = folder / "run.json"
    run = read(path)
    assert run["status"] == "complete" and len(run["config"]["trials"]) == changed
    assert run["counters"]["episodes"] == changed + 1 and run["counters"]["control_replays"] == 1
    for filename in ("milestones.csv", "trace.csv"):
        assert digest(folder / filename) == run["outputs_sha256"][filename]
    milestones = Counter(f'{row["milestone_id"]}/{row["frame"]}' for row in rows(folder / "milestones.csv")
                         if row["episode_id"] != "baseline")
    return dict(manifest_sha256=digest(path), changed_histories=changed, counters=run["counters"],
                milestones=dict(sorted(milestones.items())), hashes=run["hashes_sha256"], outputs=run["outputs_sha256"])


def verify_hashes(report, movie):
    runtime = read(ROOT / "toolchain.json")
    assert report["status"] == "complete" and digest(movie) == report["hashes"]["movie"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]


def replay(label, movie, checkpoints):
    folder = OUT / f"fceux-{label}-001"
    report = read(folder / "validation.json")
    verify_hashes(report, movie)
    trace = folder / "trace.csv"
    assert digest(trace) == report["trace_sha256"]
    states = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    return dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"],
                checkpoints=[observation(states[frame], frame) for frame in checkpoints]), states


def overlap(label, episode, states, stop):
    trace = OUT / f"{label}-001/trace.csv"
    samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)
               if row["episode_id"] == episode and int(row["frame"]) <= stop}
    assert samples and all(len(ram) == 2048 and states[frame] == ram for frame, ram in samples.items())
    return len(samples)


def model_evidence(name):
    path = OUT / f"{name}-model.json"
    data = read(path)
    phases = data if isinstance(data, list) else [data]
    witnesses = [dict(coast_frames=phase.get("coast_frames", 0), **phase["witnesses"][0])
                 for phase in phases if phase["witnesses"]]
    return dict(sha256=digest(path), phases=len(phases), transitions=sum(p["transitions"] for p in phases),
                first_witness_per_phase=witnesses)


def main():
    names = {"early": 216, "later": 900, "carry-facing": 80, "carry-correction": 80,
             "phase": 3, "landing-phase": 7}
    batches = {name: batch(name, count) for name, count in names.items()}
    models = {name: model_evidence(name) for name in ("pipe", "phase", "landing-phase")}
    assert not models["pipe"]["first_witness_per_phase"] and not models["phase"]["first_witness_per_phase"]
    assert [item["coast_frames"] for item in models["landing-phase"]["first_witness_per_phase"]] == [0, 9, 18, 27]
    assert batches["landing-phase"]["milestones"] == {"same-approach/7152": 3, "warp-ready/7236": 4,
                                                       "zero-scroll-latch/7161": 4}

    approach, states = replay("leading-approach", HERE / "candidates/leading-approach.fm2",
                              (6797, 6798, 6799, 6813, 6814, 6843, 7150, 7152))
    approach["native_overlap"] = overlap("carry-facing", APPROACH, states, 7152)
    correction_movie = OUT / f"carry-correction-001/candidates/{CORRECTION}.fm2"
    correction, states = replay("extra-correction", correction_movie, (6799, 6814, 6815, 7152))
    correction["native_overlap"] = overlap("carry-correction", CORRECTION, states, 7152)
    phase3, _ = replay("phase3-approach", HERE / "candidates/phase3-approach.fm2", (6796, 7150, 7152))
    wider, states = replay("ranked-approach", HERE / "candidates/wider-approach.fm2", (6796, 7150, 7152))
    wider["native_overlap"] = overlap("agent-clip/native-ranked", "rank00-arc0", states, 7152)
    approach_points = [(p["checkpoints"][-1]["x"], p["checkpoints"][-1]["integer_separation"])
                       for p in (approach, correction, phase3, wider)]
    assert approach_points == [(1334.875, 132), (1333.1875, 133), (1335.25, 132), (1335.4375, 133)]

    movie = HERE / "candidates/world-eight-7711.fm2"
    assert movie.read_bytes() == return_route.compose()
    route, states = replay("retimed-roof", movie, (7151, 7160, 7161, 7209, 7236, 7710, 7711, 7912, 7933))
    route["native_source_overlap"] = overlap("landing-phase", LATCH, states, 7236)
    assert all((camera(states[f]), states[f][0x6FF], states[f][0x750], states[f][0x751]) == (1216, 0, 47, 0)
               for f in range(7161, 7210))
    assert next(f for f, r in states.items() if r[0x75F] == 7 and r[0x0E] == 3) == 7711
    assert next(f for f, r in states.items() if r[0x75F] == 7 and r[0x0E] == 8) == 7933

    # Record the tick missed by the fastest verified World 8 pipe entry.
    samples = (7711, 7759, 7760, 7761, 7766, 7767, 7788, 7914, 7933)
    transitions = [(states[frame][0x6DE], states[frame][0x73C],
                    states[frame][0x77F], states[frame][0x7A0]) for frame in samples]
    assert transitions == [
        (48, 12, 12, 0), (0, 12, 6, 0), (0, 0, 5, 0), (0, 0, 5, 0),
        (0, 6, 0, 0), (0, 7, 20, 7), (0, 7, 20, 6), (0, 8, 20, 7), (0, 12, 1, 7),
    ]
    assert all(states[frame][0x7A0] == 0 and states[frame][0x747] == 0
               for frame in range(7711, 7767))
    route["intermission"] = [
        dict(frame=frame, pipe_timer=pipe, screen_task=task, interval=interval, screen_timer=timer)
        for frame, (pipe, task, interval, timer) in zip(samples, transitions)
    ]

    folder = OUT / "timing-retimed-roof-001"
    timing = read(folder / "measurement.json")
    verify_hashes(timing, movie)
    assert timing["full_completion"] and digest(folder / "trace.csv") == timing["trace_sha256"]
    assert (timing["events"]["axe_handler"], timing["published_convention_frame"], timing["events"]["late_ending"]) == (
        17867, 17868, 18757)
    return dict(native_batches=batches, modeled_batches=models, leading_approach=approach,
                extra_correction=correction, phase3_approach=phase3, wider_approach=wider, world_eight_replay=route,
                full_run={key: timing[key] for key in ("hashes", "trace_sha256", "events", "underwater_ready_frame",
                                                        "published_convention_frame", "full_completion")})


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
