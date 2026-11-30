#!/usr/bin/env python3
"""Read verified PRG0 and pinned gameplay to bound two ordinary 4-2 routes."""

from pathlib import Path
import json
import re
import sys


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
EXPERIMENTS = ROOT / "experiments"
sys.path.insert(0, str(EXPERIMENTS / "E320-four-two-fast-release-source"))
import carry


E311 = EXPERIMENTS / "E311-four-two-native-remake-start/candidates/remake-from-r000.fm2"
E320 = EXPERIMENTS / "E320-four-two-fast-release-source/candidates/earliest-distinct-entry.fm2"
MAIN_START = 6584
DEADLINE = 7710
RAW_CAP = 40
TICKS = 16
SELECTED_WORLD = 3
STREAMS = ("L_UndergroundArea2", "L_UndergroundArea3", "E_UndergroundArea2", "E_UndergroundArea3")
PINS = {
    "main": (E311, "E311/fceux-transfer-001", "192f82846d338f925eaf93a8cb81086429cdc2ed407f4140b370aa3c35be9b79",
             "a3a4e19b8283b40b31cd1c37924ce74de6762621f87ddf471ede68fa8b267afb"),
    "bonus": (E320, "E320/fceux-earliest-distinct-entry-001", "80327f0940442e85fc92d04c6de7b4def1740c95ae21004a72e19e5dcb4ac693",
              "76326edb260f5bc8a5581f21525e3d33e61271158c7d37b7f6092cd4a05197b1"),
}


def read_sources():
    toolchain = carry.load(ROOT / "toolchain.json")
    source = ROOT / toolchain["game_disassembly"]["source_path"]
    verification = toolchain["game_disassembly"]["verification"]
    listing = ROOT / verification["assembly_listing_path"]
    original = ROOT / toolchain["baseline"]["local_rom_path"]
    assembled = ROOT / verification["generated_rom_path"]
    prg = source / "src/prg.asm"
    files = {"prg": prg, "listing": listing, "original_rom": original, "assembled_rom": assembled}
    hashes = {role: carry.digest(path) for role, path in files.items()}
    assert hashes == dict(prg=verification["source_files_sha256"]["src/prg.asm"],
                          listing=verification["assembly_listing_sha256"],
                          original_rom=toolchain["baseline"]["rom_file_sha256"],
                          assembled_rom=verification["generated_rom_sha256"])
    rom = assembled.read_bytes()
    assert rom == original.read_bytes() and rom[:6] == b"NES\x1a\x02\x01" and not rom[6] & 4
    labels = {label: int(address, 16) for address, label in re.findall(
        r"^([0-9A-F]{5})\s+(\w+):\s*$", listing.read_text(), re.MULTILINE)}

    def table(label, length):
        address = labels[label]
        assert 0x8000 <= address and address + length <= 0x10000
        offset = 16 + address - 0x8000
        return rom[offset:offset + length]

    streams = {}
    for label in STREAMS:
        filename = "objects.asm" if label.startswith("L_") else "enemies.asm"
        file = source / "src/levels" / filename
        declarations = file.read_text().split(f"{label}:\n", 1)[1].split("\n\n", 1)[0]
        encoded = bytes(int(token, 16) for token in re.findall(r"\$([0-9a-f]{2})", declarations))
        assert encoded == table(label, len(encoded)), label
        streams[label] = encoded
        hashes[filename] = carry.digest(file)
    return streams, table, labels, hashes


def decode(data, area):
    """Decode the room's map stream or enemy stream with its own page rules."""
    end_marker = 0xFD if area else 0xFF
    position = 2 if area else 0
    page = 0
    result = []
    while data[position] != end_marker:
        first, second = data[position:position + 2]
        row = first & 15
        length = 3 if not area and row == 14 else 2
        record = data[position:position + length]
        assert len(record) == length
        position += length
        page_command = (row == 13 and not second & 64) if area else row == 15
        if second & 128:
            page += 1
        elif page_command:
            page = second & (31 if area else 63)
        x = page * 256 + (first & 240)
        assert not page_command or not second & 128, (record, x)
        result.append(dict(x=x, row=row, page=page, page_command=page_command, data=record))
        assert len(result) <= 256
    assert position + 1 == len(data)
    return result


def compact(record):
    return dict(x=record["x"], page=record["page"], bytes=record["data"].hex())


def terrain_pipes(records, vertical_tiles):
    result = []
    for record in records:
        second = record["data"][1]
        row = record["row"]
        if row < 12 and second & 0x70 == 0x70:
            usable = bool(second & 8)
            offset = 0 if usable else 4
            pair = list(reversed(vertical_tiles[offset:offset + 2]))
            result.append(dict(**compact(record), kind="vertical", top=32 + 16 * row,
                               usable=usable, top_tiles=pair))
        elif row == 15 and second & 0x70 == 0x40:
            result.append(dict(**compact(record), kind="side"))
    return result


def destinations(records):
    return [dict(**compact(record), destination=[record["data"][1], record["data"][2] & 31])
            for record in records if len(record["data"]) == 3 and record["data"][2] >> 5 == SELECTED_WORLD]


def warp_actors(records):
    return [compact(record) for record in records if len(record["data"]) == 2 and
            not record["page_command"] and record["data"][1] & 63 == 0x34]


def warp_locks(records):
    return [dict(**compact(record), kind="selector" if record["data"][1] & 127 == 0x45 else "lock")
            for record in records if record["row"] == 13 and record["data"][1] & 127 in (0x45, 0x46, 0x47)]


def observations():
    states = {}
    receipts = {}
    toolchain = carry.load(ROOT / "toolchain.json")
    for label, (movie, folder, movie_hash, trace_hash) in PINS.items():
        folder = LOCAL / folder
        samples, trace = carry.pin_samples(movie, folder)
        assert (carry.digest(movie), trace) == (movie_hash, trace_hash)
        _, _, _, inputs = carry.fm2.read_movie(movie)
        assert inputs[0] == [1, 0, 0] and all(command == pad2 == 0 for command, _, pad2 in inputs[1:])
        receipt = carry.load(folder / "validation.json")
        command = receipt["command"]
        assert command[0] == toolchain["fceux"]["binary_path"]
        assert all(command[command.index(name) + 1] == value
                   for name, value in (("--pal", "0"), ("--newppu", "0"), ("--no-config", "1")))
        assert all(len(ram) == 2048 for ram in samples.values())
        states[label] = samples
        receipts[label] = dict(movie=str(movie.relative_to(ROOT)), movie_sha256=movie_hash,
                               trace_sha256=trace_hash, traces=len(samples))
    assert sum(len(samples) for samples in states.values()) <= 2000
    pin = toolchain["fceux"]
    return states, dict(version=pin["version"], emulator_sha256=pin["binary_sha256"],
                        video_mode="NTSC", ppu="original", movies=receipts)


def frame_pose(frame, ram):
    return dict(frame=frame, x=carry.x16(ram) / TICKS, y=ram[0xCE], camera=carry.camera(ram),
                engine=ram[14], area_type=ram[0x74E], small=bool(ram[0x754]),
                selector=ram[0x6D6], scroll_lock=ram[0x723], offset=ram[0x739],
                destination=list(ram[0x750:0x752]), saved_scroll=carry.signed(ram[0x6FF]))


def control_events(states, main_destinations, bonus_destinations):
    direct, bonus = states["main"], states["bonus"]
    initial = frame_pose(MAIN_START, direct[MAIN_START])
    assert (initial["x"], initial["y"], initial["engine"], initial["area_type"], initial["small"]) == (40, 48, 8, 2, True)
    assert direct[MAIN_START][0x75F] == SELECTED_WORLD and direct[MAIN_START][0x75C] == 1
    early_correct, wrong_bonus, _ = (row["destination"] for row in main_destinations)
    assert early_correct == [47, 0] and wrong_bonus == [66, 8]
    early = next(f for f in direct if list(direct[f][0x750:0x752]) == early_correct)
    changed = next(f for f in bonus if list(bonus[f][0x750:0x752]) == wrong_bonus)
    latch = next(f for f in bonus if bonus[f][14] == 3)
    assert [changed, latch] == [7157, 7158] and list(bonus[changed - 1][0x750:0x752]) == early_correct
    landing = next(f for f in bonus if f > latch and bonus[f][14] == 7)
    enter = frame_pose(landing, bonus[landing])
    assert (landing, enter["x"], enter["y"], enter["camera"], enter["scroll_lock"], enter["selector"]) == (
        7232, 2072, 32, 2048, 1, 0)
    destination = bonus_destinations[1]["destination"]
    first_return = next(f for f in bonus if f >= landing and list(bonus[f][0x750:0x752]) == destination)
    chosen = frame_pose(first_return, bonus[first_return])
    assert (first_return, chosen["destination"], chosen["camera"], chosen["selector"], chosen["offset"]) == (
        7233, [65, 8], 2048, 0, 41)
    assert all(bonus[f][0x75F] == SELECTED_WORLD for f in (latch, landing, first_return))
    final = frame_pose(7711, direct[7711])
    assert final["engine"] == 3 and direct[7710][14] == 8 and direct[7711][0x75F] == 7
    assert (direct[7932][14], direct[7933][14]) == (7, 8)
    ready = direct[7933]
    assert (ready[0x75F], ready[0x75C], ready[0x770], ready[0x772], ready[0x74E],
            ready[0x750], ready[0x751]) == (7, 0, 1, 3, 1, 48, 0)
    return dict(main_start=initial, main_first_47=frame_pose(early, direct[early]),
                bonus_overwrite=frame_pose(changed, bonus[changed]), bonus_latch=frame_pose(latch, bonus[latch]),
                bonus_entrance=enter, bonus_return=chosen, reference_world_8_latch=final,
                reference_playable_8_1=frame_pose(7933, direct[7933]))


def tile(ram, x, height):
    column = (x // 16) % 32
    base = (0x500 if column < 16 else 0x5D0) + column % 16
    return ram[base + height - 32]


def early_tile_checks(pipes, rows):
    checks = []
    visible = {1152: 7100, 1248: 7100, 1344: 7150}
    for x, frame in visible.items():
        pipe = next(p for p in pipes if p["kind"] == "vertical" and p["x"] == x)
        tiles = [tile(rows[frame], col, pipe["top"]) for col in (x, x + 16)]
        assert tiles == pipe["top_tiles"], (frame, x, tiles)
        checks.append(dict(frame=frame, x=x, y=pipe["top"], tiles=tiles))
    return checks


def reach(start_frame, start_x, target):
    distance = (target - start_x) * TICKS
    advances = max(0, (distance + RAW_CAP - 1) // RAW_CAP)
    reached = start_frame + advances
    return dict(start_frame=start_frame, start_x=start_x, target_x=target, cap=RAW_CAP / TICKS,
                advances=advances, earliest_frame=reached, missed_by=reached - DEADLINE)


def evidence():
    raw_streams, table, labels, sources = read_sources()
    streams = {label: decode(data, label.startswith("L_")) for label, data in raw_streams.items()}
    tile_table = table("VerticalPipeData", 8)
    main_pipes = terrain_pipes(streams["L_UndergroundArea2"], tile_table)
    bonus_pipes = terrain_pipes(streams["L_UndergroundArea3"], tile_table)
    main_destinations = destinations(streams["E_UndergroundArea2"])
    bonus_destinations = destinations(streams["E_UndergroundArea3"])
    assert (len(main_destinations), len(bonus_destinations)) == (3, 2)
    assert not any(row["destination"][0] == 47 for row in bonus_destinations)
    assert not warp_actors(streams["E_UndergroundArea3"])
    assert not any(row["kind"] == "selector" for row in warp_locks(streams["L_UndergroundArea3"]))
    assert table("SidePipeBottomPart", 4)[3] == 0x1F

    states, receipts = observations()
    gameplay = control_events(states, main_destinations, bonus_destinations)
    terrain_receipt = early_tile_checks(main_pipes, states["main"])
    usable = [p for p in main_pipes if p["kind"] == "vertical" and p["usable"]]
    assert len(usable) == 2 and usable[0]["x"] == 1344
    pipe = usable[1]
    exits = [p for p in main_pipes if p["kind"] == "side"]
    assert len(exits) == 1
    assert max(table("MaxRightXSpdData", 4)) == RAW_CAP
    small_adder = table("BlockBufferAdderData", 3)[2]
    probes = table("BlockBuffer_X_Adder", 28)[small_adder:small_adder + 7]
    left_foot, right_foot = probes[1:3]
    right_side = max(probes[3:])
    assert (left_foot, right_foot, right_side) == (3, 12, 13)
    pipe_x = pipe["x"]
    mouth = [x for x in range(pipe_x - right_foot, pipe_x + 32)
             if pipe_x <= x + left_foot < pipe_x + 16 <= x + right_foot < pipe_x + 32]
    indexes = {0 if x % 256 < 0x60 else 1 if x % 256 < 0xA0 else 2 for x in mouth}
    assert indexes == {1}
    warp_table = table("WarpZoneNumbers", 12)
    middle_worlds = [warp_table[group * 4 + 1] for group in range(3)]
    assert 8 not in middle_worlds

    entrance = table("PlayerStarting_X_Pos", 4)
    return_pose = gameplay["bonus_return"]
    return_pointer, return_page = return_pose["destination"]
    assert return_pointer == 65 and return_page == 8
    world4 = table("World4Areas", 5)
    assert world4[2] == return_pointer
    assert world4[0] == bonus_destinations[0]["destination"][0]
    late_side_destination = main_destinations[-1]["destination"]
    assert late_side_destination == [37, 11]
    world8_start = table("World8Areas", 1)[0]
    assert world8_start == gameplay["reference_playable_8_1"]["destination"][0]
    assert all(row["destination"][0] != world8_start for row in main_destinations + bonus_destinations)
    return_camera = return_page * 256
    return_x = return_camera + max(entrance)
    assert usable[0]["x"] + 31 < return_camera

    start_x = int(gameplay["main_start"]["x"])
    side_contact = exits[0]["x"] - right_side
    checks = dict(direct_far_vertical=reach(MAIN_START, start_x, mouth[0]),
                  direct_side_exit=reach(MAIN_START, start_x, side_contact),
                  bonus_return_far_vertical=reach(return_pose["frame"], return_x, mouth[0]),
                  bonus_return_side_exit=reach(return_pose["frame"], return_x, side_contact))
    assert all(row["missed_by"] > 0 for name, row in checks.items() if name != "bonus_return_side_exit")
    return dict(deadline=DEADLINE, sources_sha256=sources, pinned_replays=receipts, gameplay=gameplay,
                decoded_streams={label: dict(address=labels[label], byte_count=len(raw_streams[label]),
                                             record_count=len(records)) for label, records in streams.items()},
                main_pipes=main_pipes, bonus_pipes=bonus_pipes, pinned_early_tiles=terrain_receipt,
                main_destinations=main_destinations, bonus_destinations=bonus_destinations,
                main_warp_actors=warp_actors(streams["E_UndergroundArea2"]),
                main_warp_locks=warp_locks(streams["L_UndergroundArea2"]),
                small_foot_dx=[left_foot, right_foot], small_right_side_dx=right_side,
                far_mouth=dict(world_x=mouth, low_x=[x % 256 for x in mouth],
                               selection_index=indexes.pop(), world_by_selector_group=middle_worlds),
                entrance_x_offsets=list(entrance), return_camera=return_camera, time_bounds=checks,
                late_side_destination=late_side_destination, world_8_start_pointer=world8_start,
                qualifying_routes=0, new_movie_inputs=0, new_emulator_runs=0)


if __name__ == "__main__":
    print(json.dumps(evidence(), indent=2, sort_keys=True))
