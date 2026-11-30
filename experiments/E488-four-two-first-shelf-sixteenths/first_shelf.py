#!/usr/bin/env python3
"""Test ordinary 4-2 shelf controls at a one-sixteenth position cut."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE = ROOT / "local/experiments/E439/floors"
OUT = ROOT / "local/experiments/E488"
VERIFY = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
START, END = 6796, 6843
TARGET, GAP, SOURCE = 9017, 132, 9026
SCREENS = {"screen": (TARGET, GAP), "wide": (9009, 133)}
LIMIT, WIDTH = 4_000_000, 300_000

sys.path.insert(0, str(HERE.parent / "E349-four-two-open-shelf-carry"))
import continuous

shelf, carry = continuous.shelf, continuous.shelf.carry


def static_tiles(raw):
    return {cell: tile for cell, tile in shelf.terrain(raw).items() if tile in (0, 0x52, 0x54, 0x5a)}


def observe(raw):
    assert (raw[0x0e], raw[0xb5], raw[0x754], raw[0x704], raw[0x3a1], raw[0x723]) == (8, 1, 1, 0, 0, 0)
    return shelf.observed(raw)


def inputs():
    roots, controls = {}, {}
    for label in ("remake", "early"):
        movie, (rows, trace_sha) = shelf.seed(label)
        state = observe(rows[START])
        tiles = static_tiles(rows[START])
        previous = state
        for frame in range(START + 1, END + 1):
            previous, predicted = observe(rows[frame]), continuous.move(tiles, previous, rows[frame][0x6fc])
            assert previous == predicted, (label, frame, previous, predicted)
        roots[label] = movie, rows[START]
        controls[label] = dict(matched_updates=END - START, trace_sha256=trace_sha,
                               movie_sha256=carry.digest(movie), endpoint=continuous.position_summary(END, previous))
    report = carry.load(ARCHIVE.with_suffix(".json"))
    receipt = carry.load(ARCHIVE / "run.json")
    toolchain = carry.load(ROOT / "toolchain.json")
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["hashes_sha256"]["movie"] == controls["remake"]["movie_sha256"]
    assert receipt["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert receipt["hashes_sha256"]["runner"] == carry.digest(ROOT / toolchain["nesl"]["executable_path"])
    trace_sha = carry.digest(ARCHIVE / "trace.csv")
    assert trace_sha == report["native"]["trace_sha256"] == receipt["outputs_sha256"]["trace.csv"]
    rows = {label: raw for label, frame, raw in carry.observed(ARCHIVE) if frame == START}
    assert rows["baseline"] == roots["remake"][1]
    assert len(report["distinct_live_new_roots"]) == 16
    for label in report["distinct_live_new_roots"]:
        movie = ARCHIVE / "candidates" / f"{label}.fm2"
        assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
        assert report["observations"][label]["live_floor"]
        roots[label] = movie, rows[label]
    keys = {(observe(raw), tuple(static_tiles(raw).items())) for _, raw in roots.values()}
    assert len(keys) == len(roots)
    return roots, dict(pinned=controls, nesl_trace_sha256=trace_sha)


def head_position(previous, pad):
    grounded = previous.state == 0
    launch = grounded and bool(pad & 128) and not previous.previous_a
    motion = shelf.steer(previous.motion, pad & 127, grounded, launch, previous.sides)
    if launch:
        vy = -5 if previous.motion[2] >= 25 else -4
        force = fraction = 0
    else:
        vy, force, fraction = previous.vy, previous.force, previous.fraction
    return previous.x + motion[0], previous.y + vy + (force + fraction) // 256, motion


def head_upper(tiles, previous, pad, remaining):
    x, y, motion = head_position(previous, pad)
    vx, cached = motion[0], motion[2]
    optimistic = x + 16 + continuous.maximum_motion(vx, remaining)
    # A small Mario head bump ends any upward movement. At cached speed
    # at most 24, air cannot re-enter the running tier before ground
    # support. An eastward side correction requires nonpositive speed
    # and totals at most 16. Grant immediate raw 40 once foot support
    # is possible. Six Y pixels per update includes fractional carry.
    if abs(vx) <= 24 and cached <= 24 and y < 112:
        air_updates = min(remaining, (112 - y + 5) // 6)
        for update in range(1, air_updates + 1):
            left, right = (x - 16 - 40 * update) // 16, (x + 16 + 40 * update) // 16
            foot_rows = range((y + 32) & ~15, min(112 - 1, y + 6 * update) + 33, 16)
            if any(tiles.get((px & ~15, py), -1) != 0
                   for px in range(left + 3, right + 13) for py in foot_rows):
                air_updates = update - 1
                break
        optimistic = min(optimistic, x + 16 + 40 * remaining - 16 * air_updates)
    return x, y, optimistic


def compare(label, raw, target, gap_minimum):
    shelf.TARGET, shelf.SEPARATION = target, gap_minimum
    state, tiles = observe(raw), static_tiles(raw)
    active = {state: b""}
    advances = mutable = outside = 0
    peak, stopped = 1, None
    best_head = None
    candidates, heads = {}, {}
    for frame in range(START + 1, END + 1):
        upcoming = {}
        remaining = END - frame
        for previous, path in active.items():
            for pad in continuous.options(previous.state == 0):
                if advances >= LIMIT:
                    stopped = "advance limit"
                    break
                advances += 1
                try:
                    change = continuous.move(tiles, previous, pad)
                except continuous.TerrainChange:
                    mutable += 1
                    x, y, optimistic = head_upper(tiles, previous, pad, remaining)
                    cell = ((x // 16 + 8) & ~15, (y + 18) & ~15)
                    if best_head is None or (optimistic / 16, x / 16) > (best_head["upper_x"], best_head["x"]):
                        best_head = dict(frame=frame, cell=cell, x=x / 16, y=y,
                                         upper_x=optimistic / 16, pads=list(path + bytes((pad,))))
                    if optimistic >= target:
                        key = frame, *cell
                        old = heads.get(key)
                        if old is None or (optimistic / 16, x / 16) > (old["upper_x"], old["x"]):
                            heads[key] = dict(frame=frame, cell=cell, x=x / 16, y=y,
                                              upper_x=optimistic / 16, pads=list(path + bytes((pad,))))
                    continue
                except KeyError:
                    outside += 1
                    continue
                if (change.x + continuous.maximum_motion(change.motion[0], remaining) < target
                        or not continuous.camera_possible(change, remaining)):
                    continue
                if remaining == 0:
                    gap = change.x // 16 - change.camera
                    old = candidates.get(gap)
                    if change.motion[0] == 40 and gap >= gap_minimum and (old is None or change.x > old[0].x):
                        candidates[gap] = change, path + bytes((pad,))
                    continue
                upcoming.setdefault(change, path + bytes((pad,)))
                if len(upcoming) > WIDTH:
                    stopped = "layer limit"
                    break
            if stopped:
                break
        peak = max(peak, len(upcoming))
        if stopped or not upcoming:
            break
        active = upcoming
    return dict(root=label, start=continuous.position_summary(START, state), advances=advances,
                width=peak, last_frame=frame, interruption=stopped, outside=outside,
                mutable=mutable, best_head=best_head, heads=list(heads.values()),
                candidates=[dict(continuous.position_summary(END, state), pads=list(path))
                            for state, path in candidates.values()])


def playback(label, index, movie, raw, lead, head, target, gap):
    name = f"{label}{'-wide' if gap == 133 else ''}-{'head' if head else 'carry'}-{index}"
    lines = movie.read_bytes().splitlines(keepends=True)
    frames = [index for index, line in enumerate(lines) if line.startswith(b"|")]
    for frame, pad in enumerate(lead["pads"], START + 1):
        index = frames[frame - 1]
        fields = lines[index].split(b"|")
        assert fields[1] == b"0"
        fields[2] = "".join(button if pad & (1 << bit) else "."
                            for bit, button in enumerate("RLDUTSBA")).encode("ascii")
        lines[index] = b"|".join(fields)
    candidate = OUT / f"{name}.fm2"
    candidate.write_bytes(b"".join(lines))
    for platform in ("minimal", "offscreen"):
        folder = OUT / f"{name}-{platform}"
        if not folder.exists():
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(candidate),
                            "--out", str(folder), "--start", str(START), "--end", str(END)],
                           cwd=ROOT, env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"),
                           stdout=sys.stderr, check=False)
        if (folder / "complete.txt").is_file():
            break
    rows, sha = carry.pin_samples(candidate, folder)
    assert rows[START] == raw
    previous, tiles = observe(raw), static_tiles(raw)
    for frame, pad in enumerate(lead["pads"][:-1] if head else lead["pads"], START + 1):
        current = observe(rows[frame])
        assert continuous.move(tiles, previous, pad) == current, (name, frame)
        previous = current
    endpoint = continuous.position_summary(END, observe(rows[END]))
    kept = endpoint["gap"] >= gap and endpoint["speed"] == 40 and endpoint["x"] * 16 >= target
    if kept:
        (HERE / "candidates").mkdir(exist_ok=True)
        (HERE / "candidates" / candidate.name).write_bytes(candidate.read_bytes())
    result = dict(root=label, endpoint=endpoint, kept=kept,
                  candidate_sha256=carry.digest(candidate), trace_sha256=sha,
                  matched_prefix=len(lead["pads"]) - int(head),
                  continuation_cut=kept and endpoint["x"] * 16 >= SOURCE)
    if head:
        frame, cell = lead["frame"], tuple(lead["cell"])
        floor = next((f for f in range(frame, END + 1) if observe(rows[f]).state == 0), None)
        result.update(head=continuous.position_summary(frame, observe(rows[frame])),
                      tile_change=[shelf.terrain(rows[f])[cell] for f in (frame - 1, frame)],
                      head_y_speed=observe(rows[frame]).vy, first_floor=floor,
                      upper_x=lead["upper_x"])
    return result


def report(as_csv):
    runs = {name: carry.load(OUT / f"{name}.json") for name in SCREENS}
    assert runs["screen"]["controls"] == runs["wide"]["controls"]
    if as_csv:
        columns = ("screen", "root", "start_x", "start_speed", "start_force", "advances", "width", "last_frame",
                   "interruption", "outside", "mutable", "head_upper_x", "head_leads", "dry_leads")
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(columns)
        for name, run in runs.items():
            for row in run["screens"]:
                start, head = row["start"], row["best_head"]
                writer.writerow((name, row["root"], start["x"], start["speed"], start["force"], row["advances"],
                                 row["width"], row["last_frame"], row["interruption"], row["outside"], row["mutable"],
                                 head["upper_x"] if head else None, len(row["heads"]), len(row["candidates"])))
        return
    evidence = {"controls": runs["screen"]["controls"], "screens": {}}
    for name, run in runs.items():
        rows = run["screens"]
        xpos, gap = SCREENS[name]
        evidence["screens"][name] = dict(
            target_x=xpos / 16, minimum_gap=gap, roots=len(rows),
            advances=sum(row["advances"] for row in rows), width=max(row["width"] for row in rows),
            last_frame=max(row["last_frame"] for row in rows),
            interruptions=sum(bool(row["interruption"]) for row in rows),
            outside=sum(row["outside"] for row in rows), mutable=sum(row["mutable"] for row in rows),
            head_upper_x=max((row["best_head"]["upper_x"] for row in rows if row["best_head"]), default=None),
            head_leads=sum(len(row["heads"]) for row in rows),
            dry_leads=sum(len(row["candidates"]) for row in rows), pinned=run["pinned"])
    print(json.dumps(evidence, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--pin", action="store_true")
    parser.add_argument("--wide", action="store_true")
    parser.add_argument("--report", action="store_true")
    parser.add_argument("--csv", action="store_true")
    args = parser.parse_args()
    if args.report or args.csv:
        report(args.csv)
        return
    target, gap = SCREENS["wide" if args.wide else "screen"]
    OUT.mkdir(parents=True, exist_ok=True)
    roots, controls = inputs()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        work = {label: pool.submit(compare, label, raw, target, gap) for label, (_, raw) in roots.items()}
        screens = [future.result() for future in work.values()]
    pinned = []
    if args.pin:
        leads = []
        for row in screens:
            leads.extend((False, row["root"], lead) for lead in row["candidates"])
            leads.extend((True, row["root"], lead) for lead in row["heads"])
        leads.sort(key=lambda item: (item[0], -item[2].get("upper_x", item[2]["x"])))
        if not leads and not args.wide:
            labels = ("remake", "tie-21-inherited", "tie-21-right")
            by_label = {row["root"]: row["best_head"] for row in screens}
            leads = [(True, label, by_label[label]) for label in labels if by_label[label]]
        pinned = [playback(label, index, *roots[label], lead, head, target, gap)
                  for index, (head, label, lead) in enumerate(leads[:3], 1)]
    print(json.dumps(dict(controls=controls, screens=screens, pinned=pinned), indent=2))


if __name__ == "__main__":
    main()
