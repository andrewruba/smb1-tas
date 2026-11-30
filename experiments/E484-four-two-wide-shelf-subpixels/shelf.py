#!/usr/bin/env python3
"""Track subpixel pace from the pinned wider NES 4-2 shelf exit."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
ROOT = EXPERIMENTS.parent
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E484"
WIDE = EXPERIMENTS / "E286-four-two-airborne-clip-recovery"
MOVIE = WIDE / "candidates/wider-shelf-force.fm2"
ARCHIVE = LOCAL / "E286/wide/direct-a01-6813-rr"
VERIFY = EXPERIMENTS / "E105-eight-four-nearer-fish/verify.py"
EARLY, LATE, END = 6798, 6809, 6843
TARGET, GAP, PIPE_TARGET = 563 * 16 + 1, 132, 564 * 16 + 2
LIMIT = 8_000_000

sys.path.insert(0, str(EXPERIMENTS / "E349-four-two-open-shelf-carry"))
import continuous

shelf, carry = continuous.shelf, continuous.shelf.carry


def source_diagnostic():
    folder = LOCAL / "E435"
    movie = folder / "early-down.fm2"
    saved, digest = carry.pin_samples(movie, folder / "fceux-early")
    assert carry.digest(movie) == "3188d6fabb10f85df40d8d84a5344c33551aa101ac3cae277445b4a994c44f9c"
    assert digest == "d7804c02b7510ea47c1a10180d8df7e5cee747ba7bf8f3d379f7361a1a16658f"
    before, latch, rewrite = (saved[f] for f in (7159, 7160, 7162))
    x16_before, x16_latch = carry.x16(before), carry.x16(latch)
    assert (x16_before, x16_latch, latch[0x57], latch[0x6ff], latch[0x0e]) == (
        21567, 21584, 17, 2, 3)
    assert (list(latch[0x750:0x752]), list(rewrite[0x750:0x752])) == ([47, 0], [66, 8])
    evidence = EXPERIMENTS / "E306-four-two-prelanding-source-brake/evidence.json"
    bound = json.loads(evidence.read_text())["coverage"][-1]
    assert bound["frame"] == 7160 and bound["bounds"]["wide"]["x_for_column_test"] == 1346.875
    return dict(movie_sha256=carry.digest(movie), trace_sha256=digest, before_x=x16_before / 16,
                latch_x=x16_latch / 16, latch_raw=latch[0x57], latch_scroll=latch[0x6ff],
                latch_camera=carry.camera(latch), rewrite_frame=7162, rewrite_camera=carry.camera(rewrite),
                bound=bound["bounds"]["wide"])


def control(start):
    saved, digest = carry.pin_samples(MOVIE, ARCHIVE)
    witness = json.loads((WIDE / "evidence.json").read_text())["witnesses"]["wide"]
    assert digest == witness["trace_sha256"]
    assert carry.digest(MOVIE) == witness["movie_sha256"]
    root = shelf.observed(saved[start])
    expected = {EARLY: (7705, 124, (0, 208, 0, 3, 2), 361, 16),
                LATE: (7816, 105, (18, 176, 18, 3, 1), 361, 5)}
    assert (root.x, root.y, root.motion[:5], root.camera, root.timer) == expected[start]
    tiles = {cell: tile for cell, tile in shelf.terrain(saved[start]).items()
             if tile in (0, 0x52, 0x54, 0x5a)}
    previous = root
    for frame in range(start + 1, END + 1):
        point = saved[frame]
        assert (point[0x0e], point[0xb5], point[0x754], point[0x704], point[0x3a1], point[0x723]) == (
            8, 1, 1, 0, 0, 0)
        predicted = continuous.move(tiles, previous, point[0x6fc])
        actual = shelf.observed(point)
        assert predicted == actual, (frame, predicted, actual)
        previous = actual
    assert (previous.x, previous.camera, previous.motion[0]) == (9008, 430, 40)
    return saved, root, tiles, dict(
        movie_sha256=witness["movie_sha256"], trace_sha256=digest,
        matched_updates=END - start, first=continuous.position_summary(start, root),
        last=continuous.position_summary(END, previous))


def screen(start):
    saved, root, tiles, pinned = control(start)
    continuous.BRANCH = start
    shelf.TARGET, shelf.SEPARATION = TARGET, GAP
    results = continuous.compare("wide", root, tiles, limit=LIMIT, joint=True)
    return saved, tiles, {"control": pinned, "screen": results}


def first_head_contacts(start, tiles, expected):
    saved, _, _, _ = control(start)
    active = {shelf.observed(saved[start]): b""}
    contacts, admitted = 0, {}
    advances = 0
    for frame in range(start + 1, END + 1):
        upcoming = {}
        remaining = END - frame
        for pose, prefix in active.items():
            for mask in continuous.options(pose.state == 0):
                advances += 1
                try:
                    after = continuous.move(tiles, pose, mask)
                except continuous.TerrainChange:
                    contacts += 1
                    launch = pose.state == 0 and bool(mask & 128) and not pose.previous_a
                    incoming = shelf.steer(pose.motion, mask & 127, pose.state == 0, launch, pose.sides)
                    x16 = pose.x + incoming[0]
                    optimistic = x16 + 16 + continuous.maximum_motion(incoming[0], remaining)
                    if optimistic >= TARGET:
                        # Distinct small-Mario contact positions and dates are
                        # independent before the game's mutable block update.
                        key = frame, pose.camera, pose.y, x16 // 16
                        row = dict(frame=frame, x=x16 / 16, y_before=pose.y, camera_before=pose.camera,
                                   raw=incoming[0], force=incoming[1], hold_before=pose.timer,
                                   optimistic_x=optimistic / 16, pads=list(prefix + bytes((mask,))))
                        old = admitted.get(key)
                        if old is None or (row["optimistic_x"], row["x"]) > (old["optimistic_x"], old["x"]):
                            admitted[key] = row
                    continue
                except KeyError:
                    continue
                if (after.x + continuous.maximum_motion(after.motion[0], remaining) >= TARGET
                        and continuous.camera_possible(after, remaining)):
                    upcoming.setdefault(after, prefix + bytes((mask,)))
        assert advances <= LIMIT and len(upcoming) <= 300_000
        active = upcoming
        if not active:
            break
    assert contacts == expected
    leads = sorted(admitted.values(), key=lambda row: (
        -(int(row["x"]) - row["camera_before"] >= GAP),
        -row["optimistic_x"], row["frame"], row["camera_before"]))
    return dict(contacts=contacts, advance_count=advances, distinct_viable_contacts=len(leads), leads=leads[:3])


def write_candidate(label, lead, start):
    lines = MOVIE.read_bytes().splitlines(keepends=True)
    frame_rows = [index for index, row in enumerate(lines) if row.startswith(b"|")]
    assert len(lead["pads"]) <= END - start
    for frame, mask in enumerate(lead["pads"], start + 1):
        index = frame_rows[frame - 1]
        fields = lines[index].split(b"|")
        assert fields[1] == b"0"
        fields[2] = "".join(button if mask & (1 << i) else "."
                            for i, button in enumerate("RLDUTSBA")).encode("ascii")
        lines[index] = b"|".join(fields)
    path = OUT / f"{label}.fm2"
    path.write_bytes(b"".join(lines))
    return path


def playback(label, path, start):
    for platform in ("minimal", "offscreen"):
        folder = OUT / f"{label}-{platform}"
        if not folder.exists():
            subprocess.run(
                [sys.executable, "-B", str(VERIFY), "--movie", str(path),
                 "--out", str(folder), "--start", str(start), "--end", str(END)],
                cwd=ROOT, env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"),
                stdout=sys.stderr, check=False)
        if (folder / "complete.txt").is_file():
            break
    return carry.pin_samples(path, folder)


def pin(label, lead, saved, tiles, start):
    path = write_candidate(label, lead, start)
    rows, digest = playback(label, path, start)
    assert rows[start] == saved[start]
    previous = shelf.observed(rows[start])
    for frame, mask in enumerate(lead["pads"], start + 1):
        actual = shelf.observed(rows[frame])
        assert continuous.move(tiles, previous, mask) == actual, frame
        previous = actual
    end = continuous.position_summary(END, previous)
    assert all(end[field] == lead[field] for field in end)
    useful = (end["gap"] >= 133 and end["x"] > 563) or (end["gap"] >= 132 and end["x"] > 563.5)
    if useful:
        target = HERE / "candidates" / f"{label}.fm2"
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(path.read_bytes())
    return dict(movie_sha256=carry.digest(path), trace_sha256=digest,
                matched_updates=END - start, retained=useful, last=end,
                eligible_source=end["x"] * 16 >= PIPE_TARGET)


def pin_head(label, lead, saved, tiles, start):
    path = write_candidate(label, lead, start)
    rows, digest = playback(label, path, start)
    assert rows[start] == saved[start]
    previous = shelf.observed(rows[start])
    for frame, mask in enumerate(lead["pads"][:-1], start + 1):
        actual = shelf.observed(rows[frame])
        assert continuous.move(tiles, previous, mask) == actual, frame
        previous = actual
    frame = lead["frame"]
    hit = shelf.observed(rows[frame])
    brick = ((hit.x // 16 + 8) & ~15, (hit.y + 18) & ~15)
    before_tile = shelf.terrain(rows[frame - 1])[brick]
    after_tile = shelf.terrain(rows[frame])[brick]
    assert (frame, brick, before_tile, after_tile, previous.vy, hit.vy, hit.y, hit.motion[0]) == (
        6814, (496, 80), 0x52, 0x23, -2, 0, 77, 24)
    floor = next(f for f in range(frame + 1, END + 1) if rows[f][0x1d] == 0)

    # Before Y112, both foot probes only reach these empty bands
    # within nine maximal walking-speed updates from the bump.
    earliest_floor_steps = (112 - hit.y + 3) // 4
    left = (hit.x - 24 * earliest_floor_steps) // 16
    right = (hit.x + 24 * earliest_floor_steps) // 16
    for x in range(left + 3, right + 13):
        assert all(tiles[x & ~15, y] == 0 for y in (96, 112, 128))
    # Charge only the unavoidable air cap before possible support,
    # then generously give instant raw 40 thereafter.
    dry_upper = hit.x + 24 * earliest_floor_steps + 40 * (END - frame - earliest_floor_steps)
    end = shelf.observed(rows[END])
    useful = (end.motion[0] == 40 and rows[END][0x0e] == 8 and rows[END][0xb5] == 1
              and end.x // 16 - end.camera >= GAP and end.x > 563 * 16)
    if useful and (end.x // 16 - end.camera >= 133 or end.x > 563 * 16 + 8):
        target = HERE / "candidates" / f"{label}.fm2"
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(path.read_bytes())
    return dict(movie_sha256=carry.digest(path), trace_sha256=digest,
                prefix_matches=frame - start - 1,
                head=continuous.position_summary(frame, hit), brick=list(brick),
                tile_before=before_tile, tile_after=after_tile, contact_y_speed=hit.vy,
                first_floor=continuous.position_summary(floor, shelf.observed(rows[floor])),
                relaxed_floor_frame=frame + earliest_floor_steps, relaxed_end_x=dry_upper / 16,
                last=continuous.position_summary(END, end), useful=useful)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pin", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    result = {"source_diagnostic": source_diagnostic()}
    remaining_pins = 3
    for start in (LATE, EARLY):
        saved, tiles, arm = screen(start)
        leads = arm["screen"]["qualifying"]
        if args.pin:
            arm["pinned"] = {f"gap-{lead['gap']}": pin(f"{start}-gap-{lead['gap']}", lead, saved, tiles, start)
                             for lead in leads[:remaining_pins]}
            remaining_pins -= len(arm["pinned"])
        result[start] = arm
        if leads:
            break
    if EARLY in result and not result[EARLY]["screen"]["qualifying"]:
        saved, _, tiles, _ = control(EARLY)
        heads = first_head_contacts(EARLY, tiles, result[EARLY]["screen"]["mutable_head_contact"])
        if args.pin:
            heads["pinned"] = [pin_head(f"head-{i}", lead, saved, tiles, EARLY)
                               for i, lead in enumerate(heads["leads"], 1)]
        result["mutable_head"] = heads
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
