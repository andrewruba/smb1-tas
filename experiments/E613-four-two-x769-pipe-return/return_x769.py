#!/usr/bin/env python3
"""Measure the stock NES pipe return from E610's X769 camera lock."""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
LOCAL = HERE.parents[1] / "local/experiments"
OUT = LOCAL / "E613"
FIRST, EARLY_END, GATE, LAST, END = 7660, 7670, 7710, 7712, 7940


def load(name, folder, script):
    spec = importlib.util.spec_from_file_location(name, EXP / folder / script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


E610 = "E610-four-two-x769-earlier-roof-turn"
E579 = "E579-four-two-earlier-west-offset-turn"
E574 = "E574-four-two-west-support-return"
roof = load("e610_roof", E610, "turn_x769.py")
older = load("e574_return", E574, "west_support.py")
pace = load("e486_pace", "E486-four-two-late-return-preparation", "preparation.py")
carry, stairs, direct, ordinary = older.carry, older.stairs, older.direct, older.ordinary
return_path = older.return_path
ordinary.MAX_MOVES, ordinary.MAX_WIDTH = 4_000_000, 170_000
pace.MAX_MOVES, pace.MAX_WIDTH = 2_000_000, 100_000
carry.OUT = roof.earlier.OUT = OUT


def support_fields(row):
    return dict(speed=carry.signed(row[0x57]), cache=row[0x700], facing=row[0x33],
                moving=row[0x45], force=row[0x705], timer=row[0x783],
                running_speed=row[0x703], previous_ab=row[0x0d], vertical_carry=row[0x416],
                side_timer=row[0x785], collision=row[0x490])


def room(row, camera):
    return (carry.live(row) and carry.camera(row) == camera and row[0x6d6] == 6
            and row[0x723] == row[0x754] == 1 and not any(row[0x0f:0x15]))


def controls(tile):
    sources = {
        E610: ("x769-roof-return", "fceux-support-7660-minimal", "evidence.json", 769),
        E579: ("earlier-offset-return", "fceux-earlier-offset-return", "return-evidence.json", 770),
        E574: ("retuned-return", "fceux-earlier-left-support", "evidence.json", 770),
    }
    reference = carry.fm2.read_movie(direct.SOURCE)[3][:7161]
    tapes, histories, proofs = {}, {}, {}
    for directory, (name, archive, evidence, camera) in sources.items():
        movie = EXP / directory / "candidates" / f"{name}.fm2"
        tape, digest = carry.pin_samples(movie, LOCAL / directory[:4] / archive)
        proof = carry.load(EXP / directory / evidence)
        quote = proof["physical"]["pinned"] if camera == 769 else proof["pinned"]
        movie_hash = carry.digest(movie)
        assert (movie_hash, digest) == (quote.get("movie_sha256", quote.get("sha256")), quote["trace_sha256"])
        assert carry.fm2.read_movie(movie)[3][:7161] == reference
        if camera == 769:
            source = tape[7161]
            assert (source[0x0e], source[0x6ff], source[0x750], source[0x751]) == (3, 0, 47, 0)
        assert all(room(tape[f], camera) for f in range(FIRST, LAST))
        state = stairs.pose(tape[FIRST])
        assert (state.y, state.state, state.motion[0], state.motion[2:5], state.sides) == (128, 0, -24, (24, 3, 2), 3)
        for f in range(FIRST+1, LAST+1):
            assert stairs.wall.step(stairs.pose(tape[f-1]), tape[f][0x6fc]) == stairs.pose(tape[f]), f
        for f in (FIRST, LAST):
            bank = tape[f][0x5d0:0x6a0]
            for x in range(800, 960, 16):
                for y in (64, 160, 176):
                    assert bank[(x//16 & 15) + y-32] == tile(x, y), (x, y)
        assert roof.ready(tape[LAST], 3) and return_path.mouth(stairs.pose(tape[LAST]), tile)
        assert roof.ready(tape[7933], 8)
        feet = first_left(tape, LAST)
        key = directory[:4]
        histories[key], tapes[key] = movie, tape
        proofs[key] = dict(movie_sha256=movie_hash, trace_sha256=digest, camera=camera,
                           support=carry.pose(FIRST, tape[FIRST]), fields=support_fields(tape[FIRST]),
                           first_left=feet, gate=carry.pose(GATE, tape[GATE]))
    return histories, tapes, proofs


def first_left(tape, last):
    return next(f for f in range(FIRST+1, last+1) if direct.on_pipe(stairs.pose(tape[f]), 800))


def bracket(tile, tapes):
    choices = pace.scalar_moves()
    coverage = pace.check_opening_probes({name: (FIRST, tape) for name, tape in tapes.items()}, tile, choices)
    results = {}
    for date in (GATE, GATE+1):
        pace.DEADLINE, pace.INCUMBENT = date, int(817.5*16)-24
        tail, checks = pace.correction_tail(choices, date-FIRST)
        bounds = {}
        for name, tape in tapes.items():
            state = stairs.pose(tape[FIRST])
            record = pace.horizontal_bound(FIRST, state.x, state.motion, False, tail)
            assert record["best"] is not None
            record["free_acceleration_x"] = (state.x + ordinary.allowance(state.motion[0], date-FIRST))/16
            record["ordinary_x"] = record["best"]["projected_x16_on_7710"]/16
            record["corrected_x"] = record["with_first_correction_after_7670_x16"]/16
            bounds[name] = record
        results[date] = dict(scalar_checks=checks, bounds=bounds)
    return dict(coverage=coverage, dates=results)


class Return(older.Return):
    def __init__(self, start, tile):
        super().__init__(start, tile)
        self.early_feet = {}

    def flight(self, target, after, f, path, held, route):
        if direct.on_pipe(after, ordinary.LEFT_PIPE) and after.sides == 3 and f <= GATE:
            rank = after.x, path
            if f not in self.early_feet or rank < self.early_feet[f]:
                self.early_feet[f] = rank
        super().flight(target, after, f, path, held, route)

    def cross_middle(self, target, before, f, path, wait):
        if wait <= 8 and not before.previous_a:
            choices = (64, 65, 66, 67) if wait <= 2 else (direct.LEFT,)
            for pad in choices:
                route = "middle-air-one" if pad == direct.LEFT else "middle"
                jump = pad | direct.A
                after = self.step(before, jump)
                self.flight(target, after, f, path + bytes((jump,)), 1, route)
        after = self.step(before, direct.LEFT)
        next_path = path + bytes((direct.LEFT,))
        if direct.on_pipe(after, ordinary.MIDDLE_PIPE):
            if self.passes(after, f):
                target.setdefault((after, 0, "middle-supported", min(9, wait + 1)), next_path)
        else:
            self.flight(target, after, f, next_path, 0, "middle")

    def continue_flight(self, target, before, f, path, held, route):
        if route not in ("middle-air-one", "middle-air-two"):
            return super().continue_flight(target, before, f, path, held, route)
        next_route = "middle-air-two" if route == "middle-air-one" else "middle"
        for pad in (64, 65, 66, 67):
            destination = next_route if pad == direct.LEFT else "middle"
            after = self.step(before, pad)
            self.flight(target, after, f, path+bytes((pad,)), 0, destination)
            if 0 < held < 5:
                pad |= direct.A
                after = self.step(before, pad)
                self.flight(target, after, f, path+bytes((pad,)), held+1, destination)

def state_after(start, path):
    rows, state = {}, start
    for f, pad in enumerate(path, FIRST+1):
        state = stairs.wall.step(state, pad)
        rows[f] = state
    return rows


def screen(tile, original):
    start = stairs.pose(original[FIRST])
    search = Return(start, tile)
    report = search.run()
    feet = []
    for f, (x, path) in sorted(search.early_feet.items()):
        path += bytes([direct.LEFT])*(LAST-1-f) + bytes([direct.DOWN])
        states = state_after(start, path)
        if return_path.mouth(states[LAST], tile):
            feet.append((f, states[GATE].x, states[LAST].x, path))
    contenders = [(date, gate, x, path) for date, gate, x, path in search.ranks.values()]
    if search.grounded:
        date, gate, x, _, path = search.grounded
        contenders.append((date, gate, x, path))
    if feet:
        contenders.append((LAST, *min(feet)[1:]))
    ranked = []
    for date, gate, x, path in contenders:
        states = state_after(start, path)
        first = next(f for f in states if direct.on_pipe(states[f], 800))
        ranked.append((date, gate, first, x, path))
    actual = LAST, carry.x16(original[GATE]), first_left(original, LAST), carry.x16(original[LAST])
    chosen = min(ranked, default=None)
    def describe(trial):
        date, gate, first, x, path = trial
        return dict(latch=date, x_on_7710=gate/16, first_left=first, latch_x=x/16,
                    pads=list(map(direct.mask, path)))
    result = dict(report, earliest_feet={f: x/16 for f, (x, _) in sorted(search.early_feet.items())},
                  best=describe(chosen) if chosen else None, control_rank=actual)
    return result, chosen if chosen and chosen[:4]<actual else None


def verify(movie, source, candidate, play):
    if candidate is None:
        return None
    date, gate, start_left, x, path = candidate
    pads = tuple(map(direct.mask, path))
    label = "x769-return-retune"
    plans = [(label, pads)]
    if date == LAST:
        early = pads[:-2] + (direct.mask(direct.DOWN), pads[-1])
        plans.append(("early-down", early))
    job = carry.job_for(movie, FIRST, date, plans, ((FIRST, date),))
    assert job["limits"]["max_emulated_frames"] <= 10_000
    rows, receipt = carry.batch("x769-return-boundary", movie, job, play)
    assert all(source[f] == raw for f, raw in rows["baseline"].items())
    verified = rows[label]
    for f, pad in enumerate(path, FIRST+1):
        assert room(verified[f-1], 769)
        assert verified[f][0x6fc] == pad
        assert stairs.wall.step(stairs.pose(verified[f-1]), pad) == stairs.pose(verified[f])
    assert (carry.x16(verified[GATE]), carry.x16(verified[date]), first_left(verified, date)) == (gate, x, start_left)
    assert next(f for f, raw in verified.items() if roof.ready(raw, 3)) == date
    boundary = None
    if "early-down" in rows:
        check = rows["early-down"]
        assert all(check[f] == verified[f] for f in range(FIRST, GATE+1))
        assert check[GATE+1][0x6fc] == direct.DOWN and room(check[GATE+1], 769)
        assert not return_path.mouth(stairs.pose(check[GATE+1]), return_path.terrain()[0])
        assert roof.ready(check[LAST], 3)
        boundary = [carry.pose(f, check[f]) for f in (GATE+1, LAST)]
    native = OUT / receipt["batch"] / "candidates" / f"{label}.fm2"
    assert carry.digest(native) == receipt["candidates"][native.name]
    old, new = (carry.fm2.read_movie(p)[3] for p in (movie, native))
    assert old[:FIRST] == new[:FIRST] and old[date:] == new[date:]
    assert all(a[::2] == b[::2] for a, b in zip(old, new, strict=True))
    pinned, digest = roof.earlier.original_start(native, label, 7161, END, play)
    assert all(pinned[f] == r for f, r in verified.items())
    assert all(pinned[f][0x750:0x752] == bytes((47, 0)) for f in range(7161, 7237))
    playable = next(f for f, raw in pinned.items() if roof.ready(raw, 8))
    kept = HERE / "candidates" / native.name
    if play and not kept.exists():
        kept.parent.mkdir(exist_ok=True)
        shutil.copyfile(native, kept)
    assert carry.digest(kept) == carry.digest(native)
    return dict(movie=kept.relative_to(HERE).as_posix(), sha256=carry.digest(kept), trace_sha256=digest,
                samples=len(verified), native_advances=receipt["advances"],
                native_trace_sha256=receipt["trace_sha256"], early_down=boundary,
                frame_7710=carry.pose(GATE, pinned[GATE]), first_left=carry.pose(start_left, pinned[start_left]),
                world_eight=date, playable_8_1=playable,
                changed_frames=[f for f, (a, b) in enumerate(zip(old, new, strict=True), 1) if a != b])


def adjacent(bounds, play):
    tape, tile, _ = roof.authenticate()
    roof.DATES[7628] = (7656, 15179)
    report, candidate = roof.screen(tape, tile, 7628)
    x = report["best_x"]
    favorable = ({f: x + ordinary.allowance(-24, f-7656)/16 for f in (GATE, GATE+1)}
                 if candidate else None)
    improves = bool(favorable and any(x < bounds[f]["bounds"]["E610"]["ordinary_x"]
                                     for f, x in favorable.items()))
    if improves:
        roof.HERE = HERE
        roof.REFERENCES[7656] = ("E554-four-two-7656-pipe-return", "middle-7713.fm2", "fceux-middle")
    return dict(search=report, favorable=favorable,
                pinned=roof.options([candidate], tape, play) if improves else None)


def run(play):
    tile, geometry = return_path.terrain()
    movies, tapes, proof = controls(tile)
    bounded = bracket(tile, tapes)
    ordered, candidate = screen(tile, tapes["E610"])
    native = verify(movies["E610"], tapes["E610"], candidate, play)
    other = adjacent(bounded["dates"], play) if not native or native["world_eight"] > 7711 else None
    return dict(terrain_sha256=geometry, controls=proof, bounds=bounded, ordered=ordered,
                native=native, adjacent=other)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    print(json.dumps(run(args.play), indent=2))
