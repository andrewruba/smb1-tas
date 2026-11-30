#!/usr/bin/env python3
"""Replay stock NES pipe-top jumps from the E481 4-2 approach."""

from collections import Counter
import importlib.util
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E485"
PARENT = HERE.parent / "E481-four-two-early-stack-source"
MOVIE = PARENT / "candidates/stacked-shore-cap.fm2"
BRANCH, NEAR_END, END = 7055, 7089, 7160

spec = importlib.util.spec_from_file_location("stacked_source", PARENT / "source.py")
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
carry, contact, recovery = parent.carry, parent.early.contact, parent.recovery
carry.OUT = OUT
CAP, PIXEL = contact.CAP, contact.PIXEL


def controls():
    proof = carry.load(PARENT / "evidence.json")["pin"]
    folder = OUT.parent / "E481" / f"pin-{proof['label']}"
    pinned, trace_sha = carry.pin_samples(MOVIE, folder)
    assert (carry.digest(MOVIE), trace_sha) == (proof["movie_sha256"], proof["trace_sha256"])
    assert (carry.x16(pinned[BRANCH]), pinned[BRANCH][0xCE], pinned[BRANCH][0x57],
            carry.camera(pinned[BRANCH])) == (17601, 176, CAP, 969)
    assert all(carry.x16(pinned[f]) == carry.x16(pinned[BRANCH]) + CAP * (f - BRANCH)
               and not pinned[f][0x785] and carry.x16(pinned[f]) // PIXEL - carry.camera(pinned[f]) == 131
               for f in range(BRANCH, END + 1))
    for file, sha in recovery.audit.GAME_SOURCE.items():
        assert carry.digest(recovery.audit.GAME_DIR / file) == sha
    return pinned, dict(movie_sha256=proof["movie_sha256"], trace_sha256=trace_sha)


def batch(name, end, schedules, windows, pinned, budget):
    job = carry.job_for(MOVIE, BRANCH, end, schedules, windows)
    assert job["limits"]["max_emulated_frames"] <= budget
    data, receipt = carry.batch(name, MOVIE, job, True)
    assert data.pop("baseline") == {f: pinned[f] for first, last in windows for f in range(first, last + 1)}
    receipt.pop("candidates")
    return data, receipt


def on_cap(frame, ram, pinned):
    return carry.live(ram) and ram[0x57] == CAP and carry.x16(ram) == carry.x16(pinned[frame])


def support(frame, ram, pinned, y, west, east):
    return (on_cap(frame, ram, pinned) and ram[0xCE] == y and ram[0x1D] == 0
            and west * PIXEL <= carry.x16(ram) < east * PIXEL)


def near(pinned):
    choices = {f"near-{date}-a{hold}": (date, hold)
               for date, hold in product(range(7056, 7060), range(7, 20))}
    cases = [(name, carry.route(BRANCH, NEAR_END, (jump,))) for name, jump in choices.items()]
    data, receipt = batch("near", NEAR_END, cases, ((BRANCH, NEAR_END),), pinned, 9000)
    origins, diagnostics = {}, {}
    for name, samples in data.items():
        supports = [f for f, ram in samples.items() if support(f, ram, pinned, 128, 1140, 1181)]
        fresh = [f for f in range(7084, 7089) if f-1 in supports and not samples[f-1][0x6FC] & 128
                 and all(on_cap(p, samples[p], pinned) for p in range(BRANCH, f))]
        if supports:
            diagnostics[name] = dict(first=contact.point(supports[0], samples[supports[0]]), launch_dates=fresh)
        if fresh:
            shape = tuple((f, samples[f-1]) for f in fresh)
            origins.setdefault(shape, (name, choices[name], fresh, supports[0]))
    ranked = sorted(origins.values(), key=lambda entry: (-len(entry[2]), entry[3], entry[0]))
    return ranked[:3], dict(receipt=receipt, near_supports=diagnostics, distinct_origins=len(ranked))


def tall(pinned, origins):
    if not origins:
        return {}, {}, {}, dict(receipt=None)
    plans, cases = {}, []
    for name, jump, dates, _ in origins:
        for launch, hold in product(dates, range(10, 31, 2)):
            label = f"{name}-direct-{launch}-a{hold}"
            plans[label] = (jump, (launch, hold))
            cases.append((label, carry.route(BRANCH, END, plans[label])))
    assert len(cases) <= 165
    windows = ((BRANCH, BRANCH), (7083, 7091), (7108, END))
    data, receipt = batch("direct", END, cases, windows, pinned, 25000)
    results = {name: inspect(samples, pinned, plans[name][1][0]) for name, samples in data.items()}
    return data, results, plans, dict(receipt=receipt, origins=[item[0] for item in origins])


def inspect(samples, pinned, first, jump=None):
    launched = samples[first][0x9F] >= 128 and samples[first][0x1D] == 1
    tops = {key: next((contact.point(f, ram) for f, ram in samples.items()
                       if f >= 7108 and support(f, ram, pinned, y, west, east)), None)
            for key, (y, west, east) in {
                "tall": (64, 1236, 1277), "brick": (112, 1268, 1309), "source": (128, 1332, 1357),
            }.items()}
    poses = [contact.point(f, ram) for f, ram in samples.items() if f >= 7108 and carry.live(ram)]
    safe = [p for p in poses if p["camera"] <= 1216 and p["destination"] == [47, 0]]
    source = [p for p in safe if p["x16"] >= contact.MOUTH and p["y"] == 128
              and samples[p["frame"]][0x1D] == 0]
    first_reset = next((p for p in poses if p["timer"] == 16 and not p["speed"]), None)
    restart = contact.point(jump, samples[jump]) if jump else None
    return dict(launch=contact.point(first - 1, samples[first - 1]), launched=launched, **tops,
                rehop=restart, first_reset=first_reset, best_safe=max(safe, key=lambda p: p["x16"], default=None),
                source_mouth=source, terminal=contact.point(END, samples[END]))


def rehop(data, results, plans, pinned):
    seeds = {}
    for name, row in results.items():
        if row["tall"]:
            seeds.setdefault(row["tall"]["frame"], name)
    cases, jumps = [], {}
    for frame, name in sorted(seeds.items())[:2]:
        for jump, hold in product(range(frame + 1, frame + 4), (*range(1, 9), 12)):
            ram = data[name][jump - 1]
            if not support(jump - 1, ram, pinned, 64, 1236, 1277) or ram[0x6FC] & 128:
                continue
            label = f"{name}-rehop-{jump}-a{hold}"
            jumps[label] = (name, jump)
            cases.append((label, carry.route(BRANCH, END, (*plans[name], (jump, hold)))))
    if not cases:
        return {}, {}, dict(receipt=None)
    assert len(cases) <= 54
    windows = ((BRANCH, BRANCH), (7083, 7091), (7108, END))
    follow, receipt = batch("rehop", END, cases, windows, pinned, 14000)
    for label, (name, jump) in jumps.items():
        assert all(follow[label][f] == ram for f, ram in data[name].items() if f < jump)
    return follow, {label: inspect(samples, pinned, plans[jumps[label][0]][1][0], jumps[label][1])
                    for label, samples in follow.items()}, dict(receipt=receipt, seeds=seeds)


def terminal_bounds(pinned):
    # Retain the same relaxed terminal recovery used in E450. Zero speed
    # cannot itself win a fresh standing pipe-foot check on the final update
    # by an east correction, which happens after that check.
    cap = lambda frame: carry.x16(pinned[BRANCH]) + (frame - BRANCH) * CAP
    west = {f: cap(f) - PIXEL + contact.foot_reach(0, END - f) for f in range(BRANCH + 1, END)}
    earliest = min(f for f, x in west.items() if x >= contact.MOUTH)
    east_cost = sum(CAP - raw for raw in (*range(24, 9, -2), 0)) - PIXEL
    east = max(cap(f) - east_cost + contact.foot_reach(0, END - f)
               for f in range(BRANCH + 1, END))
    terrain = recovery.terrain(pinned[7152])
    columns = recovery.COLUMNS
    assert all(recovery.terrain(pinned[f]) == terrain for f in range(7148, END + 1))
    assert list(columns) == [1312, 1328, 1344, 1360]
    for y in (160, 176, 192):
        assert all(not terrain[x, y] for x in (1312, 1328))
        assert all(terrain[x, y] for x in (1344, 1360))
    assert all(not terrain[x, y] for x, y in product(columns, range(48, 160, 16)))
    max_rising_pre = max(x for x in range(1320, 1349)
                         if not terrain[(x + 2) & ~15, 160] and terrain[(x + 13) & ~15, 160])
    max_rising_stop = (max_rising_pre + 1) * PIXEL - 1 - PIXEL
    next_left_probe_x = 1344 - 2
    best_first_step = 2
    needs_first_east = (max_rising_stop + best_first_step + contact.foot_reach(2, END - earliest - 1)
                        < contact.MOUTH)
    assert needs_first_east and max_rising_stop + best_first_step < next_left_probe_x * PIXEL
    # An east correction in this pose on 7153 therefore requires a
    # descending deep foot. Even granting instant grounded Y144 on
    # that frame, measure the earliest descending sample of a new jump.
    descending = {}
    for speed in (0, 16, 25):
        ages = []
        for hold in range(1, 41):
            current = 144, *recovery.gravity.leap(speed)[1:]
            for age in range(1, 45):
                current = recovery.gravity.fall(current, age <= hold)
                if current[1] >= 0:
                    ages.append(age)
                    break
        descending[speed] = min(ages)
    assert earliest + 1 + min(descending.values()) > END
    return dict(cap_at_source_x16=cap(END), first_east_best_x16=east,
                first_west_earliest=earliest, first_west_prior_x16=west[earliest - 1],
                first_west_eligible_x16=west[earliest], maximum_rising_side_pre_x=max_rising_pre,
                maximum_rising_post_x16=max_rising_stop,
                total_with_rising_stop_on_earliest_x16=max_rising_stop + contact.foot_reach(0, END - earliest),
                total_with_later_rising_stop_x16=max_rising_stop + contact.foot_reach(0, END - earliest - 1),
                next_left_side_threshold=next_left_probe_x,
                earliest_descending_rehop_age=descending)


def pin_witness(batch_name, label, rows):
    original = OUT / batch_name / "candidates" / f"{label}.fm2"
    manifest = carry.load(OUT / batch_name / "run.json")
    assert carry.digest(original) == manifest["candidate_sha256"][original.name]
    _, _, _, prior = carry.fm2.read_movie(MOVIE)
    _, _, _, candidate = carry.fm2.read_movie(original)
    assert len(prior) == len(candidate)
    assert all(a[::2] == b[::2] for a, b in zip(prior, candidate, strict=True))
    assert all(a == b for f, (a, b) in enumerate(zip(prior, candidate, strict=True), 1)
               if f <= BRANCH or f > END)
    local = OUT / "witness.fm2"
    shutil.copyfile(original, local)
    verify = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
    for platform in ("minimal", "offscreen"):
        folder = OUT / f"fceux-direct-{platform}"
        receipt = folder / "validation.json"
        if not folder.exists():
            subprocess.run([sys.executable, "-B", str(verify), "--movie", str(local), "--out", str(folder),
                            "--start", str(BRANCH), "--end", str(END)], cwd=ROOT,
                           env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"),
                           stdout=sys.stderr, check=False)
        if receipt.exists() and carry.load(receipt)["status"] == "complete":
            pinned, sha = carry.pin_samples(local, folder)
            assert all(pinned[f] == ram for f, ram in rows.items())
            file = HERE / "candidates/direct-near-to-tall.fm2"
            file.parent.mkdir(exist_ok=True)
            shutil.copyfile(local, file)
            return dict(label=label, movie=file.relative_to(HERE).as_posix(),
                        movie_sha256=carry.digest(file), trace_sha256=sha, matching_samples=len(rows))
    raise RuntimeError("The witness did not complete a pinned FCEUX replay")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pinned, proof = controls()
    origins, near_report = near(pinned)
    data, results, plans, tall_report = tall(pinned, origins)
    follows, rehop_results, rehop_report = rehop(data, results, plans, pinned)
    all_results = results | rehop_results
    counts = {name: {key: dict(Counter(row[key]["frame"] for row in group.values() if row[key]))
                     for key in ("tall", "brick", "source", "first_reset")}
              for name, group in (("direct", results), ("rehop", rehop_results))}
    leaders = [name for name, row in all_results.items() if row["tall"]]
    best = min(leaders, key=lambda name: (all_results[name]["tall"]["frame"],
                                          -(all_results[name]["source"] or {"frame": 0})["frame"], name),
               default=None)
    witness = pin_witness("rehop" if best in follows else "direct", best, (data | follows)[best]) if best else None
    near_max = max((row["best_safe"]["x16"] for row in all_results.values() if row["best_safe"]), default=None)
    actual = {name: row for name, row in all_results.items() if row["source_mouth"]}
    report = dict(pinned_control=proof, near=near_report, direct=tall_report, rehop=rehop_report, counts=counts,
                  best_safe_x16=near_max, tested_source_mouths=actual, witness=witness,
                  witness_observations=all_results.get(best), bounds=terminal_bounds(pinned))
    (OUT / "all-results.json").write_text(json.dumps(all_results, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
