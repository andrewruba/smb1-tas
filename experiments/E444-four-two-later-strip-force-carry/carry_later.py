#!/usr/bin/env python3
"""Compose controller-backed force phases with the later second-strip contacts."""

import argparse
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
OUT = EXPERIMENTS.parent / "local/experiments/E444"
sys.path.insert(0, str(EXPERIMENTS / "E438-four-two-second-strip-force-carry"))
import carry_phases as phases


exact, coast = phases.exact, phases.coast
LAUNCHES = (6925, 6926)
FIRST = (0, 36, 68, 100, 132, 160, 164, 228)
ALL = tuple(force for force in range(0, 256, 4) if force != 72)
START, END = exact.START, exact.END
TOTAL_CHECKS, TOTAL_SECONDS = 80_000_000, 180
GATE = 131.75


def write(path, result):
    with path.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")


class UnionComparison(phases.Comparison):
    def opening(self, launch, roots):
        stop, arc = launch + 16, exact.vertical_samples(launch)
        active = {state: bytes((force,)) for force, state in roots.items()}
        contacts = {}
        x_min = (exact.FIRST_CAMERAS[0] + 112) * 16
        for frame in range(START + 1, stop + 1):
            following = {}
            jumps = frame == launch
            y, vy, *_ = arc.get(frame, (176, 0))
            for (pose, camera), path in active.items():
                if jumps and pose.cache < 25:
                    continue
                remaining = stop - frame
                if pose.x16 + exact.deep.restart.restart(pose.speed, remaining + 1) < x_min:
                    continue
                options = exact.transitions(replace(pose, x16=0), jumps, frame <= launch)
                self.count("opening", len(options))
                for at, mask in options:
                    moved = replace(at, x16=pose.x16 + at.x16, collision=255)
                    if moved.x16 + exact.deep.restart.restart(moved.speed, remaining) < x_min:
                        continue
                    next_camera = exact.before_collision(pose, camera, moved)
                    if next_camera > exact.FIRST_CAMERAS[-1]:
                        continue
                    after, _, hit = exact.exact_step(self.model, next_camera, moved, y, vy >= 0, frame < launch)
                    if after is None:
                        continue
                    pad = mask | (128 if launch <= frame < launch + 11 else 0)
                    if frame == stop:
                        if (hit == exact.deep.DEEP and moved.speed >= 0 and moved.moving == 1
                                and next_camera in exact.FIRST_CAMERAS):
                            contacts.setdefault((after, next_camera, 16), path + bytes((pad,)))
                    elif hit == exact.deep.AIR:
                        key = after, next_camera
                        if len(following) == exact.MAX_WIDTH and key not in following:
                            raise exact.deep.LimitReached("opening layer cap")
                        following.setdefault(key, path + bytes((pad,)))
            active = following
            self.layer(active)
        return contacts


def count_cameras(contacts):
    return dict(sorted(Counter(key[1] for key in contacts).items()))


class Model:
    def __init__(self, tiles, roots, camera):
        self.tiles = tiles
        self.roots = {force: (pose, camera) for force, (pose, _, _) in roots.items()}
        self.started = monotonic()
        self.counts = Counter()
        self.seen = {launch: set() for launch in LAUNCHES}
        self.receipts = []
        self.leaders = {}

    def run(self, launch, forces, stock=None):
        checks = min(7_000_000, TOTAL_CHECKS - self.counts.total())
        seconds = min(60, TOTAL_SECONDS - (monotonic() - self.started))
        comparison = UnionComparison(self.tiles, checks, seconds)
        row = dict(launch=launch, forces=forces)
        try:
            contacts = comparison.opening(launch, {f: self.roots[f] for f in forces})
            row["contacts"] = count_cameras(contacts)
            if stock is not None:
                assert {str(camera): count for camera, count in row["contacts"].items()} == stock["contact_counts"]
            new = {key: path for key, path in contacts.items() if key not in self.seen[launch]}
            row["new_contacts"] = count_cameras(new)
            bound = comparison.backward_bound()
            row["carry"] = {}
            for camera in exact.FIRST_CAMERAS:
                options = {key: path for key, path in new.items() if key[1] == camera}
                group = comparison.carry(launch, options, bound)
                for choices in (group["leaders"], group["qualifiers"]):
                    for witness in choices.values():
                        witness["force_origin"] = witness["masks"].pop(0)
                if stock is not None:
                    stripped = json.loads(json.dumps(group))
                    for choices in (stripped["leaders"], stripped["qualifiers"]):
                        for witness in choices.values():
                            assert witness.pop("force_origin") == 72
                    assert stripped == stock["carry"][str(camera)]
                row["carry"][camera] = group
            self.seen[launch].update(new)
        except exact.deep.LimitReached as reason:
            row["interruption"] = str(reason)
        row.update(checks=dict(comparison.moves), peak=comparison.peak)
        self.counts.update(comparison.moves)
        self.receipts.append(row)
        if "interruption" in row:
            if row["interruption"] == "opening layer cap" and len(forces) > 1:
                middle = len(forces) // 2
                left = self.run(launch, forces[:middle])
                right = self.run(launch, forces[middle:])
                return left and right
            return False
        for camera, group in row["carry"].items():
            for witness in (group["qualifiers"] or group["leaders"]).values():
                score = bool(group["qualifiers"]), witness["held_offset"], witness["bridge_x_upper"]
                previous = self.leaders.get(launch)
                if previous is None or score > previous[0]:
                    self.leaders[launch] = score, dict(camera=camera, **witness)
        return True

    def extract(self, stage):
        completed = {launch: sorted({force for row in self.receipts if row["launch"] == launch
                                     and "interruption" not in row for force in row["forces"]})
                     for launch in LAUNCHES}
        return dict(stage=stage, completed=completed, cohorts=list(self.receipts), checks=dict(self.counts),
                    leaders={launch: value for launch, (_, value) in self.leaders.items()},
                    distinct_contacts={launch: count_cameras(keys) for launch, keys in self.seen.items()})


def model(initial_only):
    control, tiles = exact.deep.verified_controls()
    verified = exact.exact_control(tiles)
    base, camera, archived = phases.starting_poses(FIRST if initial_only else ALL)
    stock = json.loads((Path(exact.__file__).with_name("evidence-exact.json")).read_text())
    comparison = Model(tiles, {72: (base, 0, None), **archived}, camera)
    baseline = {item["launch"]: item for item in stock["branches"]}
    completed = []
    for launch in LAUNCHES:
        assert comparison.run(launch, (72,), baseline[launch])
        completed.append(comparison.run(launch, FIRST))
    receipts = dict(controls=verified, bridge_control=control["thin_strip"],
                    phase_sources={f: dict(coasts=n, archived_sha256=sha) for f, (_, n, sha) in archived.items()})
    write(OUT / "initial.json", dict(**receipts, **comparison.extract("initial")))
    if not initial_only and all(completed):
        remaining = tuple(force for force in ALL if force not in FIRST)
        groups = [remaining[i:i + 8] for i in range(0, len(remaining), 8)]
        for launch in LAUNCHES:
            for group in groups:
                if not comparison.run(launch, group):
                    break
        write(OUT / "all.json", dict(**receipts, **comparison.extract("all")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--initial-only", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    model(args.initial_only)


if __name__ == "__main__":
    main()
