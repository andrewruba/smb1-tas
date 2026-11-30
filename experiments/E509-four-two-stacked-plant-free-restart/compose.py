#!/usr/bin/env python3
"""Compose the measured NES stacked-strip phases with early running launches."""

import argparse
from collections import defaultdict
from functools import cache
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E509"
E461 = EXP / "E461-four-two-stacked-strip-release-phase"
E480 = EXP / "E480-four-two-stacked-release-jump"
E481 = EXP / "E481-four-two-early-stack-source"
BATCH = LOCAL / "E461/native"
PLANT_FREE = E481 / "candidates/stacked-shore-cap.fm2"
OLD_PARENT = EXP / "E458-four-two-stacked-strip-contact-phase/candidates/refined-stacked-strip.fm2"
RUNNING = E480 / "candidates/stacked-running-launch.fm2"
VERIFY = EXP / "E105-eight-four-nearer-fish/verify.py"
BRANCH, HOLD, CAP, BRIDGE, SHORE, END = 6934, 6938, 6955, 6982, 7055, 7163
LAUNCHES = range(6940, 6944)
LIMIT, WIDTH = 1_000_000, 120_000
RB, A = 65, 128

sys.path.insert(0, str(EXP / "E320-four-two-fast-release-source"))
import carry

spec = importlib.util.spec_from_file_location("prior_ground_comparison", EXP / "E479-four-two-gap-133-restart/restart.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
physics = prior.physics


def mask_text(mask):
    return "".join(c if mask & (1 << i) else "." for i, c in enumerate("RLDUTSBA"))


def gap(x, camera):
    return x // 16 - camera


def position(raw):
    x, motion = prior.window.motion(raw)
    return x, motion, carry.camera(raw)


def controls():
    old, old_sha = carry.pin_samples(OLD_PARENT, LOCAL / "E458/pin-leader-1")
    measured, cap_sha = carry.pin_samples(RUNNING, LOCAL / "E480/fceux-a1-6941-prep2")
    plant, plant_sha = carry.pin_samples(PLANT_FREE, LOCAL / "E481/pin-v7005-n7058a30-f7098a20")
    assert cap_sha == carry.load(E480 / "evidence.json")["pin"]["trace_sha256"]
    assert plant_sha == carry.load(E481 / "evidence.json")["pin"]["trace_sha256"]
    assert list(prior.stairs.movie_pads(RUNNING))[:7004] == list(prior.stairs.movie_pads(PLANT_FREE))[:7004]
    assert prior.stairs.movie_pads(OLD_PARENT)[:BRANCH] == prior.stairs.movie_pads(PLANT_FREE)[:BRANCH]
    for f in range(HOLD + 1, CAP + 1):
        before, after = measured[f - 1], measured[f]
        x, motion, camera = position(before)
        advance, effect = prior.horizontal(x, motion, after[0x6fc], before[0x1d] == 0, f == 6941)
        assert before[0x490] == after[0x490] == 255
        assert advance >= x and position(after) == (advance, effect, camera + advance // 16 - x // 16)
    assert position(measured[CAP])[0] == 850 * 16 + 1 and measured[CAP][0x57] == 40
    assert (carry.x16(plant[SHORE]), carry.camera(plant[SHORE])) == (17601, 969)
    return old, measured, plant, dict(hold_trace_sha256=old_sha, running_trace_sha256=cap_sha,
                                     shore_trace_sha256=plant_sha, matched_movement=CAP - HOLD)


def archived(old):
    receipt = carry.load(BATCH / "run.json")
    trace = BATCH / "trace.csv"
    runtime = carry.load(ROOT / "toolchain.json")
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["hashes_sha256"]["movie"] == carry.digest(OLD_PARENT)
    assert receipt["hashes_sha256"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert receipt["hashes_sha256"]["runner"] == carry.digest(ROOT / runtime["nesl"]["executable_path"])
    assert receipt["outputs_sha256"][trace.name] == carry.digest(trace)
    assert receipt["counters"]["episodes"] == 619
    entries = defaultdict(dict)
    for name, f, raw in carry.observed(BATCH):
        if HOLD <= f <= 6941:
            entries[f][name] = raw
    assert all(entries[f]["baseline"] == old[f] for f in entries)
    roots = {}
    counts = {}
    for f, entries_for_frame in entries.items():
        local_phases = {}
        for name, raw in entries_for_frame.items():
            x, motion, camera = position(raw)
            if (not carry.live(raw) or (raw[0xce], raw[0x1d], raw[0x490]) != (112, 0, 255)
                    or gap(x, camera) < 131 or not 20 <= motion[0] <= 40 or raw[0x0d] & A):
                continue
            if f == HOLD and raw[0x785] != 1:
                continue
            local_phases.setdefault((x, motion, camera), name)
        counts[f] = len(local_phases)
        if f == HOLD:
            roots = {pose: (name, ()) for pose, name in local_phases.items()}
    for name in {name for name, _ in roots.values()} - {"baseline"}:
        movie = BATCH / "candidates" / f"{name}.fm2"
        assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
    return roots, dict(native_trace_sha256=carry.digest(trace), observed_floor_counts=counts,
                       replayed_histories=receipt["counters"]["episodes"] - 1)


def all_held(old):
    ground = prior.window.choices(True).values()
    root_x, root_motion, camera = position(old[BRANCH])
    assert (root_x, root_motion[0], camera, old[BRANCH][0xCE], old[BRANCH][0x785]) == (12918, 18, 681, 112, 5)

    def tile(raw, x, y):
        page, col = (x >> 8) & 1, (x >> 4) & 15
        return raw[(0x5d0 if page else 0x500) + col + y - 32]

    for f in range(BRANCH, HOLD + 1):
        for x in range(root_x // 16, (root_x + (HOLD - BRANCH) * 40) // 16 + 1):
            assert tile(old[f], x + 3, 144) == 192 or tile(old[f], x + 12, 144) == 192
            assert tile(old[f], x + 2, 128) == tile(old[f], x + 13, 128) == 0
    active = {(root_x, root_motion): ()}
    widths, checks = {BRANCH: len(active)}, 0
    for f in range(BRANCH + 1, HOLD + 1):
        before, after = old[f - 1], old[f]
        assert before[0x490] == after[0x490] == 255 and carry.camera(after) == camera
        assert after[0x785] == HOLD + 1 - f
        assert prior.horizontal(*position(before)[:2], after[0x6fc], True) == position(after)[:2]
        following = {}
        for (x, motion), pads in active.items():
            for pad in ground:
                moved = prior.horizontal(x, motion, pad, True)
                checks += 1
                if moved[0] >= x:
                    following.setdefault(moved, pads + (pad,))
        active = following
        widths[f] = len(active)
    assert checks <= LIMIT
    roots = {(x, motion, camera): ("held-model", pads) for (x, motion), pads in active.items()
             if gap(x, camera) >= 131 and 20 <= motion[0] <= 40}
    return roots, dict(widths=widths, held_checks=checks, eligible=len(roots))


def search(roots, stock, free_air=False):
    air = tuple(prior.window.choices(False)) if free_air else (physics.input_class(RB, False, False),)
    air_checks = 0

    @cache
    def tail(motion, remaining):
        if remaining == 0:
            return 0, motion
        nonlocal air_checks
        best = None
        for action in air:
            after = physics.step(motion, *action)
            air_checks += 1
            if after[0] < 0:
                continue
            rest = tail(after, remaining - 1)
            if rest is None:
                continue
            travel, endpoint = rest
            result = after[0] + travel, endpoint
            if best is None or result > best:
                best = result
        return best

    active = {pose: (name, prefix, ()) for pose, (name, prefix) in roots.items()}
    ground_masks = prior.window.choices(True).values()
    launch = tuple(dict.fromkeys(physics.input_class(pad | A, True, False)
                                 for pad in (*range(4), *range(64, 68))))
    launch_pads = {physics.input_class(pad | A, True, False): pad | A
                   for pad in (*range(64, 68), *range(4))}
    leaders, useful = {}, {}
    advances = 0
    widths = {HOLD: len(active)}
    for date in range(HOLD + 1, max(LAUNCHES) + 1):
        upcoming = {}
        for (x, motion, camera), (root, prefix, path) in active.items():
            if date in LAUNCHES and motion[2] >= 25:
                vertical = 28 if motion[2] >= 28 else 25
                for action in launch:
                    moved = physics.step(motion, *action)
                    advances += 1
                    if moved[0] < 0:
                        continue
                    suffix = tail(moved, CAP - date)
                    if suffix is None:
                        continue
                    travel, endpoint = suffix
                    projected = x + moved[0] + travel
                    candidate = dict(root=root, launch=date, vertical=vertical, x16=projected,
                                     raw=endpoint[0], gap=gap(x, camera), prefix=prefix, pads=path + (launch_pads[action],))
                    cell = date, vertical
                    old = leaders.get(cell)
                    if old is None or (candidate["x16"], candidate["raw"]) > (old["x16"], old["raw"]):
                        leaders[cell] = candidate
                    if projected > stock and endpoint[0] == 40:
                        key = (root, date, vertical, x, endpoint, gap(x, camera))
                        useful.setdefault(key, candidate)
            if date == max(LAUNCHES):
                continue
            for pad in ground_masks:
                after_x, after = prior.horizontal(x, motion, pad, True)
                advances += 1
                if after_x < x:
                    continue
                scroll = after_x // 16 - x // 16
                upcoming.setdefault((after_x, after, camera + scroll), (root, prefix, path + (pad,)))
        widths[date] = len(upcoming)
        assert len(upcoming) <= WIDTH and advances + air_checks <= LIMIT
        active = upcoming
    return dict(ground_and_launch_checks=advances, air_checks=air_checks, air_cache_states=tail.cache_info().misses,
                ground_width=widths, leaders=list(leaders.values()), useful_count=len(useful)), sorted(
                    useful.values(), key=lambda row: (-row["x16"], -row["gap"], row["launch"], row["root"]))[:8]


def observe(frame, raw):
    x, motion, camera = position(raw)
    return dict(frame=frame, x16=x, x=x / 16, y=raw[0xce], raw=motion[0], gap=gap(x, camera),
                camera=camera, state=raw[0x1d], destination=list(raw[0x750:0x752]),
                live=carry.live(raw), slot1352=any(raw[0x0f+i] and raw[0x16+i] == 0x0d
                                    and 256*raw[0x6e+i]+raw[0x87+i] == 1352 for i in range(5)))


def native(choices, old, running, plant):
    if not choices:
        return None
    parent_pads = prior.stairs.movie_pads(PLANT_FREE)
    plans = []
    for idx, case in enumerate(choices, 1):
        root = OLD_PARENT if case["root"] in ("baseline", "held-model") else BATCH / "candidates" / f"{case['root']}.fm2"
        before = prior.stairs.movie_pads(root)
        for hold in (1, 2, 4):
            pads = list(parent_pads[BRANCH:END])
            pads[:HOLD - BRANCH] = tuple(map(mask_text, case["prefix"])) or before[BRANCH:HOLD]
            seq = tuple(map(mask_text, case["pads"]))
            pads[HOLD - BRANCH:case["launch"] - BRANCH] = seq
            for f in range(case["launch"] + 1, CAP + 1):
                pads[f - BRANCH - 1] = "R.....BA" if f < case["launch"] + hold else "R.....B."
            plans.append((f"root-{idx}-a{hold}", tuple(pads)))
    windows = ((BRANCH, BRANCH), (HOLD, CAP), (BRIDGE, BRIDGE), (SHORE, SHORE), (7138, END))
    job = carry.job_for(PLANT_FREE, BRANCH, END, plans, windows)
    assert job["limits"]["max_emulated_frames"] <= 24000
    carry.OUT = OUT
    rows, receipt = carry.batch("compose", PLANT_FREE, job, True)
    baseline = rows.pop("baseline")
    assert baseline[BRANCH] == old[BRANCH]
    assert all(baseline[f] == running[f] for f in range(HOLD, CAP + 1))
    assert all(raw == plant[f] for f, raw in baseline.items() if f in plant)
    picked = {name: [observe(f, ram) for f, ram in samples.items() if f in (CAP, BRIDGE, SHORE, 7152, 7160)]
              for name, samples in rows.items()}
    shore_goal = carry.x16(plant[SHORE])
    keep = [(name, points[2]) for name, points in picked.items() if points[2]["live"]
            and points[2]["raw"] == 40 and points[2]["gap"] >= 131 and points[2]["x16"] > shore_goal]
    pinned = None
    if keep:
        name, _ = max(keep, key=lambda pair: (pair[1]["gap"], pair[1]["x16"]))
        movie = OUT / "compose/candidates" / f"{name}.fm2"
        assert carry.digest(movie) == receipt["candidates"][movie.name]
        for platform in ("minimal", "offscreen"):
            folder = OUT / f"fceux-{platform}"
            if not folder.exists():
                subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie),
                                "--out", str(folder), "--start", str(BRANCH), "--end", str(END)],
                               cwd=ROOT, env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"),
                               check=False, stdout=sys.stderr)
            if (folder / "complete.txt").is_file():
                saved, trace_sha = carry.pin_samples(movie, folder)
                assert all(saved[f] == raw for f, raw in rows[name].items())
                pinned = dict(recipe=name, movie_sha256=carry.digest(movie), trace_sha256=trace_sha,
                              matching_samples=len(rows[name]), checkpoints=picked[name])
                break
        assert pinned
    receipt.pop("candidates")
    return dict(native=receipt, shore_leads=len(keep), pinned=pinned, results=picked)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--native", action="store_true")
    options = args.parse_args()
    old, running, plant, control = controls()
    roots, archived_control = archived(old)
    stock = carry.x16(running[CAP])
    result, recipes = search(roots, stock)
    expanded, expanded_recipes = search(roots, stock, free_air=True)
    extra, held_proof = all_held(old)
    extra = {pose: prefix for pose, prefix in extra.items() if pose not in roots}
    held_proof["new_roots"] = len(extra)
    extra_search, extra_recipes = search(extra, stock, free_air=True)
    report = dict(controls=control, archive=archived_control, incumbent_x=stock / 16, model=result,
                  independent_air=expanded, held_extension=dict(held_proof, comparison=extra_search),
                  unresolved_air_recipes=expanded_recipes + extra_recipes,
                  native=native(recipes, old, running, plant) if options.native else None)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
