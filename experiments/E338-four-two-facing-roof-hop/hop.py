#!/usr/bin/env python3
"""Compare two grounded facing preparations before fresh 4-2 roof jumps."""

import argparse
from collections import defaultdict
from itertools import product
import json
from pathlib import Path
import shutil
import sys
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E338"
sys.path.insert(0, str(ROOT / "experiments/E313-four-two-postlock-falling-jump"))
import descent


stairs, roof, wall = descent.stairs, descent.roof, descent.wall
BRANCH, END = 7596, 7668
RIGHT, LEFT, BOTH, COAST, A = 65, 66, 67, 64, 128
HISTORY_LIMIT, ADVANCE_LIMIT = 42_000, 3_000_000
STEERING = tuple(product(range(4), repeat=3))
SOURCE = (
    ((LEFT, launch, hold) for launch, hold in product(range(7598, 7607), range(1, 11))),
    ((LEFT, launch, hold) for launch, hold in product(range(7607, 7618), range(4, 11))),
    ((BOTH, launch, hold) for launch, hold in product(range(7615, 7629), range(1, 9))),
)


class Trial(NamedTuple):
    preparation: int
    launch: int
    hold: int
    glide: int
    brake: int
    window: int = 0
    steering: tuple = ()

    @property
    def label(self):
        result = f"f{self.preparation & 3}-j{self.launch}-{self.hold}-g{self.glide & 3}-l{self.brake}"
        if self.steering:
            result += f"-w{self.window}-" + "".join(map(str, self.steering))
        return result

    def pads(self):
        result = bytearray([RIGHT] * (END - BRANCH))
        result[self.launch - BRANCH - 2] = self.preparation
        for frame in range(self.launch, END + 1):
            direction = self.glide if frame < self.brake else LEFT
            result[frame - BRANCH - 1] = direction | (A if frame < self.launch + self.hold else 0)
        for frame, choice in enumerate(self.steering, self.window):
            result[frame - BRANCH - 1] = (result[frame - BRANCH - 1] & A) | COAST | choice
        return bytes(result)


class Screen:
    def __init__(self, root):
        self.root = root
        self.rows = defaultdict(dict)
        self.seen = set()
        self.advances = 0
        self.interrupted = None

    def simulate(self, trial, prefix=()):
        pads = trial.pads()
        if pads in self.seen:
            return None
        self.seen.add(pads)
        if len(self.seen) > HISTORY_LIMIT or self.advances + len(pads) - len(prefix) > ADVANCE_LIMIT:
            self.interrupted = trial._asdict()
            return None
        suffix = descent.poses(prefix[-1] if prefix else self.root, pads[len(prefix):])
        self.advances += len(suffix)
        samples = list(prefix) + suffix
        # These schedules stay inside the range unaffected by a screen clamp.
        assert all(775 * 16 <= p.x < 1007 * 16 for p in samples), trial
        return samples

    def measure(self, trial, samples):
        init = samples[trial.launch - BRANCH - 1]
        assert init.state == 1 and init.motion[3] == (trial.preparation & 3)
        expected_fall = 144 if trial.preparation == LEFT else 96
        assert init.fall == expected_fall
        lip = reland = support = bypass = None
        window = None
        for frame, pose in enumerate(samples, BRANCH + 1):
            if frame <= trial.launch:
                continue
            if reland is None and pose.y == 32 and pose.state == 0:
                reland = frame, pose
            if pose.state and pose.vy >= 0:
                if window is None and pose.y >= 37:
                    window = frame - 1
                if 32 <= pose.y <= 44:
                    new = frame, pose
                    if lip is None or lip_key(new) < lip_key(lip):
                        lip = new
            if support is None and pose.y == 128 and pose.state == 0:
                support = frame, pose
            if bypass is None and support is None and pose.y > 132 and pose.state == 2:
                bypass = frame, pose
        for group, observation in (("lip", lip), ("reland", reland), ("support", support), ("bypass", bypass)):
            if observation is not None:
                self.rows[(trial.preparation, group)].setdefault(observation, trial)
        return trial, samples, window, lip, support, bypass


def lip_key(obs):
    frame, pose = obs
    return abs(pose.x - 957 * 16), frame, pose.motion[0]


def return_key(obs):
    frame, pose = obs
    return descent.endpoint(frame, pose), frame, pose.x


def scout(start):
    comparison = Screen(start)
    variants = {}
    rejected_launch_sets = []
    for family in SOURCE:
        for preparation, launch, hold in family:
            prelaunch = descent.poses(start, bytes([RIGHT] * (launch - BRANCH - 2) + [preparation]))[-1]
            if prelaunch.state != 0:
                rejected_launch_sets.append((preparation & 3, launch, hold))
                continue
            histories = []
            for brake, glide in product(range(launch, min(launch + 26, 7633) + 1), (RIGHT, COAST)):
                trial = Trial(preparation, launch, hold, glide, brake)
                samples = comparison.simulate(trial)
                if comparison.interrupted:
                    break
                if samples is not None:
                    histories.append(comparison.measure(trial, samples))
            candidates = [entry for entry in histories if entry[2] is not None and entry[2] <= END - 2]
            lips = [(lip_key(entry[3]), index) for index, entry in enumerate(candidates) if entry[3]]
            returns = [(return_key(pose), index) for index, entry in enumerate(candidates)
                       for pose in entry[4:] if pose]
            leaders = {min(group)[1] for group in (lips, returns) if group}
            for index in sorted(leaders):
                trial, samples, window, *_ = candidates[index]
                variants[trial] = window, samples[:window - BRANCH - 1]
            if comparison.interrupted:
                break
        if comparison.interrupted:
            break
    base_count, base_advances = len(comparison.seen), comparison.advances
    if comparison.interrupted is None:
        for trial, (window, prefix) in variants.items():
            for choice in STEERING:
                fork = trial._replace(window=window, steering=choice)
                samples = comparison.simulate(fork, prefix)
                if comparison.interrupted:
                    break
                if samples is not None:
                    comparison.measure(fork, samples)
            if comparison.interrupted:
                break

    groups = {}
    for (preparation, group), rows in sorted(comparison.rows.items()):
        ranking = return_key if group in ("support", "bypass") else lip_key if group == "lip" else (
            lambda obs: (obs[0], -obs[1].x, -obs[1].motion[0]))
        observed = sorted(rows.items(), key=lambda item: (ranking(item[0]), item[1]))
        groups[f"{preparation & 3}-{group}"] = dict(
            distinct=len(observed),
            best=dict(id=observed[0][1].label, trial=observed[0][1]._asdict(),
                      **descent.describe(*observed[0][0])),
            qualifying=sum(ranking(obs)[0] <= roof.MOUTH for obs, _ in observed)
            if group in ("support", "bypass") else None,
        )
    return dict(base_histories=base_count, base_advances=base_advances,
                variant_prefixes=len(variants), variant_histories=len(comparison.seen) - base_count,
                variant_advances=comparison.advances - base_advances, interrupted=comparison.interrupted,
                rejected_launch_sets=rejected_launch_sets, groups=groups)


def selected(data):
    histories = {}
    for group in data["groups"].values():
        item = group["best"]
        params = item["trial"] | {"steering": tuple(item["trial"]["steering"])}
        histories.setdefault(item["id"], Trial(**params))
    assert 0 < len(histories) <= 8
    return histories


def native(data, root, branch_ram):
    original = stairs.movie_pads(roof.MOVIE)
    histories = selected(data)
    trials = [stairs.edited_trial(name, dict(enumerate(trial.pads(), BRANCH + 1)), original)
              for name, trial in histories.items()]
    stairs.OUT = OUT
    actual = stairs.run_native("leaders", roof.MOVIE, BRANCH, END, trials, 9_000)
    for name, trial in histories.items():
        assert actual[name][BRANCH] == branch_ram
        for frame, pose in enumerate(descent.poses(root, trial.pads()), BRANCH + 1):
            got = actual[name][frame]
            assert descent.warp_locked(got) and pose == stairs.pose(got), (name, frame, pose, stairs.pose(got))
    return actual


def best_support(data):
    return min((group["best"] for key, group in data["groups"].items() if key.endswith("-support")),
               key=lambda item: (item["optimistic_x_on_7710"], item["frame"], item["x"]))


def pinned(data, actual):
    item = best_support(data)
    name = item["id"]
    movie = HERE / "candidates/best-support.fm2"
    raw_movie = OUT / "leaders-001/candidates" / f"{name}.fm2"
    assert roof.digest(movie) == roof.digest(raw_movie)
    rows, digest = stairs.pinned(OUT / "fceux-best-support-001", movie, BRANCH, END)
    assert rows == actual[name]
    return dict(id=name, matched_ram_samples=len(rows), trace_sha256=digest, movie_sha256=roof.digest(movie))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "screen", "native", "report"))
    command = parser.parse_args().action
    root, branch_ram, provenance = descent.source()
    target = OUT / "screen.json"
    if command == "check":
        print(json.dumps(provenance, indent=2))
        return
    if command == "screen":
        OUT.mkdir(parents=True, exist_ok=True)
        result = provenance | scout(root)
        target.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
        return

    data = stairs.read_json(target)
    assert all(data[key] == value for key, value in provenance.items())
    actual = native(data, root, branch_ram)
    if command == "native":
        item = best_support(data)
        movie = HERE / "candidates/best-support.fm2"
        movie.parent.mkdir(exist_ok=True)
        shutil.copyfile(OUT / "leaders-001/candidates" / f"{item['id']}.fm2", movie)
        print(f"{len(actual)} histories match {(END - BRANCH) * len(actual)} native movement updates")
        return

    run = stairs.read_json(OUT / "leaders-001/run.json")
    data |= dict(parent_movement_updates=descent.END - BRANCH,
                 native=dict(histories=len(actual), movement_updates=(END - BRANCH) * len(actual),
                             counters=run["counters"], trace_sha256=run["outputs_sha256"]["trace.csv"]),
                 pinned=pinned(data, actual))
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
