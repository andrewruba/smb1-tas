#!/usr/bin/env python3
"""Verify 4-2 pipe-height recovery scores from retained traces and game arithmetic."""

import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
sys.path.insert(0, str(ROOT / "experiments/E350-four-two-direct-roof-jumps"))
import jump

roof = jump.roof
stairs = jump.descent.stairs
DEADLINE, MOUTH, CAP = 7710, 812 * 16 + 15, 40
FIRST, LAST = 7626, 7665
TRACE_IDS = ("E025", "E118", "E122", "E145", "E162", "E197", "E310", "E313", "E315", "E330", "E337", "E338", "E345")
FILE_BYTES, ALL_BYTES = 80_000_000, 256 * 1024 * 1024
FILES, ROWS, CONTACTS = 80, 250_000, 600
ARITHMETIC, HORIZON = 4096, 160


def retreat(raw, updates, relaxed=False):
    """Closed form of the capped two-unit ramp, with the E342 grants if requested."""
    assert 0 <= updates <= HORIZON and -CAP <= raw <= CAP
    if relaxed:
        raw = min(0, raw)
    ramp = min(updates, max(0, (raw + CAP - 1) // 2))
    displacement = ramp * (raw - ramp - 1) - CAP * (updates - ramp)
    if relaxed:
        pushes = min(updates, max(0, (raw + 16 - 1) // 2))
        displacement += pushes * (pushes + 1 - raw - 16)
    return displacement


def contact(frame, ram):
    x = roof.position(ram)
    raw = int.from_bytes(ram[0x57:0x58], "big", signed=True)
    return dict(frame=frame, x=x / 16, y=ram[0xCE], raw_speed=raw, state=ram[0x1D],
                E345=(x + retreat(raw, DEADLINE - frame)) / 16,
                E342=(x + retreat(raw, DEADLINE - frame, True)) / 16)


def pinned_witness():
    source = ROOT / "experiments/E345-four-two-roof-turn-composition"
    path = LOCAL / "E345/fceux-witness-01"
    movie = source / "candidates/facing-three-return.fm2"
    samples, sha = stairs.pinned(path, movie, 7658, 7659)
    compact = json.loads((source / "evidence.json").read_text())
    retained = compact["diagnostic_movie"]
    assert retained["trace_sha256"] == sha
    assert retained["original_start_movie_sha256"] == roof.digest(movie)
    assert samples[7658][0xCE] < 128
    checked = contact(7659, samples[7659])
    assert (checked["x"], checked["y"], checked["raw_speed"], checked["state"]) == (937.75, 128, -24, 0)
    assert checked["E345"] == checked["E342"] == 813.75
    assert roof.optimistic_x(7659, roof.position(samples[7659]), -24) / 16 == checked["E345"]
    assert jump.envelope.return_allowance(-24, 51) == retreat(-24, 51, True)
    return dict(checked, movie_sha256=roof.digest(movie), trace_sha256=sha, miss_pixels=checked["E345"] - MOUTH / 16)


def observed():
    selected = sorted(path for key in TRACE_IDS for path in (LOCAL / key).rglob("trace.csv")
                      if path.stat().st_size < FILE_BYTES)
    total_bytes = sum(path.stat().st_size for path in selected)
    assert len(selected) <= FILES and total_bytes <= ALL_BYTES
    read = used = comparisons = 0
    differences, new_qualifiers = [], []
    for path in selected:
        last, seen = {}, set()
        any_crossing = False
        with path.open(newline="") as stream:
            rows = csv.DictReader(stream)
            if not {"frame", "ram_hex"} <= set(rows.fieldnames or ()):
                continue
            for row in rows:
                read += 1
                assert read <= ROWS
                frame = int(row["frame"])
                episode = row.get("episode_id", "single")
                if episode in seen or not FIRST <= frame <= LAST:
                    continue
                ram = bytes.fromhex(row["ram_hex"])
                y = ram[0xCE]
                if (ram[0xB5], ram[0x75F], ram[0x6D6], ram[0x0E]) != (1, 3, 6, 8):
                    continue
                before = last.get(episode)
                last[episode] = frame, y
                if before is None or before[0] != frame - 1 or not before[1] < 128 <= y:
                    continue
                seen.add(episode)
                comparisons += 1
                assert comparisons <= CONTACTS
                any_crossing = True
                compared = contact(frame, ram)
                if compared["E345"] != compared["E342"]:
                    compared.update(trace=str(path.relative_to(LOCAL)), episode=episode)
                    differences.append(compared)
                    if compared["E342"] <= MOUTH / 16 < compared["E345"]:
                        new_qualifiers.append(compared)
        used += any_crossing
    differences.sort(key=lambda row: (row["E342"], row["trace"], row["episode"]))
    return dict(eligible_files=len(selected), total_bytes=total_bytes, trace_rows=read, files_with_crossings=used,
                first_crossings=comparisons, changed_scores=len(differences), newly_qualifying=new_qualifiers,
                closest_changed=differences[0] if differences else None)


def geometry():
    archive = LOCAL / "E025/fresh-r000-001"
    path = archive / "columns.csv"
    receipt = json.loads((archive / "validation.json").read_text())
    wall_path = ROOT / "experiments/E336-four-two-high-wall-return-bound/evidence.json"
    wall = json.loads(wall_path.read_text())
    digest = roof.digest(path)
    assert digest == receipt["output_sha256"][path.name] == wall["terrain"]["columns_sha256"]
    with path.open(newline="") as stream:
        columns = {int(r["world_column"]) * 16: bytes.fromhex(r["tiles_hex"])
                   for r in csv.DictReader(stream) if r["visit"] == "10"}

    def tile(x, y):
        return columns[x // 16 * 16][(y - 32) // 16]

    assert all(tile(x, 64) == 0x61 for x in range(768, 960, 16))
    assert all(not tile(x, y) for x in range(912, 992, 16) for y in range(80, 160, 16))
    assert all(not tile(x, 64) for x in (960, 976))
    assert (tile(912, 160), tile(928, 160), tile(944, 160), tile(960, 160)) == (0, 0x10, 0x11, 0)
    assert (tile(800, 160), tile(816, 160), tile(832, 160)) == (0x10, 0x11, 0)
    listing = ROOT / "local/reference/smb1-disassembly/smb1.lst"
    assert roof.digest(listing) == wall["sources"]["listing_sha256"]
    content = listing.read_text()
    assert "0E3C0 0C 02 02 0D 0D" in content and "0E3DC 20 18 18 18 18 18" in content
    assert wall["wall_check_x"] == 992 - 13 and wall["deadline_x_floor"] > MOUTH / 16
    assert MOUTH == (816 - 3) * 16 - 1
    return dict(columns_sha256=digest, listing_sha256=roof.digest(listing),
                E336_evidence_sha256=roof.digest(wall_path), wall_return_bound=wall["deadline_x_floor"],
                opening_x=wall["opening_x"], roof_edge=960 - 3, pipe_left_edge=928 - 12,
                side_probe_y=24, first_pipe_side_y=160 - 24)


def vertical(y, fraction, target, budget):
    state = y, 0, 0, fraction
    samples = [y]
    while samples[-1] < target:
        assert len(samples) <= HORIZON and budget[0] < ARITHMETIC
        budget[0] += 1
        state = jump.advance_vertical(*state, 144)
        samples.append(state[0])
    return samples


def fall_control(phase, route, movie, first, last, ys):
    samples, digest = stairs.pinned(route, movie, first, last)
    release = next(frame for frame in range(first + 1, last + 1)
                   if samples[frame - 1][0x1D] == 0 and samples[frame][0x1D] == 2)
    assert samples[release][0x416] == phase
    assert all(samples[release + i][0xCE] == y for i, y in enumerate(ys[:-1]))
    assert samples[release + len(ys) - 1][0xCE] == 128
    return dict(trace_sha256=digest, release=release)


def ceil_div(value, divisor):
    return -(-value // divisor)


def arithmetic(terrain):
    budget = [0]
    earliest_release = 7268 + ceil_div(int((terrain["roof_edge"] - terrain["opening_x"]) * 16), CAP)
    assert earliest_release == FIRST
    e162 = ROOT / "experiments/E162-four-two-roof-landing-phase"
    sources = ((248, roof.CONTROL, roof.MOVIE, 7620, 7660),
               (0, LOCAL / "E162/fceux-drop-001", e162 / "candidates/clear-drop.fm2", 7620, 7662))
    bounds = {}
    for phase, folder, movie, first, last in sources:
        ys = vertical(32, phase, 128, budget)
        control = fall_control(phase, folder, movie, first, last, ys)
        deep = sum(37 <= y <= 47 for y in ys)
        side = [age for age, y in enumerate(ys) if 48 <= y <= 55]
        floor_x = terrain["roof_edge"] * 16 - 16 * deep - 8 * len(side)
        free = len(ys) - 1 - side[-1]
        assert free == 19
        reach = {}
        for terminal in (0, -13):
            budget[0] += free
            x = floor_x + sum(max(-24, terminal - 2 * remaining) for remaining in range(free))
            reach[terminal] = x / 16
        date = earliest_release + len(ys) - 1
        broad = reach[0] + retreat(0, DEADLINE - date, True) / 16
        assert broad > MOUTH / 16
        bounds[phase] = dict(control=control, last_blocked_age=side[-1], last_blocked_y=ys[side[-1]],
                             extreme_x_last_blocked=floor_x / 16, free_updates=free,
                             earliest_first_height=date, first_height_x_nonnegative=reach[0],
                             nonnegative_X_on_deadline=broad, first_height_x_at_least_minus_13=reach[-13])

    weak_updates = (-1 + 16 - 1) // 2
    closest = min(row["first_height_x_at_least_minus_13"] for row in bounds.values())
    pipe_underside = terrain["pipe_left_edge"] * 16 - 1
    west_edge_updates = ceil_div(int(closest * 16) - pipe_underside, CAP)
    drop_updates = min(len(vertical(128, fraction, terrain["first_pipe_side_y"], budget)) - 1
                       for fraction in range(256))
    east_to_west_updates = ceil_div(terrain["roof_edge"] * 16 - pipe_underside, CAP)
    east_bypass_floor = terrain["roof_edge"] - CAP * (DEADLINE - min(row["earliest_first_height"] for row in bounds.values())) / 16
    assert west_edge_updates + drop_updates > weak_updates and east_to_west_updates > weak_updates
    assert east_bypass_floor > MOUTH / 16 and budget[0] <= ARITHMETIC
    return dict(profiles=bounds, west_edge_updates=west_edge_updates, drop_updates=drop_updates,
                first_slow_west_pipe_side_update=west_edge_updates + drop_updates,
                first_west_pipe_side_after_east_exit=east_to_west_updates,
                weak_ramp_updates=weak_updates, east_bypass_X_on_deadline=east_bypass_floor,
                arithmetic_steps=budget[0])


def main():
    terrain = geometry()
    evidence = dict(mouth=MOUTH / 16, deadline=DEADLINE, witness=pinned_witness(),
                    geometry=terrain, bounds=arithmetic(terrain), archived=observed())
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
