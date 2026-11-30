#!/usr/bin/env python3
"""Rank local original NES Super Mario Bros. 4-2 floor input before the lift."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E453"
E441 = HERE.parent / "E441-four-two-west-lift-contact"
E108 = HERE.parent / "E108-eight-four-final-acceleration-bound"
SOURCE = E441 / "candidates/lift-fast-shore.fm2"
ANCHOR, FLOOR_END, BRIDGE, SHORE, LAST = 6963, 6969, 6982, 7044, 7056
MODEL_LIMIT, NATIVE_LIMIT, MAX_CASES = 600_000, 11_000, 36
PREP = tuple(lr | b for b in (0, 64) for lr in range(4))


def load_module(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


lift = load_module("e453_lift", E441 / "lift_contacts.py")
model = load_module("e453_movement", E108 / "model.py")
stairs = lift.stairs
lift.OUT = OUT
lift.LAST = LAST


def measurement(ram):
    sample = {name: ram[address] for name, address in model.FIELDS.items()}
    return model.position(sample), model.key_for(sample)


def move(current, pad, grounded):
    x16, motion = current
    next_motion = model.step(motion, *model.input_class(pad, grounded, grounded))
    return x16 + next_motion[0], next_motion


def controls(movie):
    e130_movie = lift.E130 / "candidates/earlier-thin-strip.fm2"
    e130_trace = lift.ARCHIVE / "fceux-earlier-thin-strip-001"
    e441_trace = OUT.parent / "E441/fceux-earlier-thin-strip-a6-on-6970-left-prep"
    floor, floor_sha = stairs.pinned(e130_trace, e130_movie, ANCHOR, 6968)
    fast, fast_sha = stairs.pinned(e441_trace, SOURCE, 6968, LAST)
    assert floor[6968] == fast[6968]
    observed = floor | fast
    initial = measurement(observed[ANCHOR])
    assert initial == (14028, (24, 140, 24, 3, 1, True, 0))
    assert observed[ANCHOR][0x785] == 1
    state = initial
    for frame in range(ANCHOR + 1, BRIDGE + 1):
        ram = observed[frame]
        assert ram[0x490] == 255 and not ram[0x785]
        pad = lift.decode(movie[frame - 1])
        assert ram[0x6FC] == pad
        assert (ram[0x1D] == 0) == (frame <= FLOOR_END)
        state = move(state, pad, frame <= FLOOR_END)
        assert state == measurement(ram), (frame, state, measurement(ram))
    assert state[0] == 14684 and measurement(observed[SHORE])[0] == 17164
    return observed, dict(e130_trace_sha256=floor_sha, e441_trace_sha256=fast_sha,
                          e441_movie_sha256=lift.helper.digest(SOURCE), model_checks=BRIDGE - ANCHOR)


def changed_rows(pads, stock):
    return sum(a != b for a, b in zip(pads, stock, strict=True))


def project(initial, movie):
    stock = tuple(lift.decode(movie[f - 1]) for f in range(ANCHOR + 1, FLOOR_END + 1))
    frontier = {initial: ()}
    counts, updates = [], 0
    for date in range(FLOOR_END - ANCHOR):
        next_frontier = {}
        for state, inputs in frontier.items():
            for pad in PREP:
                result = move(state, pad, True)
                path = (*inputs, pad)
                key = (changed_rows(path, stock[:date + 1]), path)
                if result not in next_frontier or key < next_frontier[result]:
                    next_frontier[result] = key
        updates += len(frontier) * len(PREP)
        frontier = {state: path for state, (_, path) in next_frontier.items()}
        counts.append(len(frontier))

    candidates = []
    for launch, pads in frontier.items():
        current = launch
        for frame in range(FLOOR_END + 1, BRIDGE + 1):
            current = move(current, lift.decode(movie[frame - 1]), False)
            updates += 1
        speed = launch[1][2]
        jump_class = sum(speed >= threshold for threshold in (9, 16, 25, 28))
        candidates.append(dict(pads=pads, launch=launch, bridge=current,
                               jump_class=jump_class, edit_count=changed_rows(pads, stock)))
    assert updates <= MODEL_LIMIT
    candidates.sort(key=lambda row: (-row["bridge"][0], row["edit_count"], row["pads"]))
    return candidates, dict(input_words=len(PREP) ** len(stock), movement_updates=updates,
                            frontier_sizes=counts)


def choose(candidates, benchmark):
    changed = [row for row in candidates if row["edit_count"]]
    chosen = [row for row in changed if row["bridge"][0] >= benchmark][:MAX_CASES - 4]
    for jump_class in (4, 3, 2):
        best = next((row for row in changed if row["jump_class"] == jump_class), None)
        if best and best not in chosen:
            chosen.append(best)
    tie = next((row for row in changed if row["bridge"][0] == benchmark), None)
    if tie and tie not in chosen:
        chosen.append(tie)
    chosen.extend(row for row in changed[:MAX_CASES] if row not in chosen)
    return {"floor-" + "-".join(f"{pad:02x}" for pad in row["pads"]): row for row in chosen[:MAX_CASES]}


def check_fm2(candidate, case):
    dates = set()
    frame = 0
    for prior, now in zip(SOURCE.read_text().splitlines(), candidate.read_text().splitlines(), strict=True):
        if not prior.startswith("|"):
            assert now == prior
            continue
        frame += 1
        previous, current = prior.split("|"), now.split("|")
        assert previous[:2] == current[:2] and previous[3:] == current[3:]
        if previous[2] != current[2]:
            assert ANCHOR < frame <= FLOOR_END
            assert lift.decode(current[2]) == case["pads"][frame - ANCHOR - 1]
            dates.add(frame)
    assert len(dates) == case["edit_count"]
    return sorted(dates)


def summarize(rows, projected=None, movie=None):
    result = lift.summarize(rows)
    result["bridge"] = lift.observe(BRIDGE, rows[BRIDGE])
    result["shore_checkpoint"] = lift.observe(SHORE, rows[SHORE])
    if projected:
        current = measurement(rows[ANCHOR])
        differences = []
        for frame in range(ANCHOR + 1, BRIDGE + 1):
            grounded = frame <= FLOOR_END
            pad = projected["pads"][frame - ANCHOR - 1] if grounded else lift.decode(movie[frame - 1])
            current = move(current, pad, grounded)
            if current != measurement(rows[frame]):
                differences.append(frame)
        result["movement_differences"] = differences
        result["launch_matches_model"] = measurement(rows[FLOOR_END]) == projected["launch"]
        result["bridge_matches_model"] = measurement(rows[BRIDGE]) == projected["bridge"]
        assert result["launch_matches_model"]
    return result


def pin(label, name, case, rows):
    movie = lift.movie_for(label, name)
    dates = check_fm2(movie, case)
    folder = OUT / ("fceux-" + name)
    if not folder.exists():
        subprocess.run([sys.executable, "-B", str(lift.helper.VERIFY), "--movie", str(movie), "--out", str(folder),
                        "--start", str(ANCHOR), "--end", str(LAST)], cwd=ROOT, check=True, stdout=sys.stderr,
                       env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"))
    pinned, sha = stairs.pinned(folder, movie, ANCHOR, LAST)
    assert rows == pinned
    target = HERE / "candidates/earlier-fast-shore.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, target)
    return dict(name=name, changed_dates=dates, matching_samples=len(rows), trace_sha256=sha,
                movie=target.relative_to(HERE).as_posix(), movie_sha256=lift.helper.digest(movie))


def run(pin_gain):
    OUT.mkdir(parents=True, exist_ok=True)
    movie = stairs.movie_pads(SOURCE)
    baseline, sources = controls(movie)
    ranked, bounds = project(measurement(baseline[ANCHOR]), movie)
    benchmark = measurement(baseline[BRIDGE])[0]
    selected = choose(ranked, benchmark)
    trials = [stairs.edited_trial(name, dict(zip(range(ANCHOR + 1, FLOOR_END + 1), row["pads"], strict=True)), movie)
              for name, row in selected.items()]
    assert ANCHOR + (len(trials) + 2) * (LAST - ANCHOR) <= NATIVE_LIMIT
    label = "fixed-jump"
    native, receipt = lift.replay(label, SOURCE, ANCHOR, trials, baseline)
    control = summarize(native.pop("baseline"))
    score = {}
    for name, rows in native.items():
        case = selected[name]
        check_fm2(lift.movie_for(label, name), case)
        score[name] = summarize(rows, case, movie)

    live = [name for name, row in score.items() if row["first_shore"] and row["end"]["live"]
            and row["end"]["raw"] == 40 and row["end"]["gap"] >= 131]
    best = max(live, key=lambda name: (score[name]["end"]["gap"], score[name]["shore_checkpoint"]["x16"],
                                      score[name]["bridge"]["x16"]), default=None)
    gain = best and (score[best]["shore_checkpoint"]["x16"] > control["shore_checkpoint"]["x16"]
                     or (score[best]["end"]["gap"] >= 132 and score[best]["shore_checkpoint"]["x16"] >= 17066))
    proof = pin(label, best, selected[best], native[best]) if gain and pin_gain else None
    by_class = {str(k): next(row for row in ranked if row["jump_class"] == k)
                for k in sorted({row["jump_class"] for row in ranked})}
    lift.helper.report(OUT / "all-results.json", {name: dict(prediction=selected[name], observed=row)
                                                  for name, row in score.items()})
    ties = sum(score[name]["shore_checkpoint"]["x16"] == control["shore_checkpoint"]["x16"] for name in live)
    checked_updates = sum(BRIDGE - ANCHOR - len(row["movement_differences"]) for row in score.values())
    return dict(sources=sources, projection=dict(bounds, leaders_by_jump_class=by_class, best=ranked[0],
                                                above_control=sum(row["bridge"][0] > benchmark for row in ranked),
                                                equal_control=sum(row["bridge"][0] == benchmark for row in ranked)),
                native=dict(receipt, checked_cases=len(trials), live_shore_cases=len(live),
                            matched_bridge=sum(row["bridge_matches_model"] for row in score.values()),
                            matched_movement_updates=checked_updates, shore_ties=ties),
                control={key: control[key] for key in ("bridge", "first_shore", "shore_checkpoint", "end", "top_range")},
                best_shore=dict(name=best, prediction=selected[best], observed=score[best]) if best else None,
                useful_gain=bool(gain), pinned=proof)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pin", action="store_true", help="verify a useful gain in original-start FCEUX")
    print(json.dumps(run(parser.parse_args().pin), indent=2))
