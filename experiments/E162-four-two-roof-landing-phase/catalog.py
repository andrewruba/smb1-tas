#!/usr/bin/env python3
"""Check and summarize the stock NES warp-roof landing evidence."""

import csv
import json

from scout import HERE, OUT, ROOT, digest
from turn import roof, rows


def read_json(path):
    return json.loads(path.read_text())


def pose(ram):
    return dict(x=roof.position(ram) / 16, y=ram[0xCE], raw_speed=roof.ram_state(ram)[0],
                force=ram[0x705], vertical_fraction=ram[0x416], collision=ram[0x490],
                player_state=ram[0x1D], warp_control=ram[0x6D6])


def check_turn(name, expected):
    model_path = OUT / f"{name}-model.json"
    model = read_json(model_path)
    assert tuple(model[key] for key in ("cap_states", "starts", "advances", "supports")) == expected
    assert model["qualifying"] == model["roof_recontacts"] == 0
    folder = OUT / f"{name}-001"
    manifest = read_json(folder / "run.json")
    assert manifest["counters"]["episodes"] == 21 and manifest["counters"]["control_replays"] == 1
    events = {(row["episode_id"], row["milestone_id"]): row for row in rows(folder, "milestones.csv")}
    leaders = model["leaders"]
    for index, lead in enumerate(leaders, start=1):
        episode = f"low-{index:02d}"
        start = bytes.fromhex(events[episode, "setup"]["ram_hex"])
        assert (roof.position(start), start[0x416], start[0x6D6]) == (15073, 0, 6)
        landing = events[episode, "support"]
        ram = bytes.fromhex(landing["ram_hex"])
        assert (int(landing["frame"]), roof.position(ram), roof.ram_state(ram)[:2]) == (
            lead["frame"], lead["x_ticks"], tuple(lead["motion"][:2]))
    return dict(cap_states=model["cap_states"], departures=model["starts"], advances=model["advances"],
                supports=model["supports"], qualifying=model["qualifying"],
                best_clear_projected_x=leaders[0]["bound_ticks"] / 16,
                best_contact_projected_x=next(lead["bound_ticks"] / 16 for lead in leaders if lead["contact"]),
                matched_native_landings=len(leaders), model_sha256=digest(model_path),
                native_run_sha256=digest(folder / "run.json"), source=manifest["source"])


def check_pinned(name, batch, episode, movie_name, expected_matches, checkpoints):
    folder = OUT / f"{batch}-001"
    source = read_json(folder / "run.json")
    native = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(folder, "trace.csv")
              if row["episode_id"] == episode}
    pinned = OUT / f"fceux-{name}-001"
    replay = read_json(pinned / "validation.json")
    movie = HERE / "candidates" / movie_name
    toolchain = read_json(ROOT / "toolchain.json")
    assert replay["status"] == "complete" and (pinned / "complete.txt").read_text().strip() == "ok"
    assert digest(movie) == replay["hashes"]["movie"] == source["candidate_sha256"][f"{episode}.fm2"]
    assert replay["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert replay["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert replay["trace_sha256"] == digest(pinned / "trace.csv")
    with (pinned / "trace.csv").open(newline="") as stream:
        saved = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    assert list(saved) == list(range(replay["start_frame"], replay["end_frame"] + 1))
    assert len(common := saved.keys() & native.keys()) == expected_matches
    assert all(saved[frame] == native[frame] for frame in common)
    return dict(movie=str(movie.relative_to(HERE)), movie_sha256=digest(movie),
                trace_sha256=replay["trace_sha256"], matching_full_ram_frames=len(common),
                checkpoints={frame: pose(saved[frame]) for frame in checkpoints})


def collect():
    scout = OUT / "scout-001"
    manifest = read_json(scout / "run.json")
    events = list(rows(scout, "milestones.csv"))
    activation = [row for row in events if row["milestone_id"] == "warp-control"]
    release = [row for row in events if row["milestone_id"] == "release-phase"]
    assert manifest["counters"]["episodes"] == 61 and manifest["counters"]["control_replays"] == 1
    assert len(activation) == len(release) == 61 and all(row["frame"] == "7596" for row in activation)
    assert all(roof.position(bytes.fromhex(row["ram_hex"])) == 15073 for row in release)
    phases = sorted({int(row["y_dummy"]) for row in release if row["episode_id"] != "baseline"})
    assert phases == [0, 48, 112, 136, 144, 192, 200, 216, 240, 248]

    narrow = check_turn("turn", (27, 324, 4_291_830, 45_502))
    wide = check_turn("wide", (76, 912, 10_013_284, 103_634))
    assert narrow["best_clear_projected_x"] == wide["best_clear_projected_x"] == 814.75
    assert narrow["best_contact_projected_x"] == wide["best_contact_projected_x"] == 820.125
    return dict(scout=dict(histories=60, landing_fractions=phases, activation_frame=7596,
                           setup_frame=7620, native_run_sha256=digest(scout / "run.json"),
                           source=manifest["source"]),
                initial_turn=narrow, wide_turn=wide, mouth_deadline=dict(frame=7710, maximum_x=812.9375),
                replays={
                    "zero_fraction_roof": check_pinned("phase", "scout", "j7542-a1", "zero-fraction-roof.fm2",
                                                       38, (7558, 7596, 7620)),
                    "clear_drop": check_pinned("drop", "wide", "low-01", "clear-drop.fm2", 43, (7620, 7660)),
                    "corner_contact": check_pinned("contact", "wide", "low-09", "corner-contact.fm2", 43,
                                                   (7620, 7640, 7661)),
                })


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
