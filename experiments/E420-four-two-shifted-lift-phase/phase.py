#!/usr/bin/env python3
"""Compare lift timing and source pace in the original NES 4-2 route."""

import csv
from functools import lru_cache
import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E420"
REFERENCE = HERE.parent / "E365-four-two-lift-side-bound/lift.py"
spec = importlib.util.spec_from_file_location("fixed_lift_phase", REFERENCE)
lift = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lift)

PIXEL, CAP = lift.PIXEL, lift.CAP
FIRST, LAST = 6880, 7045
BASE_BIRTH, SPAWN_X, SPAWN_Y, OBJECT_ID = 6892, 928, 80, 0x27
FRACTIONAL_STEP = 240
SPAWN_CAMERA = SPAWN_X - 255 - 48
EARLY_CONTACT = 6970
CAMERA_GAP, MAX_CHECKS = 132, 500_000
WEST_FIRST, WEST_LAST = 927, 934
FAMILIES = ("E128", "E130", "E147", "E183", "E218", "E311", "E320")
RECOVERY_LOSS = 22 * CAP - lift.free_acceleration(22)
WEST_POSITION = WEST_LAST * PIXEL - 1
WEST_RUNWAY = lift.PACE_X - WEST_POSITION + RECOVERY_LOSS
WEST_DEADLINE = lift.PACE_FRAME - (WEST_RUNWAY + CAP - 1) // CAP
WEST_GAP = CAMERA_GAP + 1 - (PIXEL - 1 + lift.free_acceleration(lift.HOLD)) // PIXEL
WEST_CAMERA = WEST_LAST - WEST_GAP


def read_json(path):
    return json.loads(path.read_text())


def camera(ram):
    return ram[0x71A] * 256 + ram[0x71C]


def player(ram):
    return (ram[0x6D] * 256 + ram[0x86]) * PIXEL + (ram[0x400] >> 4)


def object_slots(ram):
    return [i for i in range(6)
            if ram[0x0F + i] and ram[0x16 + i] == OBJECT_ID
            and ram[0x6E + i] * 256 + ram[0x87 + i] == SPAWN_X + 12]


def phase_at(date, ram, i):
    assert (ram[0x0434 + i], ram[0xA0 + i]) == (FRACTIONAL_STEP, 0)
    ticks = (ram[0xCF + i] - SPAWN_Y) * 256 + ram[0x0417 + i]
    assert ticks >= 0
    age, fraction = divmod(ticks, FRACTIONAL_STEP)
    return date - age, fraction


def tops_at(birth, dates, fraction=0):
    return {date: SPAWN_Y + ((date - birth - 1) * FRACTIONAL_STEP + fraction) // 256 for date in dates}


def x_cap(frame, x, deadline):
    return x + (deadline - frame) * CAP


@lru_cache(maxsize=None)
def favorable_travel(raw, updates):
    return sum(min(CAP, max(0, raw) + update * 2) for update in range(1, updates + 1))


def west_approach(rows):
    checks, candidates = 0, []
    closest, best_pace = None, None
    for date, ram in rows.items():
        x, current_camera = player(ram), camera(ram)
        if date >= WEST_DEADLINE or x // PIXEL > WEST_LAST or current_camera > WEST_CAMERA:
            continue
        assert ram[0x3A1] == ram[0x723] == 0
        raw = int.from_bytes(ram[0x57:0x58], "little", signed=True)
        hold = max(0, ram[0x785] - 1)
        eventual_gap = max(112, (x + favorable_travel(raw, hold)) // PIXEL - current_camera)
        if eventual_gap < WEST_GAP:
            continue
        upper_x = x + favorable_travel(raw, WEST_DEADLINE - date)
        approx = dict(frame=date, x=x / PIXEL, raw=raw, camera=current_camera, hold=hold,
                      last_contact_x_upper=upper_x / PIXEL, gap_upper=eventual_gap)
        if closest is None or upper_x > closest["last_contact_x_upper"] * PIXEL:
            closest = approx
        if upper_x < WEST_FIRST * PIXEL:
            continue
        for contact in range(date + 1, WEST_DEADLINE + 1):
            checks += 1
            pre_x = min((WEST_LAST + 1) * PIXEL - 1, x + favorable_travel(raw, contact - date))
            upper_pace = x_cap(contact, pre_x - PIXEL, lift.PACE_FRAME) - RECOVERY_LOSS
            if pre_x < WEST_FIRST * PIXEL:
                continue
            lead = dict(approx, contact=contact, pre_x=pre_x / PIXEL, pace_upper=upper_pace / PIXEL)
            if best_pace is None or lead["pace_upper"] > best_pace["pace_upper"]:
                best_pace = lead
            if upper_pace >= lift.PACE_X:
                candidates.append(lead)
                break
    return dict(checks=checks, nearest=closest, best_pace=best_pace, allowances=candidates)


def spawn_control(rows):
    found = [(date, ram) for date, ram in rows.items() if object_slots(ram)]
    date, ram = found[0]
    previous = rows[date - 1]
    assert not object_slots(previous)
    assert camera(previous) < SPAWN_CAMERA <= camera(ram)
    assert previous[0x71F] & 7 != 7
    assert (previous[0x0739], ram[0x0739]) == (7, 9)
    assert any(not flag for flag in previous[0x0F:0x14])
    slot, = object_slots(ram)
    assert (date, ram[0xCF + slot], ram[0x0417 + slot]) == (BASE_BIRTH, SPAWN_Y, 0)
    return dict(frame=date, x=player(ram) / PIXEL, camera=camera(ram), previous_camera=camera(previous),
                slot=slot, flags_before=list(previous[0x0F:0x15]), parser_before=previous[0x71F],
                parser_after=ram[0x71F], enemy_offset_before=previous[0x0739], enemy_offset_after=ram[0x0739])


def archives(toolchain):
    files = []
    for name in FAMILIES:
        for path in sorted((LOCAL / name).glob("fceux*/validation.json")):
            manifest = read_json(path)
            if manifest["start_frame"] <= LAST and manifest["end_frame"] >= FIRST:
                files.append((path, manifest))
    trace_bytes = sum((path.parent / "trace.csv").stat().st_size for path, _ in files)
    assert len(files) <= 24 and trace_bytes <= 150 * 1024 * 1024
    reports, total_rows = {}, 0
    for path, manifest in files:
        trace = path.parent / "trace.csv"
        command, hashes = manifest["command"], manifest["hashes"]
        movie = Path(command[command.index("--playmov") + 1])
        assert manifest["status"] == "complete" and lift.digest(movie) == hashes["movie"]
        assert hashes["rom"] == toolchain["baseline"]["rom_file_sha256"]
        assert hashes["emulator"] == toolchain["fceux"]["binary_sha256"]
        assert lift.digest(trace) == manifest["trace_sha256"]
        rows = {}
        with trace.open(newline="") as handle:
            for row in csv.DictReader(handle):
                total_rows += 1
                assert total_rows <= 180_000
                date = int(row["frame"])
                if FIRST <= date <= LAST:
                    ram = bytes.fromhex(row["ram_hex"])
                    assert len(ram) == 2048
                    if tuple(ram[a] for a in (0x75F, 0x75C, 0x770, 0x772, 0x0E, 0xB5)) == (3, 1, 1, 3, 8, 1):
                        rows[date] = ram
        active = []
        clocks = set()
        for date, ram in rows.items():
            slots = object_slots(ram)
            if slots:
                slot, = slots
                clocks.add(phase_at(date, ram, slot))
                active.append(date)
        assert len(clocks) <= 1
        origin = None
        if active:
            first, last = active[0], active[-1]
            birth, fraction = next(iter(clocks))
            # This preserves the recorded prefix up to an observed active row.
            # Later grounded and airborne inputs may change freely.
            ram = rows[first]
            origin = dict(phase=birth, phase_remainder=fraction, active_rows=len(active),
                          active_frames=[first, last], x=player(ram) / PIXEL, camera=camera(ram),
                          uninterrupted_pace=x_cap(first, player(ram), lift.PACE_FRAME) / PIXEL,
                          pace_after_any_single_reset=(x_cap(first, player(ram), lift.PACE_FRAME)
                                                       - RECOVERY_LOSS + PIXEL) / PIXEL,
                          best_pre_lift_gap=max((player(row) // PIXEL - camera(row) for row in rows.values()
                                                 if player(row) // PIXEL <= WEST_LAST), default=None))
            if first - 1 in rows and not object_slots(rows[first - 1]):
                before = rows[first - 1]
                origin.update(birth_observed=first, parser_before=before[0x71F],
                              camera_before=camera(before), free_ordinary_slots=sum(not x for x in before[0x0F:0x14]))
        west = west_approach(rows)
        reports[str(path.parent.relative_to(LOCAL))] = dict(movie=str(movie.relative_to(ROOT)),
                                                           sha256=manifest["trace_sha256"], selected_rows=len(rows),
                                                           observed_lift=origin, west_approach=west)
    return reports, dict(traces=len(files), trace_bytes=trace_bytes, total_rows=total_rows)


def sweep(reference, fast, stock_tops):
    initial = player(fast[lift.START])
    first, last = EARLY_CONTACT, reference["latest_stop"]
    assert tops_at(BASE_BIRTH, stock_tops) == stock_tops
    rows, checks = {}, reference["arithmetic_checks"]
    for offset in range(-4, 13):
        birth = BASE_BIRTH + offset
        tops = tops_at(birth, range(first, last + 1))
        arrivals = lift.vertical_arrivals(tops.values())
        contact = lift.contact_windows(tops, initial, int(reference["minimum_first_east_brake"] * PIXEL),
                                       last, reference["maximum_camera"])
        checks += arrivals["profile_updates"] + len(contact["rows"])
        assert checks <= MAX_CHECKS
        # Height alone is a necessary test. A newly admitted slow arc
        # needs an ordered contact proof even when the speed-four bound fails.
        best = contact["best_shore_y"]
        lower_support_limit = max(reference["terrain"]["support_y"])
        rows[offset] = dict(birth=birth, best_shore_y_assuming_speed_four=best,
                            can_reach_support_height=best <= lower_support_limit,
                            slow_contact_profiles=arrivals["slow_side_support_options"],
                            least_cap_gap_two_frames_before_birth=x_cap(lift.START, initial, birth - 2) // PIXEL
                                                                  - (SPAWN_CAMERA - 1),
                            applicable_rows=contact["rows"])
    assert rows[0]["best_shore_y_assuming_speed_four"] == reference["one_stop_favorable"]["best_shore_y"]
    return rows, checks


def compare():
    source = ROOT / "external/smb1-disassembly/src"
    enemy_stream = (source / "levels/enemies.asm").read_text().split("E_UndergroundArea2:\n", 1)[1]
    assert "$e0, $3a, $a5, $a7" in enemy_stream.split("; underground bonus rooms", 1)[0]
    reference = lift.verify()
    assert json.loads(json.dumps(reference)) == read_json(REFERENCE.with_name("evidence.json"))
    _, fast, stock_tops = lift.trace_controls()
    start = LOCAL / "E130/fceux-fast-descent-001"
    opening = ROOT / "experiments/E130-four-two-shelf-descent/candidates/fast-descent.fm2"
    spawn_rows = lift.jump.corner.pinned(start, opening, 6885, 6896)
    spawn = spawn_control(spawn_rows)
    phases, checks = sweep(reference, fast, stock_tops)
    reports, inventory = archives(read_json(ROOT / "toolchain.json"))
    checks += sum(report["west_approach"]["checks"] for report in reports.values())
    assert checks <= MAX_CHECKS
    earliest = next((shift for shift, row in phases.items() if row["can_reach_support_height"]), None)
    east = {}
    for title, report in reports.items():
        origin = report["observed_lift"]
        if origin is None:
            continue
        offset = origin["phase"] - BASE_BIRTH
        bound = phases.get(offset) if origin["phase_remainder"] == 0 else None
        if origin["pace_after_any_single_reset"] < lift.PACE_X / PIXEL:
            east[title] = "pace"
        elif bound and not bound["slow_contact_profiles"] and not bound["can_reach_support_height"]:
            east[title] = "shore height"
        else:
            east[title] = "height and pace allowance"
    return dict(reference=reference["controls"], spawn_control=spawn, spawn_camera_threshold=SPAWN_CAMERA,
                arithmetic_checks=checks, shifted_phases=phases, first_speed_four_height_allowance=earliest,
                west=dict(first_x=WEST_FIRST, last_x=WEST_LAST, latest_stop=WEST_DEADLINE,
                          minimum_gap_before_stop=WEST_GAP, maximum_camera=WEST_CAMERA),
                archives=reports, inventory=inventory, east_archive_screen=east)


if __name__ == "__main__":
    result = json.dumps(compare(), indent=2) + "\n"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "report.json").write_text(result)
    print(result, end="")
