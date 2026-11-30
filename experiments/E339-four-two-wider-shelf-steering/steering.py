#!/usr/bin/env python3
"""Compare extended shelf steering from the verified 4-2 floor states."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import cache
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E333-four-two-coupled-low-force-restart"))
import restart as shelf


LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E339"
BRANCH, END = shelf.START, shelf.CHECK
STEER_END = 6802
ROOT_ADVANCE_LIMIT = 60_000_000 // 14
NATIVE_ADVANCE_LIMIT = 45_000
carry = shelf.carry


def archive(name, stock):
    directory = LOCAL / "E316" / name
    receipt = carry.load(directory / "run.json")
    trace = directory / "trace.csv"
    hashes = receipt["hashes_sha256"]
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert hashes["movie"] == carry.digest(stock)
    assert hashes["runner"] == carry.digest(ROOT / "external/nesl/build/nesl")
    assert hashes["rom"] == carry.load(ROOT / "toolchain.json")["baseline"]["rom_file_sha256"]
    trace_hash = carry.digest(trace)
    assert receipt["outputs_sha256"][trace.name] == trace_hash
    rows = {}
    for episode, frame, ram in carry.observed(directory):
        rows.setdefault(episode, {})[frame] = ram
    return directory, receipt, rows, trace_hash


def controls():
    pinned, checked = shelf.controls()
    movies, roots, samples = {}, {}, {}
    for label, (pose, tiles) in pinned.items():
        movie, (saved, _) = shelf.seed(label)
        movies[label], roots[label], samples[label] = movie, (pose, tiles), saved[BRANCH]

    directory, receipt, floors, floor_hash = archive("floors", movies["remake"])
    assert floors.pop("baseline")[BRANCH] == samples["remake"]
    assert len(floors) == 11
    for label, observations in floors.items():
        movie = directory / "candidates" / f"{label}.fm2"
        movie_hash = carry.digest(movie)
        assert receipt["candidate_sha256"][movie.name] == movie_hash
        ram = observations[BRANCH]
        pose, tiles = shelf.observed(ram), shelf.terrain(ram)
        assert (pose.state, pose.y, pose.camera) == (0, 128, 361)
        assert tiles == roots["remake"][1]
        movies[label], roots[label], samples[label] = movie, (pose, tiles), ram
        checked[label] = dict(movie_sha256=movie_hash, x=pose.x / 16,
                              movement=pose.motion, timer=pose.timer)

    _, _, launches, launch_hash = archive("launches", movies["remake"])
    matches = 0
    for label, rows in launches.items():
        if label == "baseline":
            continue
        root = label.split("-j", 1)[0]
        root = "remake" if root == "e311-stock" else root
        assert rows[BRANCH] == samples[root]
        pose, tiles = roots[root]
        for frame in range(BRANCH + 1, 6802):
            ram = rows[frame]
            pose = shelf.move(tiles, pose, ram[0x6FC])
            assert pose == shelf.observed(ram), (label, frame, pose, shelf.observed(ram))
            matches += 1
    return movies, roots, samples, dict(seeds=checked, floor_trace_sha256=floor_hash,
                                       launch_trace_sha256=launch_hash, launch_updates_checked=matches)


@cache
def pace_with_corrections(speed, updates):
    return sum(max(16, min(40, max(0, speed) + 2 * index)) for index in range(1, updates + 1))


def search_root(label, pose, tiles, prune=False):
    shelf.CUT = STEER_END
    tiles = {coordinate: tile for coordinate, tile in tiles.items() if tile in (0, 0x52, 0x54, 0x5A)}
    active = {(pose, -1, 0): b""}
    advances, outside, pruned = 0, 0, 0
    limit = 5_000_000 if prune else ROOT_ADVANCE_LIMIT
    peak = 1
    supports = {}
    complete = True
    for frame in range(BRANCH + 1, shelf.LAST + 1):
        following = {}
        for (old, held, coasts), path in active.items():
            for pad, next_held, next_coasts in shelf.actions(frame, old, held, coasts):
                if advances == limit:
                    complete = False
                    break
                advances += 1
                try:
                    new = shelf.move(tiles, old, pad)
                except KeyError:
                    outside += 1
                    continue
                if prune and frame >= STEER_END and new.x + pace_with_corrections(new.motion[0], END - frame) < shelf.TARGET:
                    pruned += 1
                    continue
                if shelf.support(new):
                    supports.setdefault((frame, new), path + bytes((pad,)))
                else:
                    following.setdefault((new, next_held, next_coasts), path + bytes((pad,)))
                    if len(following) > shelf.MAX_LAYER:
                        complete = False
                        break
            if not complete:
                break
        peak = max(peak, len(following))
        active = following
        if not complete or not active:
            break

    best_nearby = {}
    qualified = {}
    for (frame, new), path in supports.items():
        pace, gap = shelf.projection(new, frame)
        if gap >= 129 and (gap not in best_nearby or pace > best_nearby[gap]["pace_ticks"]):
            best_nearby[gap] = shelf.describe(label, frame, new, path)
        if gap >= shelf.SEPARATION and pace >= shelf.TARGET:
            key = frame, new.x, new.camera, new.motion, new.timer
            qualified.setdefault(key, shelf.describe(label, frame, new, path))

    summary = dict(root=label, complete=complete, last_frame=frame, advances=advances,
                   outside_terrain=outside, peak_live=peak, distinct_supports=len(supports),
                   relaxed_qualifiers=len(qualified), best_for_gap=best_nearby)
    if prune:
        summary["pruned_advances"] = pruned
    return summary, qualified


def model(roots, jobs, prune=False):
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        pending = [pool.submit(search_root, label, pose, tiles, prune) for label, (pose, tiles) in roots.items()]
        summaries, global_qualified = [], {}
        for job in pending:
            summary, qualified = job.result()
            print(f'{summary["root"]}: {summary["advances"]:,} advances, '
                  f'{summary["relaxed_qualifiers"]} relaxed qualifiers', file=sys.stderr, flush=True)
            summaries.append(summary)
            for key, row in qualified.items():
                global_qualified.setdefault(key, row)

    remaining = 2_000_000
    results = []
    ordered = sorted(global_qualified.items(), key=lambda item: -item[1]["pace_ticks"])
    for (frame, x, _, motion, _), row in ordered[:32]:
        result, used = shelf.bound.search(frame, x, motion, remaining)
        remaining -= used
        results.append({**row, "exact_bound_ticks": result, "bound_advances": used})
    results.sort(key=lambda row: (-row["exact_bound_ticks"], -row["possible_offset"], row["frame"]))
    return dict(roots=summaries, qualifies_globally=len(global_qualified), exact_bounds=results)


def selected(report):
    bounds = report["exact_bounds"]
    near = [row for root in report["roots"] for row in root["best_for_gap"].values()]
    near.sort(key=lambda row: (-row["pace_ticks"], -row["possible_offset"], row["frame"]))
    rows = [*bounds[:3], *(next((row for row in near if row["possible_offset"] >= gap), None)
                            for gap in (132, 131, 129))]
    return {(row["root"], tuple(row["pads"])): row for row in rows if row is not None}.values()


def native(movies, roots, samples, report, play):
    carry.OUT = OUT
    _, movie_rows, indices, _ = carry.fm2.read_movie(movies["remake"])
    original = {f: movie_rows[indices[f - 1]].split(b"|")[2].decode("ascii").replace(" ", ".")
                for f in range(BRANCH + 1, END + 1)}
    choices = list(selected(report))
    receipts, results = [], []
    for label, movie in movies.items():
        plans = {trial: (masks, row) for index, row in enumerate(choices) if row["root"] == label
                 for trial, masks in shelf.suffix(index, row, original)}
        if not plans:
            continue
        name = f"native-{label}"
        job = carry.job_for(movie, BRANCH, END, ((trial, masks) for trial, (masks, _) in plans.items()),
                            [(BRANCH, END)])
        observations, receipt = carry.batch(name, movie, job, play)
        assert observations["baseline"][BRANCH] == samples[label]
        for trial, frames in observations.items():
            if trial == "baseline":
                continue
            row = plans[trial][1]
            pose, tiles = roots[label]
            for frame, pad in enumerate(row["pads"], BRANCH + 1):
                pose = shelf.move(tiles, pose, pad)
                assert carry.live(frames[frame]) and pose == shelf.observed(frames[frame]), (trial, frame)
            if not carry.live(frames[END]):
                continue
            path = OUT / name / "candidates" / f"{trial}.fm2"
            assert carry.digest(path) == receipt["candidates"][path.name]
            results.append(dict(root=label, trial=trial, batch=name, path=str(path.relative_to(OUT)),
                                sha256=carry.digest(path), support=carry.pose(row["frame"], frames[row["frame"]]),
                                endpoint=carry.pose(END, frames[END]), model_updates=len(row["pads"])))
        receipt.pop("candidates")
        receipts.append(receipt)
    assert sum(row["advances"] for row in receipts) <= NATIVE_ADVANCE_LIMIT
    results.sort(key=lambda row: (-row["endpoint"]["x"], -row["endpoint"]["separation"]))
    return dict(receipts=receipts, results=results)


def pins(report, play):
    candidates = [row for row in report["results"] if row["endpoint"]["speed"] == 40]
    if not candidates:
        return {}
    by_gap = [("best-pace", candidates[0])]
    joint = next((row for row in candidates if row["endpoint"]["separation"] >= shelf.SEPARATION), None)
    if joint is not None and joint != candidates[0]:
        by_gap.append(("best-held-camera", joint))
    results = {}
    for label, selected in by_gap:
        source = OUT / selected["path"]
        movie = HERE / "candidates" / f"{label}.fm2"
        folder = OUT / f"pinned-{label}"
        if play and not folder.exists():
            movie.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, movie)
            subprocess.run([sys.executable, "-B", str(shelf.VERIFY), "--movie", str(movie), "--out", str(folder),
                            "--start", str(BRANCH), "--end", str(END)], cwd=ROOT, check=True, stdout=sys.stderr)
        assert carry.digest(movie) == carry.digest(source) == selected["sha256"]
        saved, trace_hash = carry.pin_samples(movie, folder)
        native_samples = {f: ram for trial, f, ram in carry.observed(OUT / selected["batch"])
                          if trial == selected["trial"]}
        assert saved == native_samples
        results[label] = dict(movie=str(movie.relative_to(HERE)), trace_sha256=trace_hash,
                              samples_matched=len(saved), **selected)
    return results


def compact(report, closed):
    for arm in (report["model"], closed):
        for row in arm["roots"]:
            row.pop("best_for_gap")
    for row in report["native"]["results"] + list(report["pins"].values()):
        for key in ("support", "endpoint"):
            row[key] = {field: row[key][field] for field in
                        ("frame", "x", "y", "speed", "force", "camera", "separation", "timer")}
    report["closing_model"] = closed
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "model", "close", "native", "pin", "report"))
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    movies, roots, samples, checked = controls()
    report = json.loads(json.dumps(dict(controls=checked)))
    if args.stage == "model":
        report["model"] = model(roots, args.jobs)
    elif args.stage != "check":
        saved = carry.load(OUT / "model.json")
        assert report["controls"] == saved["controls"]
        if args.stage == "close":
            pending = {row["root"]: roots[row["root"]] for row in saved["model"]["roots"] if not row["complete"]}
            report["closing_model"] = model(pending, args.jobs, prune=True)
        else:
            report = saved
            play = args.stage != "report"
            report["native"] = native(movies, roots, samples, report["model"], play)
            if args.stage in ("pin", "report"):
                report["pins"] = pins(report["native"], play)
            if not play:
                closure = carry.load(OUT / "closing-model.json")
                assert closure["controls"] == report["controls"]
                report = compact(report, closure["closing_model"])
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
