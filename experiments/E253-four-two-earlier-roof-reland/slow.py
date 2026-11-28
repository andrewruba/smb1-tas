#!/usr/bin/env python3
"""Compare slower stock NES 4-2 roof run-offs from the archived E253 scouts."""

import argparse
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import NamedTuple

import reland


CORNER = reland.ROOT / "experiments/E145-four-two-roof-corner-contact/corner.py"
SCREEN = reland.ROOT / "experiments/E131-four-two-interleaved-roof-turn/screen.py"
MODEL_PINS = {
    CORNER: "9c2ef8be696786fd65d8e39f6064766803241af195b852e213f738bfaf49ca81",
    SCREEN: "3afa5a0499fb011dfd886c9bffb18818e8108342b503ff45e721cc05c7fadcbe",
}
SCOPE = "82c1295e32eed1769b85153f5954ba8d870a626d"
MASKS = tuple(product(range(4), repeat=3))
RIGHT_PIPE = range(916 * 16, 957 * 16)
CANDIDATE = reland.HERE / "candidates/slow-support.fm2"
REPLAY = reland.OUT / "fceux-slow-support-001"
FCEUX_DRIVER = reland.ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"

sys.path.insert(0, str(CORNER.parent))
import corner  # noqa: E402


class Support(NamedTuple):
    bound: int
    frame: int
    x: int
    raw_speed: int
    force: int
    y_fraction: int
    masks: tuple

    def outcome(self):
        return self.frame, self.x, self.raw_speed

    def report(self):
        return dict(frame=self.frame, x=self.x / 16, raw_speed=self.raw_speed,
                    force=self.force, y_fraction=self.y_fraction,
                    relaxed_deadline_x=self.bound / 16,
                    masks=[reland.roof.mask(64 | mask) for mask in self.masks])


def archived_roots(rows):
    unique = {}
    for row in rows:
        if row["milestone_id"] != "lip" or row["episode_id"] == "baseline":
            continue
        frame, x, motion, ram = reland.pose(row)
        if frame <= 7632 and 954 * 16 <= x < reland.roof.EDGE:
            key = frame, x, motion, ram[0x416], ram[0x490], ram[0x0D], ram[0x70A]
            unique.setdefault(key, row)
    return list(unique.values())


def forecast(row, inputs, terrain):
    start, _, _, ram = reland.pose(row)
    current = corner.pose(ram)
    gravity = ram[0x70A]
    advances = 0
    for frame in range(start + 1, reland.END + 1):
        index = frame - start - 1
        direction = inputs[index] if index < len(inputs) else 2
        advances += 1
        if current[2] == 0:
            x, motion, _, y, speed, force, fraction, bits = current
            assert y == 32 and speed == force == 0
            motion = reland.roof.advance(motion, reland.roof.input_class(64 | direction, True, True))
            x += motion[0]
            current = x, motion, 2 if x >= reland.roof.EDGE else 0, y, speed, force, fraction, bits
        else:
            current = corner.step(current, direction, terrain, gravity)
            if current is None:
                break
            x, motion, state, y, _, _, fraction, _ = current
            if state == 0 and y == 128 and x in RIGHT_PIPE:
                bound = reland.roof.optimistic_x(frame, x, motion[0])
                return Support(bound, frame, x, motion[0], motion[1], fraction, inputs), advances
            if state == 0 and y != 32:
                break
    return None, advances


def trial_name(masks):
    return "turn-" + "".join(map(str, masks))


def check_batch(name, root, expected, movie, config):
    run, rows = reland.episode_rows(name, root["ram_hex"])
    assert run["config"] == config
    assert run["movie"] == str(movie)
    actual = {row["episode_id"]: row for row in rows if row["milestone_id"] == "support"}
    trials = {case["id"] for case in config["trials"]}
    assert len(trials) == len(MASKS) - 1 and "turn-222" not in trials
    assert run["distinct_movie_count"] == len(MASKS)
    for masks in MASKS:
        name_for_masks = trial_name(masks)
        trial = name_for_masks if name_for_masks in trials else "baseline"
        observed = actual.get(trial)
        predicted = expected.get(masks)
        assert (observed is None) == (predicted is None), (name, trial, predicted)
        if predicted:
            frame, x, motion, ram = reland.pose(observed)
            assert (frame, x, motion[0], motion[1], ram[0x416]) == (
                *predicted.outcome(), predicted.force, predicted.y_fraction), (name, trial)
    west_misses = sum(row["milestone_id"] == "west-miss" and row["episode_id"] != "baseline"
                      for row in rows)
    return run, actual, west_misses


def choose_roots(ranked):
    selected, outcomes, landing_frames = [], set(), set()
    for limit, diversify_frames in ((3, False), (6, True), (6, False)):
        for predicted, _, row in ranked:
            landing = int(row["frame"])
            if predicted.outcome() in outcomes or (diversify_frames and landing in landing_frames):
                continue
            selected.append((row, predicted))
            outcomes.add(predicted.outcome())
            landing_frames.add(landing)
            if len(selected) == limit:
                break
        if len(selected) == 6:
            break
    return selected


def plan():
    for path, digest in MODEL_PINS.items():
        assert reland.roof.digest(path) == digest
    trace = reland.parent()
    scout, rows = reland.episode_rows("scout", trace[reland.BRANCH])
    original_roots = reland.select_roots(rows)
    roots = archived_roots(rows)
    clean, terrain, control_hash = reland.roof.control()
    model_checks = corner.validate(terrain, clean)
    forecasts, advances = {}, 0
    for row in roots:
        support_by_mask = {}
        for masks in MASKS:
            landing, steps = forecast(row, masks, terrain)
            advances += steps
            if landing is not None:
                support_by_mask[masks] = landing
        forecasts[row["episode_id"]] = support_by_mask

    compared_supports = 0
    for number, row in enumerate(original_roots, 1):
        movie, config = reland.continuation(row)
        _, observed, _ = check_batch(f"reland-{number:02d}", row, forecasts[row["episode_id"]], movie, config)
        compared_supports += len(observed)

    excluded = {row["episode_id"] for row in original_roots}
    slower = [row for row in roots if row["episode_id"] not in excluded and 0 < reland.pose(row)[2][0] <= 24]
    slower_supports = [forecasts[row["episode_id"]] for row in slower]
    ranked = sorted((min(options.values()), row["episode_id"], row)
                    for row, options in zip(slower, slower_supports) if options)
    selected = choose_roots(ranked)
    all_supports = [support for versions in forecasts.values() for support in versions.values()]
    report = dict(
        definition_commit=SCOPE,
        scout_milestones_sha256=scout["outputs_sha256"]["milestones.csv"],
        model_sha256={str(path.relative_to(reland.ROOT)): digest for path, digest in MODEL_PINS.items()},
        model_checks={"roof_control_trace_sha256": control_hash, **model_checks,
                      "previous_native_batches": len(original_roots),
                      "previous_native_masks": len(original_roots) * len(MASKS),
                      "previous_matched_supports": compared_supports},
        arithmetic=dict(
            distinct_lip_roots=len(roots), mask_schedules=len(roots) * len(MASKS),
            advances=advances, roots_with_support=sum(bool(choices) for choices in forecasts.values()),
            mask_schedules_with_support=len(all_supports),
            distinct_support_outcomes=len({support.outcome() for support in all_supports}),
            qualifying_schedules=sum(support.bound <= reland.roof.MOUTH for support in all_supports),
            slower_roots=len(slower), slower_roots_with_support=len(ranked),
            slower_distinct_support_outcomes=len({
                support.outcome() for choices in slower_supports for support in choices.values()})),
        selected_roots=[{"batch": f"slow-{number:02d}", "root": reland.describe(row),
                         "best_prediction": prediction.report()}
                        for number, (row, prediction) in enumerate(selected, 1)],
    )
    return report, selected, forecasts


def observe(report, roots, forecasts):
    scout = reland.read_json(reland.OUT / "scout-001/run.json")
    batches, supports = [], []
    for entry, (row, _) in zip(report["selected_roots"], roots):
        name = entry["batch"]
        movie, config = reland.continuation(row)
        assert reland.roof.digest(movie) == scout["candidate_sha256"][movie.name]
        run, observed, west = check_batch(name, row, forecasts[row["episode_id"]], movie, config)
        changed = [hit for trial, hit in observed.items() if trial != "baseline"]
        batches.append(dict(batch=name, changed_histories=len(config["trials"]),
                            restored_controls=run["counters"]["control_replays"],
                            support_histories=len(changed), west_misses=west,
                            milestones_sha256=run["outputs_sha256"]["milestones.csv"]))
        supports.extend((name, hit) for hit in changed)
    amount = sum(batch["changed_histories"] for batch in batches)
    assert amount <= 384 and supports
    report["native"] = dict(
        changed_histories=amount, batches=batches, support_histories=len(supports),
        qualifying_histories=sum(
            reland.describe(hit)["relaxed_deadline_x"] * 16 <= reland.roof.MOUTH
            for _, hit in supports), west_misses=sum(batch["west_misses"] for batch in batches))
    name, hit = min(supports, key=lambda item: (
        reland.describe(item[1])["relaxed_deadline_x"], item[0], item[1]["episode_id"]))
    report["best_support"] = {"batch": name, **reland.describe(hit)}
    trial = hit["episode_id"]
    folder = reland.OUT / f"{name}-001"
    movie = folder / "candidates" / f"{trial}.fm2"
    assert reland.roof.digest(movie) == reland.read_json(folder / "run.json")["candidate_sha256"][movie.name]
    return movie, folder, trial


def replay_evidence(folder, trial):
    validation = reland.read_json(REPLAY / "validation.json")
    pins = reland.read_json(reland.ROOT / "toolchain.json")
    movie_hash = reland.roof.digest(CANDIDATE)
    assert validation["status"] == "complete"
    assert validation["start_frame"] <= reland.BRANCH and validation["end_frame"] == reland.END
    assert validation["hashes"]["movie"] == movie_hash
    assert validation["hashes"]["rom"] == pins["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == pins["fceux"]["binary_sha256"]
    trace = REPLAY / "trace.csv"
    assert validation["trace_sha256"] == reland.roof.digest(trace)
    samples = {int(row["frame"]): row["ram_hex"] for row in reland.read_csv(trace)}
    checked = {}
    for filename in ("trace.csv", "milestones.csv"):
        for row in reland.read_csv(folder / filename):
            if row["episode_id"] == trial:
                frame = int(row["frame"])
                assert row["ram_hex"] == samples[frame], (trial, frame)
                checked[row.get("milestone_id", "root")] = frame
    assert {"root", "support", "end"} <= checked.keys()
    return dict(movie_sha256=movie_hash, trace_sha256=validation["trace_sha256"],
                matched_full_ram=checked)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run", "select", "verify", "report"))
    action = parser.parse_args().action
    report, roots, forecasts = plan()
    if action in ("check", "run"):
        for entry, (row, _) in zip(report["selected_roots"], roots):
            movie, config = reland.continuation(row)
            reland.run_batch(entry["batch"], movie, config, check=action == "check")
    else:
        movie, folder, trial = observe(report, roots, forecasts)
        if action == "select":
            shutil.copyfile(movie, CANDIDATE)
        assert reland.roof.digest(movie) == reland.roof.digest(CANDIDATE)
        if action == "verify":
            env = dict(os.environ)
            env.setdefault("QT_QPA_PLATFORM", "offscreen")
            env.setdefault("SDL_VIDEODRIVER", "dummy")
            subprocess.run([sys.executable, "-B", str(FCEUX_DRIVER), "--movie", str(CANDIDATE),
                            "--out", str(REPLAY), "--start", str(reland.BRANCH),
                            "--end", str(reland.END)], cwd=reland.ROOT, env=env, check=True)
        if action in ("verify", "report"):
            report["pinned_fceux"] = replay_evidence(folder, trial)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
