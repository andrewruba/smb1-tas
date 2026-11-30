#!/usr/bin/env python3
"""Complete bounded controller phases for Mario's later second-strip contacts."""

import argparse
from collections import Counter
from dataclasses import replace
from functools import cache
import json
from pathlib import Path
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'local/experiments/E449'
E444 = HERE.parent / 'E444-four-two-later-strip-force-carry'
sys.path.insert(0, str(E444))
from carry_later import LAUNCHES, count_cameras, exact, phases


FORCES = tuple(range(0, 256, 4))
BASE_FORCE = 72
GROUP_SIZE = 16
OPEN_WIDTH = 360_000
TIME_LIMIT = 360
CHECK_LIMIT = 120_000_000
HELD_BASE = 131.75


def write(path, value):
    with path.open('x') as data:
        json.dump(value, data, indent=2, sort_keys=True)
        data.write('\n')


class Comparison(exact.Comparison):
    def count(self, phase, number):
        self.moves[phase] += number
        if self.moves.total() > CHECK_LIMIT:
            raise exact.deep.LimitReached('movement budget')
        if monotonic() - self.started >= TIME_LIMIT:
            raise exact.deep.LimitReached('time budget')


class OpeningWidth(Exception):
    pass


class Opening:
    def __init__(self, comparison):
        self.comparison = comparison
        self.poses, self.indices = [], {}
        self.peak = 0

    def index(self, pose):
        found = self.indices.get(pose)
        if found is None:
            found = len(self.poses)
            self.poses.append(pose)
            self.indices[pose] = found
        return found

    @cache
    def options(self, index, jump, grounded):
        options = []
        for at, mask in exact.transitions(self.poses[index], jump, grounded):
            normalized = replace(at, x16=0, collision=255)
            options.append((self.index(normalized), at.x16, at.speed, at.moving, mask))
        return tuple(options)

    @cache
    def response(self, index, hit):
        pose = self.poses[index]
        east = pose.moving == 2 if hit == exact.deep.DEEP else hit == exact.deep.EAST
        after, timer = exact.STRIP.stop(pose, 0, east)
        return self.index(replace(after, x16=0)), after.x16, bool(timer)

    def run(self, launch, roots, camera):
        end = launch + 16
        heights = exact.vertical_samples(launch)
        minimum = (exact.FIRST_CAMERAS[0] + 112) * 16
        maximum_camera = exact.FIRST_CAMERAS[-1]
        first_column = exact.deep.MIN_APPROACH_X // 16
        last_column = exact.deep.MAX_ROOT_X // 16
        bounds = {left: {raw: exact.deep.restart.restart(raw, left) for raw in range(-40, 41)}
                  for left in range(0, end - exact.START + 1)}
        active = {(pose.x16, camera, self.index(replace(pose, x16=0))): bytes((force,))
                  for force, pose in roots.items()}
        contacts = {}
        dry = exact.deep
        self.peak = 0
        for date in range(exact.START + 1, end + 1):
            jumping = date == launch
            grounded = date <= launch
            a = 128 if launch <= date < launch + 11 else 0
            following = {}
            y, vy, *_ = heights.get(date, (176, 0))
            probes = tuple(self.comparison.model.probe(x, y, vy >= 0)
                           for x in range(first_column, last_column + 1)) if date >= launch else ()
            remaining = end - date
            upper_base, upper_next = bounds[remaining + 1], bounds[remaining]
            for branch, ((x, old_camera, index), path) in enumerate(active.items()):
                if branch % 1024 == 0:
                    self.comparison.count('opening', 0)
                pose = self.poses[index]
                if (jumping and pose.cache < 25) or x + upper_base[pose.speed] < minimum:
                    continue
                options = self.options(index, jumping, grounded)
                self.comparison.moves['opening'] += len(options)
                old_column = x // 16
                relative = old_column - old_camera
                for motion, step, raw, moving, pad in options:
                    next_x = x + step
                    if next_x + upper_next[raw] < minimum:
                        continue
                    column = next_x // 16
                    whole = column - old_column
                    next_camera = old_camera
                    if whole > 0 and relative >= 80:
                        next_camera += whole - (whole > 1 and relative < 112)
                    if next_camera > maximum_camera:
                        continue
                    hit = probes[column - first_column] if probes else dry.AIR
                    if hit in (dry.HEAD, dry.LAND):
                        continue
                    if hit != dry.AIR:
                        motion, correction, reset = self.response(motion, hit)
                        if reset:
                            if (date == end and hit == dry.DEEP and raw >= 0 and moving == 1
                                    and next_camera in exact.FIRST_CAMERAS):
                                key = replace(self.poses[motion], x16=next_x + correction), next_camera, 16
                                if key not in contacts:
                                    contacts[key] = path + bytes((pad | a,))
                            continue
                    if date < end:
                        key = next_x, next_camera, motion
                        if key not in following:
                            if len(following) == OPEN_WIDTH:
                                raise OpeningWidth
                            following[key] = path + bytes((pad | a,))
            self.comparison.count('opening', 0)
            self.peak = max(self.peak, len(following))
            active = following
        return contacts


def prior_model():
    return json.loads((E444 / 'evidence.json').read_text())['all']['model']


def new_groups(opening, launch, roots, camera, prior, seen):
    bound = opening.comparison.backward_bound()
    covered = set(prior)
    cohorts = []

    def run(forces):
        opening.peak = 0
        compare = opening.comparison
        started = compare.moves.copy()
        row = dict(forces=list(forces))
        try:
            contacts = opening.run(launch, {force: roots[force] for force in forces}, camera)
            unique = {key: path for key, path in contacts.items() if key not in seen}
            results = {cam: compare.carry(launch, {key: path for key, path in unique.items() if key[1] == cam}, bound)
                       for cam in exact.FIRST_CAMERAS}
            leaders = []
            for cam, result in results.items():
                records = result['leaders'] | result['qualifiers']
                for best in records.values():
                    leaders.append(dict(best, camera=cam, force_origin=best['masks'][0], masks=best['masks'][1:]))
            row.update(contacts=count_cameras(contacts), new_contacts=count_cameras(unique), leaders=leaders)
            seen.update(unique)
            covered.update(forces)
        except OpeningWidth:
            row['interruption'] = 'opening layer cap'
        except exact.deep.LimitReached as error:
            row['interruption'] = str(error)
        row.update(checks=dict(compare.moves - started), peak_opening=opening.peak)
        cohorts.append(row)
        print(f'Launch {launch}, forces {forces}, {row.get("interruption", "complete")}', file=sys.stderr, flush=True)
        if row.get('interruption') == 'opening layer cap' and len(forces) > 1:
            middle = len(forces) // 2
            return run(forces[:middle]) and run(forces[middle:])
        return 'interruption' not in row

    remaining = [force for force in FORCES if force not in prior]
    for start in range(0, len(remaining), GROUP_SIZE):
        if not run(remaining[start:start + GROUP_SIZE]):
            break
    return dict(completed=sorted(covered), prior_completed=list(prior), cohorts=cohorts, union=count_cameras(seen))


def model():
    control, tiles = exact.deep.verified_controls()
    checked = exact.exact_control(tiles)
    base, camera, archive = phases.starting_poses(tuple(force for force in FORCES if force != BASE_FORCE))
    assert base.force == BASE_FORCE
    roots = {base.force: base} | {force: row[0] for force, row in archive.items()}
    prior = prior_model()
    opening = Opening(Comparison(tiles))
    report = dict(controls=checked, bridge_control=control['thin_strip'], launches={})
    for launch in LAUNCHES:
        key = str(launch)
        seen = set()
        started = opening.comparison.moves.copy()
        expected = [row for row in prior['cohorts'] if row['launch'] == launch and 'interruption' not in row]
        for row in expected:
            contacts = opening.run(launch, {force: roots[force] for force in row['forces']}, camera)
            assert {str(k): v for k, v in count_cameras(contacts).items()} == row['contacts'], row['forces']
            seen.update(contacts)
        previous_union = {str(k): v for k, v in count_cameras(seen).items()}
        assert previous_union == prior['distinct_contacts'][key]
        reconstructed = dict(opening.comparison.moves - started)
        result = new_groups(opening, launch, roots, camera, prior['completed'][key], seen)
        report['launches'][key] = dict(reconstructed_checks=reconstructed, prior_union=previous_union, **result)
        report['checks'] = dict(opening.comparison.moves)
        report['peak_carry'] = opening.comparison.peak
        write(OUT / f'launch-{launch}.json', report)
    write(OUT / 'model.json', report)


def check_opener():
    _, tiles = exact.deep.verified_controls()
    base, camera, archive = phases.starting_poses((116, 20))
    optimized = Opening(Comparison(tiles))
    verified = []
    for launch, alternate in ((6925, 116), (6926, 20)):
        for pose in (base, archive[alternate][0]):
            original = exact.Comparison(tiles)
            expected = original.opening(launch, (pose, camera))
            actual = optimized.run(launch, {pose.force: pose}, camera)
            assert expected.keys() == actual.keys()
            assert all(path == actual[key][1:] for key, path in expected.items())
            verified.append(dict(launch=launch, force=pose.force, contacts=count_cameras(expected),
                                 literal_paths=len(expected), original_checks=original.moves['opening']))
    write(OUT / 'opener-check.json', verified)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-opener', action='store_true', help='compare exact contact keys and controller paths')
    action = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if action.check_opener:
        check_opener()
    else:
        model()
