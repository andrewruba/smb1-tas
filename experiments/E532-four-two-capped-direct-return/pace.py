#!/usr/bin/env python3
"""Compose an exact NES 4-2 right-pipe restart with one direct jump."""

from collections import Counter
from functools import cache
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E532"
E530 = HERE.parent / "E530-four-two-direct-right-to-world-eight"
FIRST, FIRST_LAUNCH_END, GATE, LATEST, END = 7659, 7672, 7710, 7712, 7714
MAX_MOVES, MAX_LAYER = 4_000_000, 90_000
MOUTH = 812 * 16 + 15

sys.path.insert(0, str(E530))
import direct
from direct import carry, return_path, stairs

sys.path.insert(0, str(HERE.parent / "E512-four-two-faster-head-bump-takeoff"))
from takeoff import window


def controls():
    tile, geometry = return_path.terrain()
    parent = direct.PARENTS["fast"]
    samples, proof = direct.authenticate(parent, tile)
    previous = E530 / "candidates/direct-world-eight-7712.fm2"
    recorded = carry.load(E530 / "evidence.json")["ground_tap"]["pinned"]
    older, trace_hash = carry.pin_samples(previous, LOCAL / "E530/fceux-trim-7940-minimal")
    assert (trace_hash, carry.digest(previous)) == (recorded["trace_sha256"], recorded["movie_sha256"])
    assert samples[FIRST] == older[FIRST]
    for f in range(FIRST+1, LATEST+1):
        assert stairs.wall.step(stairs.pose(older[f-1]), older[f][0x6fc]) == stairs.pose(older[f])
    assert direct.same_room(older[GATE]) and return_path.trim.world_eight(older[LATEST])
    assert older[LATEST][0x0e] == 3
    assert (carry.x16(older[GATE]), carry.x16(samples[GATE])) == (13076, 13043)
    return tile, samples, older, dict(terrain_sha256=geometry, two_jump=proof,
                                     direct_movie_sha256=carry.digest(previous),
                                     direct_trace_sha256=trace_hash)


@cache
def allowance(raw, frames):
    # Upgrade any eastward motion to zero, then use two westward raw
    # units per update and the stock cap for this favorable comparison.
    return return_path.restart.west_allowance(min(raw, 0), frames)


def still_in_pace(pose, f):
    return pose.x + allowance(pose.motion[0], LATEST-f) <= MOUTH


class Comparison:
    def __init__(self, tile):
        self.tile = tile
        self.moves = 0
        self.air_checks = Counter()
        self.latches = Counter()
        self.best = {}
        self.width = []

    def step(self, pose, pad):
        self.moves += 1
        if self.moves > MAX_MOVES:
            raise OverflowError("move limit")
        return stairs.wall.step(pose, pad)

    def retain(self, states, before, pad, f, history, held):
        after = self.step(before, pad)
        if after.sides != 3 or after.y > 192:
            return
        if after.state == 0 and not direct.on_pipe(after, 800):
            self.air_checks["intervening_support"] += 1
            return
        if still_in_pace(after, f):
            states.setdefault((after, held), history + bytes((pad,)))
        else:
            self.air_checks["pace_cut"] += 1

    def down(self, pose, history, f):
        entry = self.step(pose, direct.DOWN)
        if not return_path.mouth(entry, self.tile):
            return
        path = history + bytes((direct.DOWN,))
        self.latches[f] += 1
        ordered = self.best.setdefault(f, [])
        ordered.append((entry.x, path, entry))
        ordered.sort()
        del ordered[4:]

    def run(self, start):
        ground, airborne = {start: b""}, {}
        regular = tuple(pad for pad, _ in return_path.restart.GROUND)
        jumps = (192, 193, 194, 195)
        for f in range(FIRST+1, LATEST+1):
            try:
                next_ground, next_air = {}, {}
                if f >= GATE:
                    for (pose, _), history in airborne.items():
                        self.down(pose, history, f)
                if f <= FIRST_LAUNCH_END:
                    for pose, history in ground.items():
                        for jump in jumps:
                            self.retain(next_air, pose, jump, f, history, 1)
                        if f < FIRST_LAUNCH_END:
                            for pad in regular:
                                after = self.step(pose, pad)
                                if after.sides == 3 and direct.on_pipe(after, 928) and still_in_pace(after, f):
                                    next_ground.setdefault(after, history + bytes((pad,)))
                if f < LATEST:
                    for (pose, held), history in airborne.items():
                        self.retain(next_air, pose, direct.LEFT, f, history, 0)
                        if 0 < held < 32:
                            self.retain(next_air, pose, direct.LEFT | direct.A, f, history, held+1)
                if len(next_ground) > MAX_LAYER or len(next_air) > MAX_LAYER:
                    raise OverflowError("width limit")
                self.width.append(dict(frame=f, ground=len(next_ground), direct=len(next_air)))
                ground, airborne = next_ground, next_air
            except OverflowError as error:
                return dict(complete=False, first_unfinished=f, limit=str(error), moves=min(self.moves, MAX_MOVES),
                            widths=self.width, air_checks=dict(self.air_checks), latches=dict(self.latches))
        return dict(complete=True, moves=self.moves, widths=self.width, air_checks=dict(self.air_checks),
                    latches=dict(self.latches))


def replay_path(start, path):
    result = {FIRST: start}
    for f, pad in enumerate(path, FIRST+1):
        result[f] = stairs.wall.step(result[f-1], pad)
    return result


def choice(comparison, start, old):
    best = []
    for date, leaders in comparison.best.items():
        for _, path, _ in leaders:
            observed = replay_path(start, path)
            body = observed.get(GATE)
            if body is not None and (date < LATEST or body.x < carry.x16(old[GATE])):
                best.append((date, body.x, path, observed))
    best.sort(key=lambda record: record[:3])
    return best[:4]


def native(selected, ordinary, tile):
    carry.OUT = OUT
    parent = direct.PARENTS["fast"][1]
    names, expected = {}, {}
    for i, (date, _, path, observations) in enumerate(selected):
        name = f"direct-{date}-{i}"
        padded = path + bytes((direct.LEFT,)) * (END-FIRST-len(path))
        names[name] = tuple(direct.mask(pad) for pad in padded)
        expected[name] = date, observations
    job = carry.job_for(parent, FIRST, END, names.items(), ((FIRST, END),))
    assert job["limits"]["max_emulated_frames"] <= 8_500
    data, receipt = carry.batch("direct-restart", parent, job, True)
    assert data.pop("baseline") == ordinary
    summary = {}
    for name, rows in data.items():
        date, steps = expected[name]
        for f, pose in steps.items():
            assert stairs.pose(rows[f]) == pose, (name, f)
        assert next(f for f, row in rows.items() if row[0x0e] == 3) == date
        assert return_path.trim.world_eight(rows[date])
        summary[name] = dict(latch=date, matched=len(steps), deadline=carry.pose(GATE, rows[GATE]))
    name = min(summary, key=lambda label: (summary[label]["latch"], summary[label]["deadline"]["x"]))
    movie = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
    assert carry.digest(movie) == receipt["candidates"][movie.name]
    window.OUT, window.FIRST, window.LAST = OUT, FIRST, 7940
    pinned, sha = window.pin(movie, "faster-direct")
    assert all(pinned[f] == row for f, row in data[name].items())
    actual = summary[name]["latch"]
    playable = next(f for f, row in pinned.items() if f > actual and row[0x0e] == 8 and return_path.trim.world_eight(row))
    down = stairs.wall.step(stairs.pose(pinned[GATE]), direct.DOWN)
    earlier_down = direct.point(GATE+1, down)
    earlier_down["mouth"] = return_path.mouth(down, tile)
    kept = HERE / "candidates/faster-direct.fm2"
    kept.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, kept)
    return dict(receipt={k: v for k, v in receipt.items() if k != "candidates"},
                observations=summary, pinned=dict(movie=kept.relative_to(HERE).as_posix(),
                movie_sha256=carry.digest(kept), trace_sha256=sha, shared_samples=len(data[name]),
                chosen=name, latch=actual, playable_8_1=playable, modeled_down=earlier_down,
                preparation=[direct.mask(pinned[f][0x6fc]) for f in range(FIRST+1, 7666)],
                a_frames=[f for f in range(FIRST+1, GATE+1) if pinned[f][0x6fc] & direct.A],
                selected_rows=[carry.pose(f, pinned[f]) for f in (FIRST, 7664, 7665, 7671, 7707, GATE, actual, playable)]))


def run():
    tile, ordinary, old, proof = controls()
    comparison = Comparison(tile)
    start = stairs.pose(ordinary[FIRST])
    result = comparison.run(start)
    selected = choice(comparison, start, old)
    report = dict(controls=proof, calculation=result, candidate_count=len(selected))
    if selected:
        report["native"] = native(selected, ordinary, tile)
    return report


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
