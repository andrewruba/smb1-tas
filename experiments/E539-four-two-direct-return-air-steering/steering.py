#!/usr/bin/env python3
"""Compare early air steering for one direct NES 4-2 return jump."""

from collections import Counter
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E539"
sys.path.insert(0, str(HERE.parent / "E532-four-two-capped-direct-return"))
from pace import FIRST, FIRST_LAUNCH_END, GATE, LATEST, MOUTH, END
from pace import allowance, carry, controls, direct, replay_path, return_path, stairs, window


STEER_END = 7671
MAX_MOVES, MAX_WIDTH = 6_000_000, 150_000
GROUND = tuple(pad for pad, _ in return_path.restart.GROUND if not pad & direct.DOWN)
JUMP = tuple(pad for pad, _ in return_path.restart.LAUNCH if not pad & direct.DOWN)
AIR = tuple(pad for pad, _ in return_path.restart.AIR)


class Search:
    def __init__(self, tile, start):
        self.tile = tile
        self.start = start
        self.moves = 0
        self.count = Counter()
        self.widths = []
        self.entries = Counter()
        self.best = {}

    def step(self, pose, pad):
        if self.moves == MAX_MOVES:
            raise OverflowError("move limit")
        self.moves += 1
        return stairs.wall.step(pose, pad)

    def keep(self, pose, f):
        if pose.sides != 3 or pose.y > 192:
            self.count["side_or_low"] += 1
            return False
        if pose.x + allowance(pose.motion[0], LATEST-f) > MOUTH:
            self.count["pace_cut"] += 1
            return False
        return True

    def jump_step(self, target, pose, pad, f, path, held):
        after = self.step(pose, pad)
        if not self.keep(after, f):
            return
        if after.state == 0 and not direct.on_pipe(after, 800):
            self.count["intermediate_support"] += 1
            return
        target.setdefault((after, held), path + bytes((pad,)))

    def down(self, pose, f, path):
        pads = (direct.DOWN,) if pose.state == 0 else (direct.DOWN, direct.DOWN | 2)
        for pad in pads:
            after = self.step(pose, pad)
            if after.sides != 3 or not return_path.mouth(after, self.tile):
                continue
            new_path = path + bytes((pad,))
            view = replay_path(self.start, new_path)
            rank = view[GATE].x, after.x, new_path
            self.entries[f] += 1
            leaders = self.best.setdefault(f, [])
            leaders.append(rank)
            leaders.sort()
            del leaders[4:]

    def run(self):
        ground, jumped = {self.start: b""}, {}
        for f in range(FIRST + 1, LATEST + 1):
            upcoming_ground, upcoming_jump = {}, {}
            try:
                for pose, path in ground.items():
                    for pad in JUMP:
                        self.jump_step(upcoming_jump, pose, pad, f, path, 1)
                    if f < FIRST_LAUNCH_END:
                        for pad in GROUND:
                            after = self.step(pose, pad)
                            if self.keep(after, f) and direct.on_pipe(after, 928):
                                upcoming_ground.setdefault(after, path + bytes((pad,)))
                for (pose, held), path in jumped.items():
                    if f >= GATE:
                        self.down(pose, f, path)
                    if f == LATEST:
                        continue
                    pads = AIR if f <= STEER_END else (direct.LEFT,)
                    for pad in pads:
                        self.jump_step(upcoming_jump, pose, pad, f, path, 0)
                        if 0 < held < 32:
                            self.jump_step(upcoming_jump, pose, pad | direct.A, f, path, held+1)
                if max(len(upcoming_ground), len(upcoming_jump)) > MAX_WIDTH:
                    raise OverflowError("width limit")
            except OverflowError as error:
                return self.report(False, f, str(error))
            self.widths.append(dict(frame=f, ground=len(upcoming_ground), jumped=len(upcoming_jump)))
            ground, jumped = upcoming_ground, upcoming_jump
        return self.report(True, None, None)

    def report(self, complete, unfinished, limit):
        leaders = {f: dict(x_on_7710=ranks[0][0]/16, entry_x=ranks[0][1]/16,
                           inputs=[direct.mask(pad) for pad in ranks[0][2]])
                   for f, ranks in self.best.items()}
        return dict(complete=complete, unfinished=unfinished, limit=limit, moves=self.moves,
                    widths=self.widths, excluded=dict(self.count), entries=dict(self.entries), leaders=leaders)


def verify(search, stock, old):
    leaders = []
    for f, ranks in search.best.items():
        leaders.extend((f, x, path) for x, _, path in ranks if f < LATEST or x < carry.x16(old[GATE]))
    selected = sorted(leaders)[:4]
    if not selected:
        return None

    parent = direct.PARENTS["fast"][1]
    carry.OUT = OUT
    choices = {}
    for i, (date, _, path) in enumerate(selected):
        name = f"direct-{date}-{i}"
        full = path + bytes((direct.LEFT,)) * (END-FIRST-len(path))
        choices[name] = tuple(map(direct.mask, full))
    job = carry.job_for(parent, FIRST, END, choices.items(), ((FIRST, END),))
    assert job["limits"]["max_emulated_frames"] <= 12_000
    tapes, receipt = carry.batch("early-air", parent, job, True)
    assert tapes.pop("baseline") == stock
    original = carry.fm2.read_movie(parent)[3]
    for name, (date, _, path) in zip(choices, selected, strict=True):
        rows = tapes[name]
        movie = OUT / "early-air/candidates" / f"{name}.fm2"
        current = carry.fm2.read_movie(movie)[3]
        assert current[:FIRST] == original[:FIRST] and current[END:] == original[END:]
        assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(current, original, strict=True))
        assert receipt["candidates"][movie.name] == carry.digest(movie)
        expected = replay_path(search.start, path)
        assert all(stairs.pose(rows[f]) == pose for f, pose in expected.items())
        assert next(f for f, row in rows.items() if row[0x0e] == 3) == date
        assert return_path.trim.world_eight(rows[date])

    name = next(iter(choices))
    date = selected[0][0]
    movie = OUT / "early-air/candidates" / f"{name}.fm2"
    window.OUT, window.FIRST, window.LAST = OUT, FIRST, 7940
    pinned, sha = window.pin(movie, "fast-direct-air")
    assert all(pinned[f] == row for f, row in tapes[name].items())
    playable = next(f for f, row in pinned.items() if f > date and row[0x0e] == 8 and return_path.trim.world_eight(row))
    target = HERE / "candidates/fast-direct-air.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, target)
    first_a = next(f for f in range(FIRST+1, STEER_END+2) if pinned[f][0x6fc] & direct.A)
    cap = next(f for f in range(first_a, GATE+1) if carry.signed(pinned[f][0x57]) == -40)
    return dict(shared=len(tapes[name]), native=receipt, chosen=name, movie_sha256=carry.digest(target),
                trace_sha256=sha, first_a=first_a, capped=cap, latch=date, playable_8_1=playable,
                observations=[carry.pose(f, pinned[f]) for f in sorted({first_a, cap, GATE, date, playable})])


def run():
    tile, stock, _, proof = controls()
    old = HERE.parent / "E532-four-two-capped-direct-return"
    old_movie = old / "candidates/faster-direct.fm2"
    old_rows, old_sha = carry.pin_samples(old_movie, OUT.parent / "E532/fceux-faster-direct-retry")
    recorded = carry.load(old / "evidence.json")["native"]["pinned"]
    assert carry.digest(old_movie) == recorded["movie_sha256"] and old_sha == recorded["trace_sha256"]
    assert old_rows[FIRST] == stock[FIRST]
    for f in range(FIRST+1, LATEST+1):
        assert stairs.wall.step(stairs.pose(old_rows[f-1]), old_rows[f][0x6fc]) == stairs.pose(old_rows[f])
    assert return_path.trim.world_eight(old_rows[LATEST]) and old_rows[LATEST][0x0e] == 3
    assert carry.x16(old_rows[GATE]) == 13060
    search = Search(tile, stairs.pose(stock[FIRST]))
    result = search.run()
    pinned = verify(search, stock, old_rows)
    return dict(controls=dict(e518=proof["two_jump"], terrain_sha256=proof["terrain_sha256"],
                              e532=dict(checkpoint=carry.pose(GATE, old_rows[GATE]),
                                        movie_sha256=recorded["movie_sha256"], trace_sha256=old_sha)),
                calculation=result, follow_up=pinned)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
