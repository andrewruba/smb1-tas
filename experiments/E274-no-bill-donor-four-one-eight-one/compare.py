#!/usr/bin/env python3
"""Compare no-Bill flag endings in two already pinned PRG0 replays."""

import csv
import json
from math import ceil
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E272 = ROOT / "experiments/E272-no-walk-donor-eight-three"
sys.path.insert(0, str(E272))
import survey  # noqa: E402


STAGES = {"4-1": ((3, 0, 1, 194), (3, 1, 2, 65)),
          "8-1": ((7, 0, 1, 48), (7, 1, 1, 50))}
EXPECTED_DONOR = {"4-1": (7020, 14810), "8-1": (16180, 21893)}
EXPECTED_R000 = {"4-1": (3981, 6584), "8-1": (7933, 10979)}
SOURCE = ROOT / "external/smb1-disassembly/src/prg.asm"


def load_json(path):
    return json.loads(path.read_text())


def watch(frame, ram, inventory=False):
    row = survey.state(frame, ram, inventory=inventory)
    row.update(force=ram[0x705], camera=256 * ram[0x71A] + ram[0x71C],
               size=ram[0x754], power=ram[0x756], interval=ram[0x77F])
    return row


def r000_state(row):
    numbers = {name: int(row[name]) for name in (
        "frame", "world", "level", "area_type", "area_pointer", "engine", "state", "task", "mode",
        "x_page", "x", "x_sub", "speed", "force", "y", "y_speed", "y_high", "facing", "collision",
        "camera_page", "camera_x", "star_task", "interval", "player_size", "player_status")}
    return dict(frame=numbers["frame"], world=numbers["world"] + 1, level=numbers["level"] + 1,
                area_type=numbers["area_type"], pointer=numbers["area_pointer"],
                engine=numbers["engine"], player_state=numbers["state"], mode=numbers["mode"],
                mode_task=numbers["task"], x=256 * numbers["x_page"] + numbers["x"] + numbers["x_sub"] / 256,
                y=numbers["y"], y_high=numbers["y_high"], speed=survey.signed(numbers["speed"]),
                y_speed=survey.signed(numbers["y_speed"]), facing=numbers["facing"], force=numbers["force"],
                side_bits=numbers["collision"], camera=256 * numbers["camera_page"] + numbers["camera_x"],
                clock=int(row["clock0"] + row["clock1"] + row["clock2"]), star_task=numbers["star_task"],
                interval=numbers["interval"], size=numbers["player_size"], power=numbers["player_status"])


def area(row):
    return row["world"] - 1, row["level"] - 1, row["area_type"], row["pointer"]


def ready(item, target):
    return (area(item) == target and item["x"] == 40
            and (item["engine"], item["mode"], item["mode_task"]) == (8, 1, 3))


def stage_cost(start, flag, star2, star3, star4, following):
    return dict(entry_to_flag=flag - start, flag_to_task2=star2 - flag,
                task2_to_task3=star3 - star2, task3_to_task4=star4 - star3,
                flag_to_next=following - flag, total=following - start)


def ending(samples, start_area, next_area, expected):
    start = next(f for f, item in samples.items() if ready(item, start_area))
    following = next(f for f, item in samples.items() if f > start and ready(item, next_area))
    assert (start, following) == expected
    flag = next(f for f in range(start + 1, following) if samples[f - 1]["engine"] == 8
                and samples[f]["engine"] in (4, 5) and samples[f]["player_state"] == 3)
    tasks = {task: next(f for f in range(flag, following) if samples[f]["star_task"] == task)
             for task in (2, 3, 4, 5)}
    return dict(start=samples[start], flag=samples[flag], next_playable=samples[following],
                ending_tasks={task: samples[f] for task, f in tasks.items()},
                duration=stage_cost(start, flag, tasks[2], tasks[3], tasks[4], following))


def actor(ram, slot):
    item = survey.billboard(ram, slot)
    if item:
        item["x"] += ram[0x401 + slot] / 256
        item["interval_timer"] = ram[0x796 + slot]
    return item


def pair(frames, frame, slot):
    return dict(before=watch(frame - 1, frames[frame - 1]), after=watch(frame, frames[frame]),
                enemy_before=actor(frames[frame - 1], slot), enemy_after=actor(frames[frame], slot))


def stomps(frames, slot, enemy_id, first, last):
    contacts = []
    for f in range(first + 1, last + 1):
        before, after = frames[f - 1], frames[f]
        if survey.signed(before[0x9F]) < 0 or survey.signed(after[0x9F]) != -4:
            continue
        a, b = actor(before, slot), actor(after, slot)
        if a and b and a["id"] == b["id"] == enemy_id and a["state"] != 4 and b["state"] == 4:
            contacts.append(f)
    return contacts


def lower_floor(frames, first, last):
    return [f for f in range(first, last + 1) if tuple(frames[f][p] for p in (0x0E, 0x1D, 0xCE, 0xB5))
            == (8, 0, 192, 1)]


def frame_rows(frames, first, last):
    return [watch(f, frames[f]) for f in range(first, last + 1)]


def four_one(frames, donor, base):
    first, flag = donor["start"]["frame"], donor["flag"]["frame"]
    carrier = 0
    conversion = next(f for f in range(first + 1, flag) if frames[f - 1][0x0F] and frames[f][0x0F]
                      and frames[f - 1][0x16] == 0x12 and frames[f][0x16] == 1)
    assert conversion == 7768
    floors = lower_floor(frames, first, flag)
    entry, launch_minus_one = list(survey.intervals(floors))[-1]
    contacts = stomps(frames, carrier, 1, first, flag)
    final_bounce = contacts[-1]
    assert (contacts[0], floors[0], final_bounce, entry, launch_minus_one) == (7860, 9534, 13664, 13680, 13922)
    assert all(frames[f][0x0F] and frames[f][0x16] == 1 for f in range(conversion, entry + 1))
    old_brick = frames[conversion - 1][0x609]
    after_brick = frames[conversion][0x609]
    floatey_x = frames[conversion][0x117]
    assert (old_brick, after_brick, floatey_x) == (0xC0, 0, 0x0F)
    assert all(e["id"] in (0x30, 0x31) for e in survey.enemies(frames[flag]))
    old, new = actor(frames[contacts[0]], carrier), actor(frames[final_bounce], carrier)
    gap_frame = base["late_gap"]["frame"]
    tail = flag - entry
    projection = gap_frame + tail + 1 + base["flag"]["clock"] + 33
    return dict(conversion=pair(frames, conversion, carrier), affected_brick=dict(x=400, y=80,
                before=old_brick, after=after_brick, floatey_screen_x=floatey_x),
                first_low_stomp=pair(frames, contacts[0], carrier), first_lower_foot=watch(floors[0], frames[floors[0]]),
                final_gap_bounce=pair(frames, final_bounce, carrier), final_gap=frame_rows(frames, entry - 8, entry + 1),
                sustained_floor=[entry, launch_minus_one], flag_approach=frame_rows(frames, launch_minus_one, flag + 1),
                stock_projection=dict(ordinary_half_speed_carrier_updates=ceil((new["x"] - old["x"]) / 0.5),
                last_floor_to_flag=tail, assuming_stock_flag_clock_and_no_fireworks_task4=projection,
                earlier_timer_write=5914, projected_setup_slack=5914 - projection))


def eight_one(frames, donor, base):
    first, flag = donor["start"]["frame"], donor["flag"]["frame"]
    beetle = 0
    contacts = stomps(frames, beetle, 2, first, flag)
    final_bounce = contacts[-1]
    birth = final_bounce
    while frames[birth - 1][0x0F] and frames[birth - 1][0x16] == 2:
        birth -= 1
    assert (birth, final_bounce) == (17920, 21335)
    first_low = next(f for f in contacts if f >= birth and actor(frames[f], beetle)["y"] >= 195)
    first_floor = lower_floor(frames, first, flag)[0]
    assert (first_low, first_floor) == (18269, 18525)
    ending_enemy = actor(frames[final_bounce], beetle)
    assert all(enemy["id"] in (2, 0x30, 0x31) for enemy in survey.enemies(frames[flag]))
    base_flag, case = base["flag"]["frame"], base["beetle_birth"]
    lower_bound = case["frame"] + ceil((ending_enemy["x"] - case["x"]) / 0.5)
    return dict(beetle_birth=pair(frames, birth, beetle), first_low_stomp=pair(frames, first_low, beetle),
                first_lower_foot=watch(first_floor, frames[first_floor]),
                final_bounce=pair(frames, final_bounce, beetle), final_approach=frame_rows(frames, final_bounce - 3, flag + 2),
                stock_projection=dict(optimistic_half_speed_beetle_at_final_stomp_x=lower_bound,
                                      post_flag_deficit_at_least=lower_bound - base_flag, earlier_timer_write=10685))


def collision_hooks(path, flags):
    selected = []
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            f = int(row["frame"])
            if f not in flags or row["site"] not in ("flag_contact", "impede"):
                continue
            selected.append({key: row[key] if key == "site" else int(row[key]) for key in (
                "frame", "site", "cpu_a", "cpu_x", "cpu_y", "x_page", "x", "x_sub", "y", "y_speed",
                "speed", "moving", "collision", "engine")})
    return selected


def result():
    runtime = load_json(ROOT / "toolchain.json")
    donor_path = survey.DEFAULT / "trace.csv"
    base_path = survey.R000 / "trace.csv"
    hooks_path = survey.DEFAULT / "hooks.csv"
    donor_pin = load_json(survey.DEFAULT / "validation.json")
    base_pin = load_json(survey.R000 / "validation.json")
    assert donor_pin["status"] == base_pin["status"] == "complete"
    assert donor_pin["trace_sha256"] == survey.digest(donor_path) == load_json(E272 / "evidence.json")["trace_sha256"]
    assert base_pin["output_sha256"][base_path.name] == survey.digest(base_path)
    for report, movie_hash in ((donor_pin, survey.MOVIE_HASH), (base_pin, survey.R000_HASH)):
        assert report["hashes"]["movie"] == movie_hash
        assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
        assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    source_hash = survey.digest(SOURCE)
    assert source_hash == runtime["game_disassembly"]["verification"]["source_files_sha256"]["src/prg.asm"]
    assert survey.digest(survey.MOVIE) == survey.MOVIE_HASH
    assert survey.digest(ROOT / runtime["baseline"]["movie_path"]) == survey.R000_HASH

    def in_windows(frame, ranges):
        return any(first <= frame <= last for first, last in ranges.values())

    frames = {f: r for f, r in survey.rows(donor_path) if in_windows(f, EXPECTED_DONOR)}
    donor_rows = {f: watch(f, r) for f, r in frames.items()}
    with base_path.open(newline="") as stream:
        base_rows = {int(row["frame"]): r000_state(row) for row in csv.DictReader(stream)
                     if in_windows(int(row["frame"]), EXPECTED_R000)}
    donor = {level: ending(donor_rows, *areas, EXPECTED_DONOR[level]) for level, areas in STAGES.items()}
    base = {level: ending(base_rows, *areas, EXPECTED_R000[level]) for level, areas in STAGES.items()}
    base["4-1"]["late_gap"] = next(row for row in base_rows.values()
                                   if 3060 <= row["x"] < 3100 and row["world"] == 4 and row["player_state"] == 0)
    with base_path.open(newline="") as stream:
        row = next(row for row in csv.DictReader(stream) if int(row["frame"]) >= EXPECTED_R000["8-1"][0]
                   and int(row["enemy_flag0"]) and int(row["enemy_id0"]) == 2
                   and 256 * int(row["enemy_page0"]) + int(row["enemy_x0"]) == 4528)
    base["8-1"]["beetle_birth"] = dict(frame=int(row["frame"]), x=4528, y=int(row["enemy_y0"]))
    assert base["4-1"]["late_gap"]["frame"] == 5209 and base["8-1"]["beetle_birth"]["frame"] == 9669
    a, b = four_one(frames, donor["4-1"], base["4-1"]), eight_one(frames, donor["8-1"], base["8-1"])
    assert tuple(donor[level]["flag"]["frame"] for level in STAGES) == (13933, 21337)
    assert [row["side_bits"] for row in b["final_approach"][-2:]] == [253, 254]
    assert [donor[level]["duration"]["flag_to_task2"] for level in STAGES] == [1, 2]
    a["collision_hooks"] = collision_hooks(hooks_path, {13933, 13934})
    b["collision_hooks"] = collision_hooks(hooks_path, set(range(21333, 21340)))
    assert [row["site"] for row in a["collision_hooks"]] == ["flag_contact", "impede"]
    assert [row["site"] for row in b["collision_hooks"]][-3:] == ["flag_contact", "impede", "impede"]
    e043 = ROOT / "experiments/E043-screen-edge-ending/evidence/observation-summary.json"
    e068 = ROOT / "experiments/E068-eight-one-beetle-ending/evidence.json"
    older = {"4-1": load_json(e043)["timing"]["donor"],
             "8-1": load_json(e068)["stages_donor"]}
    return dict(definition_commit="752bcce", reused_playbacks=2, new_playbacks=0, source_sha256=source_hash,
                donor_movie_sha256=survey.MOVIE_HASH, donor_trace_sha256=donor_pin["trace_sha256"],
                donor_hooks_sha256=survey.digest(hooks_path), r000_movie_sha256=survey.R000_HASH,
                r000_trace_sha256=base_pin["output_sha256"][base_path.name],
                older_summary_sha256={"E043": survey.digest(e043), "E068": survey.digest(e068)},
                r000=base, donor=donor, mechanics={"4-1": a, "8-1": b}, older_donors=older)


if __name__ == "__main__":
    print(json.dumps(result(), indent=2))
