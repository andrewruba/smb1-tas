#!/usr/bin/env python3
"""Reproduce the bounded 1-2 results and verify the retained rebound."""

from collections import Counter
import csv
import json

from clear import CASES, END, HERE, OUT, ROOT, digest, plan, pose, references, rows


WITNESS = "bounce-a1-neutral-edge-turn3704-hop0-cap0"
MOVIE = HERE / "candidates/middle-pipe-rebound.fm2"
MOUTH_EAST_EDGE = 2860.9375


def sample(frame, ram):
    x, y, speed, state, engine, camera, warp = pose(ram)
    return dict(frame=frame, x=x, y=y, speed=speed if speed < 128 else speed - 256,
                state=state, engine=engine, camera=camera, warp_control=warp)


def summarize(case):
    folder = OUT / ("roof-001" if case == "roof" else "rebound-002")
    manifest_path = folder / "run.json"
    report = json.loads(manifest_path.read_text())
    assert report["status"] == "complete" and report["config"] == plan(case)
    for name in ("milestones.csv", "episodes.csv", "trace.csv"):
        assert report["outputs_sha256"][name] == digest(folder / name)
    assert report["hashes_sha256"]["movie"] == digest(CASES[case][0])
    with (folder / "milestones.csv").open(newline="") as stream:
        marks = [row for row in csv.DictReader(stream) if row["episode_id"] != "baseline"]
    with (folder / "episodes.csv").open(newline="") as stream:
        endpoints = {row["episode_id"]: row for row in csv.DictReader(stream)}
    failed = Counter(row["first_failure_frame"] for name, row in endpoints.items()
                     if name != "baseline" and row["first_failure_engine"] == "11")
    return folder, endpoints, dict(
        native_manifest_sha256=digest(manifest_path), trace_sha256=report["outputs_sha256"]["trace.csv"],
        config_sha256=report["hashes_sha256"]["config"], counters=report["counters"],
        baseline_movie_sha256=report["hashes_sha256"]["movie"],
        changed_injuries_by_frame=dict(sorted(failed.items())),
        milestones={key: dict(histories=len(hits), earliest_frame=min(hits) if hits else None)
                    for key in ("middle-support", "past-plant-live", "warp-four", "world-four-pipe", "world-four-playable")
                    for hits in [[int(row["frame"]) for row in marks if row["milestone_id"] == key]]},
    )


def ordinary_bound(root, heights):
    assert len(heights) == 140 and max(heights) == 109
    assert root[0x57] == root[0x700] == 40
    for x in range(2912, 2977, 16):
        page, column = (x >> 8) & 1, (x >> 4) & 15
        base = 0x500 + page * 0xD0 + column
        assert all(root[base + row - 32] == 0 for row in range(48, 145, 16))

    # A one-update hold maximizes the ordinary descent. No terrain can interrupt it here.
    height, velocity = 128 * 256, -5 * 256
    for offset in range(1, 17):
        height += velocity
        velocity += 40 if offset == 1 else 144
        if velocity >= 4 * 256 + 128:
            velocity = 4 * 256
    assert height // 256 == max(heights)
    highest_screen_y_through_3717 = height // 256 + 3 * 5
    assert highest_screen_y_through_3717 == 124

    # A side correction can move one pixel west from nonnegative speed. Grant that
    # pixel whenever it improves the ordinary displacement, with speed left intact.
    fastest = [max(-40, 40 - 2 * offset) for offset in range(1, 61)]
    westward = sum(fastest[:19]) + sum(min(-16, speed) for speed in fastest[19:])
    max_west = pose(root)[0] + westward / 16
    assert westward == -912 and max_west == 2867.1875
    return dict(branch=3698, deadline=3758, branch_x=pose(root)[0],
                observed_max_y_on_3714=max(heights), max_y_bound_through_3717=highest_screen_y_through_3717,
                westward_projection=max_west, east_of_mouth=max_west - MOUTH_EAST_EDGE)


def main():
    previous = references()
    roof, rebound = (summarize(case) for case in CASES)
    folder, endpoints, rebound_info = rebound
    native_trace = {}
    deadline = []
    heights = []
    for name, frame, ram in rows(folder / "trace.csv"):
        if name == WITNESS:
            native_trace[frame] = ram
        if name != "baseline" and frame == 3714:
            heights.append(ram[0xCE])
        if name != "baseline" and frame == 3758 and (ram[0x0E], ram[0x6D6]) == (8, 4):
            deadline.append((pose(ram)[0], name))
    assert len(deadline) == 140 and min(deadline) == (2953.5625, WITNESS)
    assert digest(MOVIE) == digest(folder / "candidates" / f"{WITNESS}.fm2")
    terminal = bytes.fromhex(endpoints[WITNESS]["terminal_ram_hex"])

    validation = OUT / "fceux-rebound-001/validation.json"
    replay = json.loads(validation.read_text())
    trace = validation.with_name("trace.csv")
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert replay["status"] == "complete" and digest(trace) == replay["trace_sha256"]
    assert replay["hashes"]["movie"] == digest(MOVIE)
    assert replay["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert replay["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    pinned = {frame: ram for _, frame, ram in rows(trace)}
    assert list(pinned) == list(range(3698, END + 1))
    assert len(native_trace) == 59 and all(pinned[frame] == ram for frame, ram in native_trace.items())
    assert pinned[END] == terminal
    assert not any(ram[0x075F] == 3 and ram[0x075C] == 0 for ram in pinned.values())
    assert pose(pinned[3699]) == (2926.6875, 123, 40, 1, 8, 2796, 1)
    assert pose(pinned[3707]) == (2946.0625, 100, 36, 1, 8, 2816, 4)

    first_attempt = OUT / "rebound-001/runner.log"
    assert "Milestone already true at episode branch" in first_attempt.read_text()
    old_config = json.loads((OUT / "rebound.json").read_text())
    fixed = plan("rebound")
    assert fixed["milestones"][0].pop("previous") == {"0x001d": {"min": 1, "max": 2}}
    assert old_config == fixed

    result = dict(prior_e227_contacts=previous, roof=roof[2], rebound=rebound_info,
                  rebound_first_attempt=dict(log_sha256=digest(first_attempt), changed_histories=0,
                                             repaired_predicate="middle-support previous airborne state"),
                  witness=dict(episode=WITNESS, movie=str(MOVIE.relative_to(HERE)),
                               hashes=replay["hashes"], trace_sha256=replay["trace_sha256"],
                               matching_full_ram_frames=len(native_trace) + 1,
                               checkpoints=[sample(frame, pinned[frame]) for frame in
                                            (3698, 3699, 3703, 3707, 3714, 3733, 3758, 3766, 4010)],
                               east_of_mouth_on_3758=pose(pinned[3758])[0] - MOUTH_EAST_EDGE),
                  ordinary_return_bound=ordinary_bound(pinned[3698], heights))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
