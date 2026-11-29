#!/usr/bin/env python3
"""Measure full running speed and horizontal platform carry on the same update."""

from collections import defaultdict
import csv
from hashlib import file_digest, sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
NATIVE = LOCAL / "E277/native-001"
PINNED = LOCAL / "E277/fceux-selected-001"
SELECTED = "run-15669"
FIRST, LAST = 15623, 15735


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def world_x256(ram, page, integer, fraction):
    return (256 * ram[page] + ram[integer]) * 256 + ram[fraction]


def pose(frame, trace):
    ram = trace[frame]
    x = world_x256(ram, 0x6D, 0x86, 0x400)
    platform = world_x256(ram, 0x72, 0x8B, 0x405)
    speed = (ram[0x57] + 128) % 256 - 128
    carry = (ram[0x3A1] + 128) % 256 - 128
    before = trace.get(frame - 1)
    delta = None
    platform_step = None
    if before is not None:
        delta = (x - world_x256(before, 0x6D, 0x86, 0x400)) / 256
        platform_step = platform // 256 - world_x256(before, 0x72, 0x8B, 0x405) // 256
    return dict(frame=frame, x=x / 256, y=ram[0xCE], state=ram[0x1D], engine=ram[0x0E],
                raw_speed=speed, carry=carry, delta_x=delta, platform_x=platform / 256,
                platform_id=ram[0x1A], platform_step=platform_step, support_slot=ram[0x3A6],
                camera=256 * ram[0x71A] + ram[0x71C])


def supported(p):
    return (p["platform_id"], p["support_slot"], p["engine"], p["state"], p["y"]) == (40, 4, 8, 0, 176)


def compare(trace):
    poses = [pose(frame, trace) for frame in trace]
    support = [p for p in poses if supported(p)]
    for p in support:
        assert p["carry"] == p["platform_step"]
        assert p["delta_x"] == p["raw_speed"] / 16 + p["carry"]
    fast = [p for p in support if (p["raw_speed"], p["carry"], p["delta_x"]) == (40, 1, 3.5)]
    return dict(first_contact=support[0], last_contact=support[-1], full_running_plus_carry=fast)


def stock_route(toolchain):
    archive = LOCAL / "E025/fresh-r000-001"
    trace = archive / "trace.csv"
    validation = read_json(archive / "validation.json")
    assert validation["status"] == "complete" and validation["input_interventions"] == 0
    assert validation["hashes"]["movie"] == toolchain["baseline"]["movie_sha256"]
    assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert digest(trace) == validation["output_sha256"][trace.name]

    platforms = {}
    room_two_selection = None
    for row in rows(trace):
        frame, visit = int(row["frame"]), int(row["visit"])
        if visit == 14 and room_two_selection is None and (row["area_pointer"], row["entrance"]) == ("229", "7"):
            room_two_selection = dict(frame=frame, camera=256 * int(row["camera_page"]) + int(row["camera_x"]))
        for slot in range(6):
            actor = int(row[f"enemy_id{slot}"])
            if not int(row[f"enemy_flag{slot}"]) or not 0x24 <= actor <= 0x2C:
                continue
            x = 256 * int(row[f"enemy_page{slot}"]) + int(row[f"enemy_x{slot}"])
            span = platforms.setdefault((visit, slot, actor), [frame, frame, x, x])
            span[1:] = [frame, min(span[2], x), max(span[3], x)]
    observed = [dict(visit=visit, slot=slot, actor_id=actor, first=first, last=last, min_x=low, max_x=high)
                for (visit, slot, actor), (first, last, low, high) in sorted(platforms.items())]
    assert room_two_selection == dict(frame=15682, camera=1025)
    assert [(p["visit"], p["slot"], p["actor_id"]) for p in observed if p["actor_id"] in (0x28, 0x2A)] == [(14, 4, 0x28)]
    return dict(trace_sha256=digest(trace), platforms=observed, first_room_two_selection=room_two_selection,
                earliest_ordinary_positive_carry_camera_update=15566 + 120 + 1)


def report():
    native = read_json(NATIVE / "run.json")
    pinned = read_json(PINNED / "validation.json")
    toolchain = read_json(ROOT / "toolchain.json")
    archive = LOCAL / "E076/cross-001"
    archive_run = read_json(archive / "run.json")
    native_trace, pinned_trace = NATIVE / "trace.csv", PINNED / "trace.csv"
    archive_trace = archive / "trace.csv"
    assert native["status"] == pinned["status"] == archive_run["status"] == "complete"
    assert native["hashes_sha256"]["config"] == digest(HERE / "replay.json")
    assert native["hashes_sha256"]["movie"] == toolchain["baseline"]["movie_sha256"]
    assert native["hashes_sha256"]["rom"] == pinned["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert pinned["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert digest(native_trace) == native["outputs_sha256"]["trace.csv"]
    assert digest(archive_trace) == archive_run["outputs_sha256"]["trace.csv"]
    assert digest(pinned_trace) == pinned["trace_sha256"]
    movie = f"{SELECTED}.fm2"
    movie_hash = digest(NATIVE / "candidates" / movie)
    assert movie_hash == pinned["hashes"]["movie"] == native["candidate_sha256"][movie]

    traces = defaultdict(dict)
    for row in rows(native_trace):
        traces[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    original = traces["baseline"]
    for trace in traces.values():
        assert list(trace) == list(range(FIRST, LAST + 1)) and trace[FIRST] == original[FIRST]
        assert all(len(ram) == 2048 for ram in trace.values())
    archived = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(archive_trace)
                if row["episode_id"] == "baseline" and 15645 <= int(row["frame"]) <= LAST}
    assert len(archived) == 91 and all(original[f] == ram for f, ram in archived.items())
    replayed = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(pinned_trace)}
    assert replayed == traces[SELECTED]

    scores = {trial: compare(trace) for trial, trace in traces.items()}
    first = scores[SELECTED]["first_contact"]
    assert scores[SELECTED]["full_running_plus_carry"] == [first]
    assert native["counters"] == dict(episodes=6, control_replays=1, emulated_frames=16407, comparison_frames=112)
    return dict(definition_commit=native["source"]["commit"], source_sha256=digest(ROOT / "external/smb1-disassembly/src/prg.asm"),
                native_hashes=native["hashes_sha256"], native_counters=native["counters"],
                pinned_hashes=pinned["hashes"], selected=SELECTED, original_root=pose(FIRST, original),
                original_root_sha256=sha256(original[FIRST]).hexdigest(), trials=scores,
                selected_before=pose(first["frame"] - 1, replayed), selected_after=pose(first["frame"] + 1, replayed),
                trace_sha256=dict(native=digest(native_trace), pinned=digest(pinned_trace), archive=digest(archive_trace)),
                matched_ram_frames=dict(pinned=len(replayed), archived_baseline=len(archived)),
                stock_route=stock_route(toolchain))


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
