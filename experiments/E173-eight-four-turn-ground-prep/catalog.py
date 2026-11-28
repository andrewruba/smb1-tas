#!/usr/bin/env python3
"""Verify the Super Mario Bros. 8-4 turnaround comparison and replays."""

import csv
import json

from turn import OUT, ROOT, hop


HERE = ROOT / "experiments/E173-eight-four-turn-ground-prep"
WITNESSES = {4: "four-update-frontier.fm2", 5: "five-update-frontier.fm2"}


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def observation(frame, ram):
    speed, force, cache, facing, moving, running, timer = hop.ram_state(ram)
    return dict(frame=frame, x=hop.x_ticks(ram) / 16, y=ram[0xCE], raw_speed=speed,
                force=force, cache=cache, facing=facing, moving=moving, running=running,
                running_timer=timer, camera=hop.camera_x(ram), pointer=ram[0x750],
                entrance=ram[0x751], player_state=ram[0x1D])


def check_hold(hold, witness):
    folder = OUT / f"hold-{hold}"
    path = folder / "turn-model.json"
    model = read(path)
    arms = model["arms"]
    assert model["hold"] == hold and model["anchor_count"] == 128
    assert len(arms) == 4 and all(arm["complete"] for arm in arms)
    assert model["outbound_manifest_sha256"] == hop.digest(hop.OUT / "outbound-001/run.json")
    assert model["control_trace_sha256"] == hop.control()[1]

    native = folder / "replay-001"
    manifest_path = native / "run.json"
    report = read(manifest_path)
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    for name in ("trace.csv", "milestones.csv"):
        assert hop.digest(native / name) == report["outputs_sha256"][name]
    traces = {(row["episode_id"], int(row["frame"])): bytes.fromhex(row["ram_hex"])
              for row in rows(native / "trace.csv")}
    events = {(row["episode_id"], row["milestone_id"]): int(row["frame"])
              for row in rows(native / "milestones.csv")}
    leads = []
    for arm in arms:
        for index, lead in enumerate(arm["leaders"], 1):
            label = f"j{arm['jump']}-f{arm['floor']}-{index:02d}"
            terminal = observation(16532, traces[label, 16532])
            assert (terminal["x"] * 16, terminal["raw_speed"], terminal["force"], terminal["facing"]) == (
                lead["x_ticks"], lead["raw_speed"], lead["force"], lead["facing"])
            assert (terminal["y"], terminal["player_state"], terminal["pointer"], terminal["entrance"]) == (128, 0, 2, 0)
            assert events[label, "floor"] == arm["floor"] and events[label, "loaded"] <= 16532
            assert lead["x_ticks"] + hop.remaining_motion(lead["raw_speed"], 16532) == lead["bound_ticks"]
            leads.append((lead["bound_ticks"], label, terminal))
    assert len(leads) == report["counters"]["episodes"] - 1 == 8
    best_ticks, best, terminal = min(leads, key=lambda item: (item[0], item[1]))

    pinned = folder / "fceux-leading-001"
    toolchain = read(ROOT / "toolchain.json")
    validation = read(pinned / "validation.json")
    movie = HERE / "candidates" / witness
    assert validation["status"] == "complete" and (pinned / "complete.txt").read_text().strip() == "ok"
    assert validation["hashes"]["movie"] == hop.digest(movie) == report["candidate_sha256"][f"{best}.fm2"]
    assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert validation["trace_sha256"] == hop.digest(pinned / "trace.csv")
    fceux = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(pinned / "trace.csv")}
    assert list(fceux) == list(range(16501, 16533))
    assert all(traces[best, frame] == ram for frame, ram in fceux.items())
    checkpoints = [events[best, "loaded"], events[best, "floor"], 16532]

    return dict(hold=hold, modeled_updates=sum(arm["transitions"] for arm in arms),
                new_launch_poses=sum(arm["new_launches"] for arm in arms),
                loaded_terminal_poses=sum(arm["loaded"] for arm in arms),
                qualifying=sum(arm["qualifying"] for arm in arms),
                model_sha256=hop.digest(path), native_manifest_sha256=hop.digest(manifest_path),
                native_matches=len(leads), best_trial=best, best_relaxed_x=best_ticks / 16,
                selected_movie=str(movie.relative_to(HERE)), movie_sha256=hop.digest(movie),
                fceux_trace_sha256=validation["trace_sha256"], matching_full_ram_frames=len(fceux),
                checkpoints=[observation(frame, fceux[frame]) for frame in dict.fromkeys(checkpoints)])


if __name__ == "__main__":
    print(json.dumps(dict(deadline_frame=16548, latest_mouth_x=hop.MOUTH / 16,
                          observations=[check_hold(hold, movie) for hold, movie in WITNESSES.items()]), indent=2))
