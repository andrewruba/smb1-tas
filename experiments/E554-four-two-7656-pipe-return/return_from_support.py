#!/usr/bin/env python3
"""Measure a stock NES World 8 return from E538's original-start support."""

from collections import Counter
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E554"
E538 = HERE.parent / "E538-four-two-earlier-clean-drop-positions"
PARENT = E538 / "candidates/west-support-7628-from-7617.fm2"
FIRST, STEER_END, LAUNCH_END = 7656, 7667, 7670
GATE, LAST, END, PLAYABLE_END = 7710, 7713, 7715, 7940
MAX_MOVES, MAX_WIDTH = 10_000_000, 180_000
RIGHT_PIPE, MIDDLE_PIPE, LEFT_PIPE = 928, 864, 800

sys.path.insert(0, str(HERE.parent / "E532-four-two-capped-direct-return"))
from pace import MOUTH, allowance, carry, direct, return_path, stairs, window

GROUND = tuple(pad for pad, _ in return_path.restart.GROUND if not pad & direct.DOWN)
JUMP = tuple(pad for pad, _ in return_path.restart.LAUNCH if not pad & direct.DOWN)
AIR = tuple(pad for pad, _ in return_path.restart.AIR)


def authenticate():
    tile, terrain_hash = return_path.terrain()
    archive = OUT.parent / "E538/fceux-west-support-7628-from-7617-minimal"
    archived, sha = carry.pin_samples(PARENT, archive)
    proof = carry.load(E538 / "evidence.json")["adjacent"]["releases"]["7628"]["pinned"]
    assert (sha, carry.digest(PARENT)) == (proof["trace_sha256"], proof["movie_sha256"])
    assert carry.fm2.read_movie(PARENT)[3][:7161] == carry.fm2.read_movie(direct.SOURCE)[3][:7161]
    assert all(map(direct.same_room, archived.values()))
    for f in range(min(archived) + 1, FIRST + 1):
        assert stairs.wall.step(stairs.pose(archived[f - 1]), archived[f][0x6fc]) == stairs.pose(archived[f])
    start = stairs.pose(archived[FIRST])
    assert (start.x, start.y, start.motion[:2], start.state) == (15179, 128, (-24, 64), 0)
    return tile, archived[FIRST], dict(movie_sha256=carry.digest(PARENT), trace_sha256=sha,
                                       terrain_sha256=terrain_hash,
                                       support=carry.pose(FIRST, archived[FIRST]))


class Search:
    def __init__(self, start, tile):
        self.start = start
        self.tile = tile
        self.moves = 0
        self.count = Counter()
        self.entries = Counter()
        self.best = {}
        self.closest = {}
        self.widths = []

    def step(self, before, pad):
        if self.moves >= MAX_MOVES:
            raise OverflowError("move limit")
        self.moves += 1
        return stairs.wall.step(before, pad)

    def passes(self, after, f):
        if after.sides != 3 or after.y > 192:
            self.count["side_or_depth"] += 1
            return False
        if after.x + allowance(after.motion[0], LAST - f) > MOUTH:
            self.count["pace"] += 1
            return False
        return True

    def flight(self, target, after, f, path, held, route):
        if not self.passes(after, f):
            return
        wait = 0
        if after.state == 0:
            held = 0
            if route == "direct" and direct.on_pipe(after, MIDDLE_PIPE):
                route = "middle-supported"
                wait = 1
            elif not direct.on_pipe(after, LEFT_PIPE):
                self.count["other_ground"] += 1
                return
        target.setdefault((after, held, route, wait), path)

    def down(self, before, f, path, route):
        pads = (direct.DOWN,) if before.state == 0 else (direct.DOWN, direct.DOWN | 2)
        for pad in pads:
            after = self.step(before, pad)
            if after.sides != 3:
                continue
            if direct.on_pipe(after, LEFT_PIPE):
                previous = self.closest.get(f)
                if previous is None or after.x < previous.x:
                    self.closest[f] = after
            if not return_path.mouth(after, self.tile):
                continue
            self.entries[(route, f)] += 1
            candidate = f, after.x, path + bytes((pad,))
            if route not in self.best or candidate < self.best[route]:
                self.best[route] = candidate

    def prepare(self, ground, flights, before, f, path):
        if f <= LAUNCH_END and not before.previous_a:
            for pad in JUMP:
                after = self.step(before, pad)
                self.flight(flights, after, f, path + bytes((pad,)), 1, "direct")
        if f >= LAUNCH_END:
            return
        for pad in GROUND:
            after = self.step(before, pad)
            new_path = path + bytes((pad,))
            if direct.on_pipe(after, RIGHT_PIPE):
                if self.passes(after, f):
                    ground.setdefault(after, new_path)
            else:
                self.flight(flights, after, f, new_path, 0, "direct")

    def cross_middle(self, target, before, f, path, wait):
        if wait <= 8 and not before.previous_a:
            pad = direct.LEFT | direct.A
            after = self.step(before, pad)
            self.flight(target, after, f, path + bytes((pad,)), 1, "middle")
        pad = direct.LEFT
        after = self.step(before, pad)
        new_path = path + bytes((pad,))
        if direct.on_pipe(after, MIDDLE_PIPE):
            if self.passes(after, f):
                target.setdefault((after, 0, "middle-supported", min(9, wait + 1)), new_path)
        else:
            self.flight(target, after, f, new_path, 0, "middle")

    def continue_flight(self, target, before, f, path, held, route):
        choices = AIR if route == "direct" and f <= STEER_END else (direct.LEFT,)
        limit = 32 if route == "direct" else 5
        for pad in choices:
            after = self.step(before, pad)
            self.flight(target, after, f, path + bytes((pad,)), 0, route)
            if 0 < held < limit:
                jump = pad | direct.A
                after = self.step(before, jump)
                self.flight(target, after, f, path + bytes((jump,)), held + 1, route)

    def run(self):
        ground, flights = {self.start: b""}, {}
        for f in range(FIRST + 1, LAST + 1):
            next_ground, next_flights = {}, {}
            try:
                for before, path in ground.items():
                    self.prepare(next_ground, next_flights, before, f, path)
                for (before, held, route, wait), path in flights.items():
                    if f >= GATE:
                        self.down(before, f, path, route)
                    if f == LAST:
                        continue
                    if wait:
                        self.cross_middle(next_flights, before, f, path, wait)
                    else:
                        self.continue_flight(next_flights, before, f, path, held, route)
                if len(next_ground) + len(next_flights) > MAX_WIDTH:
                    raise OverflowError("layer width limit")
            except OverflowError as error:
                return self.report(str(error), f)
            self.widths.append((f, len(next_ground), len(next_flights)))
            ground, flights = next_ground, next_flights
        return self.report()

    def report(self, limit=None, unfinished=None):
        return dict(limit=limit, unfinished=unfinished, moves=self.moves, widths=self.widths,
                    excluded=dict(self.count),
                    entries={f"{route}-{f}": total for (route, f), total in sorted(self.entries.items())},
                    favorable={f: (self.start.x + allowance(self.start.motion[0], f - FIRST)) / 16
                               for f in range(GATE, LAST + 1)},
                    westmost_on_left_pipe={f: direct.point(f, pose) for f, pose in self.closest.items()},
                    leaders={route: dict(latch=f, x=x / 16, masks=list(map(direct.mask, path)))
                             for route, (f, x, path) in self.best.items()})


def native(chosen, original):
    carry.OUT = OUT
    paths = {}
    for name, (_, _, path) in chosen.items():
        padded = path + bytes((direct.LEFT,)) * (END - FIRST - len(path))
        paths[name] = tuple(map(direct.mask, padded))
    job = carry.job_for(PARENT, FIRST, END, paths.items(), ((FIRST, END),))
    tapes, receipt = carry.batch("early-supported-return", PARENT, job, True)
    assert tapes.pop("baseline")[FIRST] == original
    summary = {}
    orig_rows = carry.fm2.read_movie(PARENT)[3]
    for name, (date, x, path) in chosen.items():
        rows = tapes[name]
        assert rows[FIRST] == original
        movement = stairs.pose(original)
        for f, pad in enumerate(path, FIRST + 1):
            assert direct.same_room(rows[f - 1])
            assert rows[f][0x6fc] == pad
            movement = stairs.wall.step(movement, pad)
            assert movement == stairs.pose(rows[f]), (name, f)
        assert movement.x == x
        assert next(f for f, row in rows.items() if row[0x0e] == 3) == date
        assert return_path.trim.world_eight(rows[date])
        movie = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
        assert carry.digest(movie) == receipt["candidates"][movie.name]
        edited = carry.fm2.read_movie(movie)[3]
        assert edited[:FIRST] == orig_rows[:FIRST] and edited[END:] == orig_rows[END:]
        assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(edited, orig_rows, strict=True))
        window.OUT, window.FIRST, window.LAST = OUT, FIRST, PLAYABLE_END
        pinned, sha = window.pin(movie, name)
        assert all(pinned[f] == row for f, row in rows.items())
        playable = next(f for f, row in pinned.items()
                        if f > date and row[0x0e] == 8 and return_path.trim.world_eight(row))
        retained = HERE / "candidates" / f"{name}-{date}.fm2"
        retained.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, retained)
        middle = next((f for f in range(FIRST + 1, date)
                       if direct.on_pipe(stairs.pose(pinned[f]), MIDDLE_PIPE)), None)
        selected_frames = sorted({FIRST, 7664, 7684, GATE, date - 1, date, playable}
                                 | ({middle} if middle else set()))
        summary[name] = dict(movie=retained.relative_to(HERE).as_posix(),
                             movie_sha256=carry.digest(retained), trace_sha256=sha,
                             shared_samples=len(rows), movement_updates=len(path), latch=date,
                             middle_pipe=middle, playable_8_1=playable,
                             selected_rows=[carry.pose(f, pinned[f]) for f in selected_frames])
    return dict(native_trace_sha256=receipt["trace_sha256"], advances=receipt["advances"],
                observed=summary)


def run():
    tile, root, controls = authenticate()
    search = Search(stairs.pose(root), tile)
    search_results = search.run()
    return dict(controls=controls, search=search_results,
                native=native(search.best, root) if search.best else None)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
