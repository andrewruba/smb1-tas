#!/usr/bin/env python3
"""Check the archived early 4-2 source pipe approaches with fresh Down inputs."""

import argparse
from collections import Counter, defaultdict
import csv
from itertools import product
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
sys.path.insert(0, str(ROOT / "experiments/E378-four-two-ceiling-rebound-gap"))
import refine


carry, shelf = refine.carry, refine.shelf
TICKS = 16
FIRST, LAST = 7148, 7245
ENTRY_START, ENTRY_END = 7156, 7160
MOUTH_LEFT, MOUTH_END, SCROLL_LIMIT = 1348, 1357, 1216
SOURCE = bytes((47, 0))
ARCHIVES = (
    ("E077", ("body-001", "descending-001", "lower-001")),
    ("E128", ("agent-opening/cam1217-001", "agent-opening/cam1217-vine-001",
              "agent-opening/early-ground-pulse-001", "agent-opening/late-transfer-001",
              "agent-opening/late-vine-transfer-001", "fceux-early-latch-wrong-destination-001",
              "fceux-plant-free-approach-001", "fceux-zero-scroll-wrong-destination-001")),
    ("E260", ("first-control-001", "first-early-001", "remake-control-001", "remake-early-001")),
    ("E288", ("remake", "wide")),
    ("E289", ("wide-0", "wide-1")),
    ("E311", ("fceux-transfer-001",)),
    ("E320", ("entry-01", "entry-02", "entry-03", "fceux-closest-camera-001", "fceux-earliest-distinct-entry-001")),
    ("E327", ("release-001",)),
)
DOWN = 4
DOWN_INPUTS = tuple(DOWN | sum(bits) for bits in product(*((0, bit) for bit in (1, 2, 8, 64, 128))))


def authenticate(folder, toolchain):
    trace = folder / "trace.csv"
    pinned = (folder / "validation.json").exists()
    receipt = carry.load(folder / ("validation.json" if pinned else "run.json"))
    hashes = receipt["hashes" if pinned else "hashes_sha256"]
    expected = receipt["trace_sha256"] if pinned else receipt["outputs_sha256"]["trace.csv"]
    assert receipt["status"] == "complete" and carry.digest(trace) == expected
    assert hashes["rom"] == toolchain["baseline"]["rom_file_sha256"]
    if pinned:
        assert hashes["emulator"] == toolchain["fceux"]["binary_sha256"]
        command = receipt["command"]
        movie = Path(command[command.index("--playmov") + 1])
    else:
        assert receipt["counters"]["control_replays"] == 1
        movie = Path(receipt["movie"])
    assert movie.is_file() and carry.digest(movie) == hashes["movie"], movie
    proof = dict(trace_sha256=expected, source_movie=str(movie.relative_to(ROOT)), source_sha256=hashes["movie"],
                 measurement="pinned FCEUX" if pinned else "local native")
    return proof, receipt.get("candidate_sha256", {})


def observations(path, counts):
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            frame = int(row["frame"])
            if FIRST <= frame <= LAST:
                assert counts["rows"] < 250_000
                counts["rows"] += 1
                ram = bytes.fromhex(row["ram_hex"])
                assert len(ram) == 2048
                yield row.get("episode_id", "baseline"), frame, ram


def pose(ram):
    flags = ram[0x0F:0x15]
    return dict(x=carry.x16(ram) / TICKS, y=ram[0xCE], camera=carry.camera(ram),
                raw=carry.signed(ram[0x57]), force=ram[0x705], timer=ram[0x785],
                destination=list(ram[0x750:0x752]), saved_scroll=carry.signed(ram[0x6FF]),
                flags=list(flags), enemy_data_offset=ram[0x739], engine=ram[0x0E],
                occupied=sum(bool(flag) for flag in flags[:5]))


def terminal_motion(ram, pad):
    state = shelf.observed(ram)
    ground = state.state == 0
    launch = ground and bool(pad & 128) and not state.previous_a
    motion = shelf.steer(state.motion, pad & 127, ground, launch, state.sides)
    x = state.x + motion[0]
    integer_delta = x // TICKS - state.x // TICKS
    timer = max(0, state.timer - 1)
    relative = ram[0x755]
    camera = state.camera
    if relative >= 80 and integer_delta > 0 and not timer:
        camera += integer_delta if relative >= 112 else max(1, integer_delta - 1)
    # A player in the mouth stays at least 132 pixels from the left edge until
    # the camera escapes X1216, so the 112-pixel branch preserves all movement.
    descent_scroll = max(0, integer_delta) * (48 - max(0, timer - 1))
    return x, motion[0], integer_delta, camera, descent_scroll


def tile(ram, x, y):
    col = (x // 16) % 32
    return ram[(0x500 if col < 16 else 0x5D0) + col % 16 + y - 32]


def source_top(ram):
    return tuple(tile(ram, x, y) for y in (144, 160) for x in (1344, 1360)) == (0, 0, 0x10, 0x11)


def validate(archives):
    controls = {}
    for name, rows in archives.items():
        entry, = (f for f in range(7160, 7162) if rows[f][0x0E] == 3 and rows[f - 1][0x0E] == 8)
        before, after = rows[entry - 1], rows[entry]
        assert after[0x6DE] == 48 and after[0x750:0x752] == SOURCE
        assert source_top(before)
        x, raw, scroll, cam, _ = terminal_motion(before, after[0x6FC])
        assert (x, raw, scroll, cam) == (carry.x16(after), carry.signed(after[0x57]),
                                         carry.signed(after[0x6FF]), carry.camera(after))
        reached = rows[entry + 48]
        assert (scroll, reached[0x750:0x752]) == ((1, bytes((66, 8))) if "early" in name else (0, SOURCE))
        controls[name] = dict(entry=entry, latch=pose(after), end_of_descent=pose(reached))
    return controls


def check_route(name, trace, hashes, state):
    episodes = defaultdict(dict)
    counts, leaders, examples = Counter(), {}, {}
    for episode, frame, row in observations(trace, state):
        counts["selected_rows"] += 1
        assert frame not in episodes[episode]
        episodes[episode][frame] = row
    for episode, rows in episodes.items():
        counts["episodes"] += 1
        for date, ram in rows.items():
            if (FIRST < date <= ENTRY_END and ram[0x0E] == 3 and ram[0x6DE] == 48
                    and MOUTH_LEFT <= carry.x16(ram) // TICKS < MOUTH_END and ram[0xCE] == 128):
                if date - 1 not in rows or not carry.live(rows[date - 1]):
                    counts["missing_pre_latch"] += 1
                    continue
                counts["observed_latches"] += 1
                full = all(f in rows for f in range(date, date + 49))
                destinations = [(f, rows[f][0x750:0x752]) for f in range(date, date + 49) if f in rows]
                initial = ram[0x750:0x752]
                change = next((f for f, dest in destinations if dest != initial), None)
                if not full:
                    counts["incomplete_descents"] += 1
                state["last_destinations"][str(list(destinations[-1][1]))] += 1
                if initial != SOURCE:
                    kind = "later destination at latch"
                elif change is not None:
                    kind = "later destination during descent"
                elif full:
                    kind = "complete intended descent"
                else:
                    kind = "intended incomplete descent"
                counts[kind] += 1
                examples.setdefault(kind, dict(episode=episode, frame=date, first_change=change,
                                               initial=pose(ram), final=pose(rows[destinations[-1][0]])))
            if not ENTRY_START <= date < ENTRY_END or not carry.live(ram) or ram[0x750:0x752] != SOURCE:
                continue
            x = carry.x16(ram)
            cam = carry.camera(ram)
            if cam <= SCROLL_LIMIT:
                best = leaders.get(date)
                if best is None or x > best[0]:
                    leaders[date] = x, dict(episode=episode, **pose(ram))
            if x + 40 < MOUTH_LEFT * TICKS or x - 40 >= MOUTH_END * TICKS:
                continue
            counts["mouth_range_rows"] += 1
            if (ram[0x754] != 1 or ram[0x1D] not in (0, 1, 2) or not source_top(ram)
                    or any(ram[address] for address in (0x704, 0x3A1, 0x70E, 0x716, 0x723, 0x747))):
                counts["outside_movement_model"] += 1
                continue
            state["scored_rows"] += 1
            for pad in DOWN_INPUTS:
                counts["down_masks"] += 1
                arrival, raw, scroll, going_camera, later_scroll = terminal_motion(ram, pad)
                if not MOUTH_LEFT <= arrival // TICKS < MOUTH_END:
                    continue
                state["mouth_masks_by_latch"][date + 1] += 1
                state["mouth_masks_by_saved_scroll"][scroll] += 1
                if scroll == 0:
                    state["zero_scroll_cameras"][going_camera] += 1
                safe = going_camera + later_scroll <= SCROLL_LIMIT
                key = "possible scroll-safe Down" if safe else "Down needs a destination stall"
                counts[key] += 1
                example = dict(archive=name, episode=episode, frame=date + 1, pad=pad, arrival_x=arrival / TICKS, raw=raw,
                               next_camera=going_camera, saved_scroll=scroll, expected_saved_scroll_total=later_scroll,
                               origin=pose(ram))
                examples.setdefault(key, example)
                if safe:
                    state["scroll_safe"].append(example | {"movie_sha256": hashes.get(episode + ".fm2")})
    return dict(counts=counts, candidates=len(hashes), leaders={f: row for f, (_, row) in leaders.items()}, examples=examples), episodes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--detail", action="store_true", help="Include example histories and pose details for each archive.")
    args = parser.parse_args()
    paths = [(f"{family}/{case}", LOCAL / family / case) for family, names in ARCHIVES for case in names]
    assert len(paths) == 26
    size = sum((folder / "trace.csv").stat().st_size for _, folder in paths)
    assert size <= 600 * 1024 * 1024
    toolchain = carry.load(ROOT / "toolchain.json")
    state = dict(rows=0, scored_rows=0, scroll_safe=[], last_destinations=Counter(),
                 mouth_masks_by_latch=Counter(), mouth_masks_by_saved_scroll=Counter(), zero_scroll_cameras=Counter())
    report, control_rows = {}, {}
    for name, folder in paths:
        proof, hashes = authenticate(folder, toolchain)
        scored, episodes = check_route(name, folder / "trace.csv", hashes, state)
        report[name] = proof | scored
        if name.startswith("E260/"):
            control_rows[name] = episodes["baseline"]
    aggregate = Counter()
    for receipt in report.values():
        aggregate.update(receipt["counts"])
        if not args.detail:
            receipt.pop("examples")
            receipt["leaders"] = {frame: row["x"] for frame, row in receipt["leaders"].items()}
    print(json.dumps(dict(controls=validate(control_rows), archive_bytes=size, archive_count=len(paths), aggregate=aggregate,
                          score=state, archives=report), indent=2))


if __name__ == "__main__":
    main()
