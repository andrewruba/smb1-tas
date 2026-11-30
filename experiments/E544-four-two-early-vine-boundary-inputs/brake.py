#!/usr/bin/env python3
"""Measure actual dry brakes and first corrections on the NES 4-2 vine line."""

from collections import Counter
from functools import cache
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXP = HERE.parent
OUT = ROOT / "local/experiments/E544"
PARENT = EXP / "E540-four-two-wide-shore-vine-carry"
MOVIE = PARENT / "candidates/wide-vine-source.fm2"
VERIFY = EXP / "E105-eight-four-nearer-fish/verify.py"
FIRST, END, ROOM, CAMERA = 7146, 7160, 7240, 1216
MOUTH, CAP, PIXEL = 1348 * 16, 40, 16
MOVE_LIMIT, WIDTH = 12_000_000, 250_000
LIP, FIRST_CROSSING = 1332 * PIXEL, 7157

sys.path.insert(0, str(EXP / "E450-four-two-plant-free-source-camera-hold"))
from contact import carry, foot_reach, module, recovery

prior_model = sys.modules.pop("model", None)
try:
    entry = module("e544_entry", EXP / "E210-four-two-airborne-source-entry/entry.py")
finally:
    sys.modules.pop("model", None)
    if prior_model is not None:
        sys.modules["model"] = prior_model


class Pose(NamedTuple):
    x: int
    camera: int
    motion: tuple
    vertical: tuple


class Move(NamedTuple):
    pose: Pose
    scroll: int
    shove: int
    pipe: bool
    sides: int


def observed(ram):
    return Pose(carry.x16(ram), carry.camera(ram), entry.movement(ram), recovery.vstate(ram))


def summary(frame, pose):
    return dict(frame=frame, x=pose.x / 16, y=pose.vertical[0], raw=pose.motion[0],
                y_speed=pose.vertical[1], camera=pose.camera, state=pose.vertical[-1], force=pose.motion[1])


def advance(pose, args, resolve):
    motion = entry.step(pose.motion, *args)
    raw, moving = motion[0], motion[4]
    incoming = pose.x + raw
    scroll = max(0, incoming // PIXEL - pose.x // PIXEL)
    vertical = recovery.vertical_options(pose.vertical)[0]
    shove, after, mouth, sides = resolve(incoming, raw, moving, vertical)
    if shove:
        motion = (0, *motion[1:])
    return Move(Pose(incoming + PIXEL * shove, pose.camera + scroll, motion, after),
                scroll, shove, bool(mouth), sides)


@cache
def choices(ground, down):
    seen = {}
    for pad in entry.RAW_MASKS:
        effective_down = bool(pad & 4 and (not ground or not pad & 3))
        if effective_down == down:
            args = entry.input_class(pad, ground, ground)
            seen.setdefault(args, pad)
    return tuple(seen.items())


def restore():
    rows, sha = carry.pin_samples(MOVIE, OUT.parent / "E540/fceux-wide-source")
    quoted = carry.load(PARENT / "evidence.json")["far"]["pinned"]
    assert (carry.digest(MOVIE), sha) == (quoted["movie_sha256"], quoted["trace_sha256"])
    assert (carry.x16(rows[FIRST]), rows[FIRST][0xce], carry.camera(rows[FIRST])) == (21193, 120, 1193)
    assert all(carry.live(rows[f]) and rows[f][0x490] == 255 and rows[f][0x755] >= 112
               for f in range(FIRST, END+1))
    assert all(carry.digest(recovery.audit.GAME_DIR / p) == d for p, d in recovery.audit.GAME_SOURCE.items())
    tiles = recovery.terrain(rows[FIRST])
    assert [tiles[x, 160] for x in recovery.COLUMNS] == [0, 0, 0x10, 0x11]
    assert all(not tiles[x, 144] for x in recovery.COLUMNS)
    assert all(recovery.terrain(rows[f]) == tiles for f in range(FIRST, END+1))
    resolve = recovery.collision_model(tiles)
    for f in range(FIRST+1, END+1):
        previous = observed(rows[f-1])
        ground = previous.vertical[-1] == 0
        pad = rows[f][0x6fc]
        assert not pad & 128
        moved = advance(previous, entry.input_class(pad, ground, ground), resolve)
        assert moved.pose == observed(rows[f]) and moved.sides == 255 and moved.scroll == rows[f][0x6ff]

    last = EXP / "E537-four-two-late-plant-exact-prep"
    comparison = last / "candidates/late-plant-boundary-down.fm2"
    other, other_sha = carry.pin_samples(comparison, OUT.parent / "E537/fceux-late-plant-down")
    assert (carry.x16(other[7157]), carry.camera(other[7157]), other[7158][0x6ff]) == (MOUTH-1, CAMERA, 3)
    return rows, resolve, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=sha,
                               matched_updates=END-FIRST, e537_trace_sha256=other_sha,
                               e537_movie_sha256=carry.digest(comparison))


def masks(path):
    return ["".join(c if pad & (1 << i) else "." for i, c in enumerate("RLDUTSBA")) for pad in path]


class Search:
    def __init__(self, root, resolve):
        self.root = root
        self.resolve = resolve
        self.count = 0
        self.layers = []
        self.stops = {}
        self.stop_counts = Counter()
        self.safe = {}
        self.intended = []
        self.crossings = []
        self.by_date = Counter()
        self.settled = Counter()

    def apply(self, pose, args):
        if self.count == MOVE_LIMIT:
            raise OverflowError("input limit")
        self.count += 1
        return advance(pose, args, self.resolve)

    def down(self, before, f, path, next_move):
        if not next_move.pipe or next_move.sides != 255:
            return
        pose = next_move.pose
        if pose.camera <= CAMERA and next_move.scroll == 0:
            self.intended.append((f, path))
        if pose.camera == CAMERA + 1:
            # Prefer the exact last safe subpixel on the preceding update.
            rank = (next_move.scroll, -before.x, f, pose.x, path)
            self.crossings.append((rank, before, next_move))
            self.crossings.sort()
            del self.crossings[4:]
        self.by_date[f, pose.camera, next_move.scroll] += 1

    def ordinary(self, move, f, path, target):
        pose = move.pose
        if pose.camera > CAMERA:
            return
        if move.sides == 255:
            assert pose.x // PIXEL - pose.camera <= 131
        if move.sides != 255:
            reach = pose.x + foot_reach(max(pose.motion[0], 0), END-f)
            self.stop_counts[f, move.shove] += 1
            if f not in self.stops or reach > self.stops[f][0]:
                self.stops[f] = reach, move, path
            return
        if pose.vertical[0] == 128 and pose.vertical[-1] == 0:
            rank = (-pose.x, -pose.motion[0], path)
            if f not in self.safe or rank < self.safe[f][0]:
                self.safe[f] = rank, pose
        remaining = END-f
        if f >= FIRST_CROSSING and pose.vertical[0] == 128 and pose.vertical[-1] == 0:
            # Even moving west at cap until the deadline, these feet stay
            # over the pipe. Clear-side approaches cannot gain camera gap.
            if pose.x - CAP * remaining >= LIP:
                self.settled[f] += 1
                return
        if pose.x + CAP*remaining >= MOUTH-PIXEL and pose.vertical[0] <= 144:
            target.setdefault(pose, path)

    def run(self):
        frontier = {self.root: b""}
        for f in range(FIRST+1, END+1):
            following = {}
            try:
                for pose, path in frontier.items():
                    ground = pose.vertical[-1] == 0
                    if pose.x + CAP >= MOUTH:
                        for args, pad in choices(ground, True):
                            self.down(pose, f, path + bytes((pad,)), self.apply(pose, args))
                    for args, pad in choices(ground, False):
                        self.ordinary(self.apply(pose, args), f, path + bytes((pad,)), following)
                if len(following) > WIDTH:
                    raise OverflowError("width limit")
            except OverflowError as error:
                return self.report(False, f, str(error))
            self.layers.append(dict(frame=f, states=len(following)))
            frontier = following
        return self.report(True, None, None)

    def report(self, complete, unfinished, limit):
        return dict(complete=complete, unfinished=unfinished, limit=limit, moves=self.count, layers=self.layers,
                    safe_shallow=[summary(f, pose) for f, (_, pose) in self.safe.items()],
                    first_masks=[dict(frame=f, shove=shove, effects=count)
                                 for (f, shove), count in sorted(self.stop_counts.items())],
                    best_first_masks=[dict(summary(f, move.pose), shove=move.shove, sides=move.sides,
                                           recovery_X=reach / 16, pads=masks(path))
                                      for f, (reach, move, path) in sorted(self.stops.items())],
                    pipe_counts=[dict(frame=f, camera=camera, scroll=scroll, effects=count)
                                 for (f, camera, scroll), count in sorted(self.by_date.items())],
                    same_camera_candidates=len(self.intended), settled_on_pipe=dict(self.settled))


def check_trace(root, trace, pads, resolve):
    pose = root
    for f, pad in enumerate(pads, FIRST + 1):
        ground = pose.vertical[-1] == 0
        after = advance(pose, entry.input_class(pad, ground, ground), resolve)
        ram = trace[f]
        assert after.pose == observed(ram) and after.sides == ram[0x490], (f, after, observed(ram))
        assert after.scroll == ram[0x6ff] and ram[0x6fc] == pad
        pose = after.pose


def replay(search, stock):
    if search.intended:
        date, path = min(search.intended)
    elif search.crossings:
        (_, _, date, _, path), _, _ = search.crossings[0]
    else:
        return None
    plans = {"boundary-down": path}
    if FIRST_CROSSING-1 in search.safe:
        plans["last-safe-sixteenth"] = search.safe[FIRST_CROSSING-1][0][2]
    if search.stops:
        stop = max(search.stops, key=lambda f: (search.stops[f][0], f))
        plans["first-mask"] = search.stops[stop][2]
    cases = {name: tuple(masks(path)) + (carry.RIGHT,) * (END-FIRST-len(path))
             for name, path in plans.items()}
    carry.OUT = OUT
    config = carry.job_for(MOVIE, FIRST, END, cases.items(), ((FIRST, END),))
    assert config["limits"]["max_emulated_frames"] <= 24_000
    rows, receipt = carry.batch("source-final", MOVIE, config, True)
    assert rows.pop("baseline") == {f: stock[f] for f in range(FIRST, END+1)}
    for name, path in plans.items():
        check_trace(search.root, rows[name], path, search.resolve)
    assert rows["boundary-down"][date][0x0e] == 3
    selected = OUT / "source-final/candidates/boundary-down.fm2"
    source = carry.fm2.read_movie(MOVIE)[3]
    after = carry.fm2.read_movie(selected)[3]
    assert source[:FIRST] == after[:FIRST] and source[END:] == after[END:]
    assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(source, after, strict=True))
    assert carry.digest(selected) == receipt["candidates"][selected.name]
    for platform in ("minimal", "offscreen"):
        pin = OUT / f"fceux-boundary-{platform}"
        if not pin.exists():
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(selected), "--out", str(pin),
                            "--start", str(FIRST), "--end", str(ROOM)], cwd=ROOT,
                           env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"),
                           check=False, stdout=sys.stderr)
        if (pin / "validation.json").is_file() and carry.load(pin / "validation.json")["status"] == "complete":
            break
    else:
        raise RuntimeError("No original-start replay finished")
    pinned, sha = carry.pin_samples(selected, pin)
    assert all(pinned[f] == ram for f, ram in rows["boundary-down"].items())
    target = HERE / "candidates/early-vine-boundary-down.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(selected, target)
    saved = pinned[date][0x6ff]
    rewritten = next((f for f in range(date, date+49) if pinned[f][0x750:0x752] == b"\x42\x08"), None)
    return dict(receipt={key: value for key, value in receipt.items() if key != "candidates"},
                witnesses={name: dict(pads=masks(path), event=carry.pose(FIRST+len(path), rows[name][FIRST+len(path)]))
                           for name, path in plans.items()},
                pinned=dict(movie=target.relative_to(HERE).as_posix(), movie_sha256=carry.digest(target),
                            trace_sha256=sha, checked=len(rows["boundary-down"]), saved_scroll=saved,
                            latch=date, rewrite=rewritten, loaded_entrance=pinned[ROOM][0x751],
                            points=[carry.pose(f, pinned[f]) for f in sorted({date-1, date, date+1, date+48, ROOM})]))


def run():
    stock, resolve, proof = restore()
    study = Search(observed(stock[FIRST]), resolve)
    result = study.run()
    return dict(controls=proof, comparison=result, replay=replay(study, stock))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
