#!/usr/bin/env python3
"""Measure two missed high pipes in the stock NES 4-2 warp room."""

import argparse
from collections import Counter
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E518"
MOVIE = EXP / "E123-warp-room-ground-start/candidates/earlier-high-floor.fm2"
SOURCE = EXP / "E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
VERIFY = EXP / "E105-eight-four-nearer-fish/verify.py"
START, FIRST_END, SECOND_END, THIRD_END = 7316, 7367, 7480, 7440
BASE_X, CAP = 182 * 16 + 1, 40
RB, RBA = "R.....B.", "R.....BA"

sys.path.insert(0, str(EXP / "E320-four-two-fast-release-source"))
import carry
carry.OUT = OUT


def inputs(movie):
    return carry.fm2.read_movie(movie)[3]


def tile(raw, x, y):
    bank = 0x5d0 if (x >> 8) & 1 else 0x500
    return raw[bank + ((x >> 4) & 15) + y - 32]


def control():
    pinned, sha = carry.pin_samples(MOVIE, LOCAL / "E123/fceux-earlier-high-floor-001")
    assert inputs(MOVIE)[:7161] == inputs(SOURCE)[:7161]
    entry = pinned[START]
    assert carry.live(entry) and (carry.x16(entry), entry[0xce], entry[0x1d], entry[0x57]) == (BASE_X, 112, 0, 40)
    assert entry[0x750:0x752] == bytes((47, 0))
    assert all(carry.x16(pinned[f]) - BASE_X == (f - START) * CAP for f in range(START, SECOND_END + 1))
    assert all(tuple(tile(pinned[f], x + 16*i, y) for i in range(3)) == (25, 26, 27)
               for f, x, y in ((7360, 256, 80), (7388, 352, 80), (7416, 416, 112)))
    old = pinned[7363]
    assert (carry.x16(old), old[0xce], pinned[7364][0xce]) == (4793, 47, 51)
    return pinned, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=sha, source_prefix=7161,
                        baseline_miss=[point(f, pinned[f]) for f in (7363, 7364, 7388, 7416, 7431)])


def point(f, raw):
    x = carry.x16(raw)
    return dict(frame=f, x=x / 16, y=raw[0xce], raw=carry.signed(raw[0x57]), force=raw[0x705],
                y_fraction=raw[0x416], vy=carry.signed(raw[0x9f]), state=raw[0x1d],
                camera=carry.camera(raw), live=carry.live(raw), destination=list(raw[0x750:0x752]))


def cap(frame, raw):
    return (carry.live(raw) and carry.x16(raw) == BASE_X + (frame - START) * CAP
            and raw[0x57] == CAP and raw[0x750:0x752] == bytes((47, 0)))


def on_pipe(frame, raw, y, left, right):
    if not (cap(frame, raw) and raw[0xce] == y and raw[0x1d] == 0):
        return False
    integer = carry.x16(raw) // 16
    return any(left <= integer + offset < right and tile(raw, integer + offset, y + 32) in (25, 26, 27)
               for offset in (3, 12))


def support(rows, y, left, right):
    return next((point(f, ram) for f, ram in rows.items() if on_pipe(f, ram, y, left, right)), None)


def roof(rows):
    return next((point(f, ram) for f, ram in rows.items() if f >= 7400 and cap(f, ram)
                 and ram[0xce] == 32 and ram[0x1d] == 0), None)


def plan(end, jumps):
    pads = [RB] * (end - START)
    for date, length in jumps:
        for frame in range(date, min(end + 1, date + length)):
            pads[frame - START - 1] = RBA
    return tuple(pads)


def replay(name, end, paths, windows, stock, max_budget):
    job = carry.job_for(MOVIE, START, end, ((case, plan(end, jumps)) for case, jumps in paths.items()), windows)
    assert job["limits"]["max_emulated_frames"] <= max_budget
    rows, receipt = carry.batch(name, MOVIE, job, True)
    assert all(stock[f] == raw for f, raw in rows.pop("baseline").items())
    assert all(samples[START] == stock[START] for samples in rows.values())
    return rows, receipt


def fresh(rows, contact, y, left, right, delays):
    return [date for date in (contact["frame"] + step for step in delays)
            if date - 1 in rows and on_pipe(date - 1, rows[date - 1], y, left, right)
            and not rows[date - 1][0x0d] & 128]


def strongest(candidates, limit):
    ranked = sorted(candidates.items(), key=lambda item: (item[1]["frame"], -item[1]["x"], item[0]))
    distinct = {}
    for name, foot in ranked:
        key = foot["frame"], foot["x"], foot["force"], foot["y_fraction"]
        distinct.setdefault(key, (name, foot))
    return list(distinct.values())[:limit]


def compact(receipt, hits):
    return dict(checked_movies=receipt["trials"], advances=receipt["advances"],
                trace_sha256=receipt["trace_sha256"], successes=len(hits),
                contact_dates=dict(sorted(Counter(foot["frame"] for foot in hits.values()).items())),
                earliest=min(hits.items(), key=lambda item: item[1]["frame"], default=None))


def first(stock):
    paths = {f"j{day}-a{length}": ((day, length),) for day, length in product(range(7317, 7330), range(16, 33))}
    rows, receipt = replay("first", FIRST_END, paths, ((START, FIRST_END),), stock, 25_000)
    hits = {name: foot for name, samples in rows.items() if (foot := support(samples, 48, 256, 304))}
    return rows, paths, hits, receipt


def second(stock, first_rows, first_paths, first_hits):
    paths = {}
    for name, foot in strongest(first_hits, 4):
        dates = fresh(first_rows[name], foot, 48, 256, 304, range(1, 5))
        for date, hold in product(dates, (*range(1, 9), 10, 12, 14)):
            paths[f"{name}-r{date}-a{hold}"] = (*first_paths[name], (date, hold))
    if not paths:
        return {}, paths, {}, {}, {}, None
    windows = ((START, START), (7350, 7420), (7424, 7440), (7475, SECOND_END))
    rows, receipt = replay("second", SECOND_END, paths, windows, stock, 38_000)
    hits = {name: foot for name, frames in rows.items() if (foot := support(frames, 48, 352, 400))}
    next_pipes = {name: foot for name, frames in rows.items() if (foot := support(frames, 80, 416, 464))}
    roofs = {name: foot for name, frames in rows.items() if (foot := roof(frames))}
    return rows, paths, hits, next_pipes, roofs, receipt


def third(stock, second_rows, second_paths, second_hits):
    paths = {}
    for name, foot in strongest(second_hits, 2):
        dates = fresh(second_rows[name], foot, 48, 352, 400, range(1, 5))
        for date, hold in product(dates, range(1, 9)):
            paths[f"{name}-r{date}-a{hold}"] = (*second_paths[name], (date, hold))
    if not paths:
        return {}, paths, {}, {}, None
    rows, receipt = replay("third", THIRD_END, paths, ((START, START), (7380, THIRD_END)), stock, 24_000)
    hits = {name: foot for name, frames in rows.items() if (foot := support(frames, 80, 416, 464))}
    roofs = {name: foot for name, frames in rows.items() if (foot := roof(frames))}
    return rows, paths, hits, roofs, receipt


def pin(arm, name, rows, receipt, end):
    movie = OUT / arm / "candidates" / f"{name}.fm2"
    assert carry.digest(movie) == receipt["candidates"][movie.name]
    for platform in ("minimal", "offscreen"):
        folder = OUT / f"fceux-{arm}-{platform}"
        if not folder.exists():
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie),
                            "--out", str(folder), "--start", str(START), "--end", str(end)], cwd=ROOT,
                           env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"),
                           check=False, stdout=sys.stderr)
        if (folder / "complete.txt").is_file():
            observed, sha = carry.pin_samples(movie, folder)
            assert all(raw == observed[f] for f, raw in rows.items())
            retained = HERE / "candidates" / f"{arm}-high-pipe.fm2"
            retained.parent.mkdir(exist_ok=True)
            if not retained.exists():
                shutil.copyfile(movie, retained)
            assert carry.digest(retained) == carry.digest(movie)
            return dict(tape=name, trace_sha256=sha, movie_sha256=carry.digest(movie), matched_samples=len(rows),
                        first=support(observed, 48, 256, 304), second=support(observed, 48, 352, 400),
                        next=support(observed, 80, 416, 464), roof=roof(observed))
    raise RuntimeError(f"No complete pinned replay for {name}")


def fixed_suffix(stock, repair):
    early = HERE / "candidates/third-high-pipe.fm2"
    partial = OUT / "fceux-third-minimal"
    if not (partial / "complete.txt").is_file():
        partial = OUT / "fceux-third-offscreen"
    earlier, _ = carry.pin_samples(early, partial)
    first_coast, last_coast = (7345, 7374) if repair else (0, -1)
    if repair:
        assert all((earlier[f-1][0x1d], earlier[f-1][0x57], earlier[f-1][0x33], earlier[f][0x6fc] & 3)
                   == (1, 40, 1, 1) for f in range(first_coast, last_coast + 1))
        assert (earlier[7415][0x705], (earlier[7415][0x705] - 30 * 228 - 208) % 256) == (180, 44)
    base_rows = MOVIE.read_bytes().splitlines(keepends=True)
    changed_rows = early.read_bytes().splitlines(keepends=True)
    indexed = [i for i, line in enumerate(base_rows) if line.startswith(b"|")]
    assert indexed == [i for i, line in enumerate(changed_rows) if line.startswith(b"|")]
    for frame, index in enumerate(indexed, 1):
        if frame <= 7416:
            base = base_rows[index].split(b"|")
            changed = changed_rows[index].split(b"|")
            assert base[1] == changed[1] and base[3:] == changed[3:]
            base[2] = changed[2]
            if first_coast <= frame <= last_coast:
                assert base[2].startswith(b"R")
                base[2] = b"." + base[2][1:]
            if repair and frame == 7416:
                base[2] = b".L......"
            base_rows[index] = b"|".join(base)
    label = "repaired" if repair else "fixed"
    movie = OUT / f"{label}-suffix.fm2"
    movie.write_bytes(b"".join(base_rows))
    inherited, modified = inputs(early), inputs(movie)
    altered = set(range(first_coast, last_coast + 1)) | ({7416} if repair else set())
    assert all(inherited[f-1] == modified[f-1] for f in range(1, 7417) if f not in altered)
    assert modified[7416:] == inputs(MOVIE)[7416:]
    samples = None
    for platform in ("minimal", "offscreen"):
        folder = OUT / f"fceux-{label}-{platform}"
        if not folder.exists():
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie),
                            "--out", str(folder), "--start", str(START), "--end", "7940"], cwd=ROOT,
                           env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"),
                           check=False, stdout=sys.stderr)
        if (folder / "complete.txt").is_file():
            samples, sha = carry.pin_samples(movie, folder)
            break
    assert samples is not None
    same_prefix = first_coast if repair else 7417
    assert all(samples[f] == earlier[f] for f in range(START, same_prefix))
    if repair:
        assert all((carry.x16(samples[f]), samples[f][0xce], samples[f][0x1d]) ==
                   (carry.x16(earlier[f]), earlier[f][0xce], earlier[f][0x1d]) for f in range(START, 7417))
        assert (samples[7416][0x57], samples[7416][0x705], samples[7416][0x33]) == (40, 44, 2)
    landing = roof(samples)
    assert (stock[7416][0xce], samples[7416][0xce], stock[7416][0x1d], samples[7416][0x1d]) == (80, 80, 0, 0)
    first_warp = next((f for f, raw in samples.items() if raw[0x6d6] == 6 and raw[0x723]), None)
    first_world = next((f for f, raw in samples.items() if (raw[0x75f], raw[0x75c], raw[0x0e], raw[0x750], raw[0x751])
                        == (7, 0, 3, 48, 0)), None)
    ready = next((f for f, raw in samples.items() if (raw[0x75f], raw[0x75c], raw[0x770], raw[0x772], raw[0x0e],
                                                      raw[0x750], raw[0x751]) == (7, 0, 1, 3, 8, 48, 0)), None)
    if ready is not None and ready <= 7933:
        retained = HERE / "candidates" / f"third-high-pipe-{label}-suffix.fm2"
        if not retained.exists():
            shutil.copyfile(movie, retained)
        assert carry.digest(retained) == carry.digest(movie)
    return dict(movie_sha256=carry.digest(movie), trace_sha256=sha, resumed_on=7417,
                proved_same_prefix_samples=same_prefix - START, first_roof=landing, first_warp=first_warp,
                world_eight=first_world, playable_8_1=ready,
                points={f: point(f, samples[f]) for f in (7416, 7431, 7546, 7596, 7659, 7710, 7711, 7933)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pin", action="store_true")
    parser.add_argument("--first-only", action="store_true")
    parser.add_argument("--return", dest="fixed_return", action="store_true")
    parser.add_argument("--force-match", action="store_true")
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.report:
        completed = carry.load(OUT / "final.json")
        completed["fixed_suffix"] = carry.load(OUT / "fixed-result.json")
        completed["force_matched_suffix"] = carry.load(OUT / "force-result.json")
        print(json.dumps(completed, indent=2))
        return
    stock, proof = control()
    if args.fixed_return or args.force_match:
        print(json.dumps(fixed_suffix(stock, args.force_match), indent=2))
        return
    first_rows, first_paths, first_hits, receipt = first(stock)
    report = dict(controls=proof, first=compact(receipt, first_hits), pinned={})
    if args.pin and first_hits:
        name, _ = strongest(first_hits, 1)[0]
        report["pinned"]["first"] = pin("first", name, first_rows[name], receipt, FIRST_END)
    if not args.first_only:
        second_rows, second_paths, hits, next_hits, roofs, receipt = second(stock, first_rows, first_paths, first_hits)
        if receipt:
            report["second"] = dict(higher=compact(receipt, hits), next_pipe=compact(receipt, next_hits),
                                    roof=compact(receipt, roofs))
        third_rows, third_paths, final, final_roofs, third_receipt = third(stock, second_rows, second_paths, hits)
        if third_receipt:
            report["third"] = dict(next_pipe=compact(third_receipt, final), roof=compact(third_receipt, final_roofs))
            report["third"]["lead"] = [dict(tape=name, jumps=third_paths[name], contact=foot)
                                       for name, foot in strongest(final, 1)]
        if args.pin and (final or hits):
            arm, choices, rows, limit = ("third", final, third_rows, THIRD_END) if final else ("second", hits, second_rows, SECOND_END)
            name, _ = strongest(choices, 1)[0]
            report["pinned"][arm] = pin(arm, name, rows[name], third_receipt if final else receipt, limit)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
