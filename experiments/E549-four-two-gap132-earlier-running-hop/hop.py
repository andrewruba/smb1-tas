#!/usr/bin/env python3
"""Compare earlier running takeoffs with the real gap-132 camera hold."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXP = HERE.parent
OUT = ROOT / "local/experiments/E549"
E436 = EXP / "E436-four-two-walking-cap-force"
E466 = EXP / "E466-four-two-gap-132-lift-edge"
ARCHIVE = OUT.parent / "E436/replay-001"
PARENTS = ("earlier-jump", "three-coasts-earlier-jump", "six-coasts-earlier-jump")
FIRST, HELD, CAP_DATE, BRIDGE, END = 6944, 6947, 6964, 6982, 7054
RB, A, GAP = 65, 128, 132

sys.path.insert(0, str(E466))
import edge

window, physics = edge.window, edge.physics
spec = spec_from_file_location("e549_carry", EXP / "E320-four-two-fast-release-source/carry.py")
carry = module_from_spec(spec)
spec.loader.exec_module(carry)
GROUND = tuple(window.choices(True).items())
LAUNCH = tuple(window.choices(False).items())


def controls():
    e436 = carry.load(E436 / "evidence.json")["variants"]
    refs, proof = {}, {}
    for name in PARENTS:
        movie = ARCHIVE / f"{name}.fm2"
        rows, sha = carry.pin_samples(movie, ARCHIVE / name)
        assert (carry.digest(movie), sha) == (e436[name]["movie_sha256"], e436[name]["trace_sha256"])
        original = {f: rows[f] for f in range(FIRST, END+1)}
        fixed = {f: original[f][0x6fc] for f in range(FIRST+1, CAP_DATE+1)}
        observed = edge.dry(window.motion(original[FIRST]), fixed)
        assert all(observed[f] == window.motion(original[f]) for f in observed)
        assert (carry.camera(original[HELD]), original[HELD][0x785], original[FIRST][0xce]) == (680, 1, 112)
        assert all(original[f][0x490] == 255 and not original[f][0x723] for f in observed)
        refs[name] = movie, original
        proof[name] = dict(movie_sha256=carry.digest(movie), trace_sha256=sha,
                           floor=carry.pose(FIRST, original[FIRST]), held=carry.pose(HELD, original[HELD]),
                           capped=carry.pose(CAP_DATE, original[CAP_DATE]))
    stock = E466 / "candidates/edge-tap-6987.fm2"
    shore, sha = carry.pin_samples(stock, OUT.parent / "E466/fceux-edge-tap-6987")
    quote = carry.load(E466 / "evidence.json")["variants"]["edge-tap-6987"]
    assert (carry.digest(stock), sha) == (quote["movie_sha256"], quote["trace_sha256"])
    assert all(shore[f] == refs[PARENTS[-1]][1][f] for f in range(FIRST, 6987))
    return refs, shore, proof | {"dry_shore": dict(movie_sha256=carry.digest(stock), trace_sha256=sha)}


def projection(motion, start, end=CAP_DATE):
    x = 0
    for _ in range(start, end+1):
        motion = physics.step(motion, *physics.input_class(RB, False, False))
        x += motion[0]
    return x, motion[0]


class Compare:
    def __init__(self):
        self.checks = 0

    @cache
    def airborne(self, motion, start):
        self.checks += CAP_DATE-start+1
        return projection(motion, start)

    def prepare(self, pinned):
        start = window.motion(pinned[FIRST])
        states = {start: ()}
        leaders, sizes = {}, {}
        before = self.checks
        for frame in range(FIRST+1, 6952):
            next_ground = {}
            for (x, motion), path in states.items():
                if frame > HELD and motion[2] >= 25:
                    gravity = 28 if motion[2] >= 28 else 25
                    for args, pad in LAUNCH:
                        after = physics.step(motion, *args)
                        self.checks += 1
                        dx, raw = self.airborne(after, frame+1)
                        inputs = path + (pad | A,)
                        label = (frame, gravity)
                        edits = sum(pad != pinned[f][0x6fc] for f, pad in enumerate(inputs, FIRST+1))
                        rank = (-(x+after[0]+dx), -raw, edits, inputs)
                        if label not in leaders or rank < leaders[label]:
                            leaders[label] = rank
                if frame == 6951:
                    continue
                for args, pad in GROUND:
                    after = physics.step(motion, *args)
                    self.checks += 1
                    end = x + after[0]
                    if after[0] < 0 or (frame == HELD and end//16 < 680+GAP):
                        continue
                    next_ground.setdefault((end, after), path + (pad,))
            assert self.checks <= 3_000_000 and len(next_ground) <= 100_000
            sizes[frame] = len(next_ground)
            states = next_ground
        report = {f"{launch}-{arc}": dict(x16=-x, raw=-raw, path=[window.controller_text(p) for p in path])
                  for (launch, arc), (x, raw, _, path) in leaders.items()}
        return leaders, dict(moves=self.checks-before, widths=sizes, options=report)


def shore_info(tape):
    shore = next((f for f in range(7000, END+1) if tape[f][0xce] == 176 and tape[f][0x1d] == 0
                  and carry.live(tape[f]) and carry.x16(tape[f]) >= 996*16), None)
    min_gap = min(carry.x16(tape[f])//16-carry.camera(tape[f]) for f in range(HELD, END+1))
    bridge, end = (carry.pose(f, tape[f]) for f in (BRIDGE, END))
    return dict(bridge=bridge, shore=carry.pose(shore, tape[shore]) if shore else None,
                end=end, min_integer_gap=min_gap)


def schedules(selected):
    for label, (_, _, _, inputs) in selected:
        first_a = FIRST+len(inputs)
        for hold, edge_tap in product((1, 3), (6986, 6987, 6988)):
            pads = list(inputs) + [RB]*(END-first_a)
            for f in range(first_a+1, first_a+hold):
                pads[f-FIRST-1] |= A
            pads[edge_tap-FIRST-1] |= A
            yield f"{label}-a{hold}-edge{edge_tap}", tuple(map(window.controller_text, pads))


def native(world, leaders, shore):
    ranked = []
    for name, states in leaders.items():
        ranked.extend((rank, name, date, arc) for (date, arc), rank in states.items()
                      if (name != PARENTS[-1] or date != 6951))
    selected = {}
    for rank, name, date, arc in sorted(ranked, key=lambda row: (row[0], row[1], row[2], row[3])):
        selected.setdefault(date, (name, arc, rank))
    chosen = [(name, f"{date}-{arc}", rank) for date, (name, arc, rank) in sorted(selected.items())]
    for rank, name, date, arc in sorted(ranked):
        row = (name, f"{date}-{arc}", rank)
        if len(chosen) >= 6:
            break
        if row not in chosen:
            chosen.append(row)

    carry.OUT = OUT
    outcomes, advances, trials = {}, 0, 0
    for name in dict.fromkeys(row[0] for row in chosen):
        movie, original = world[name]
        picks = [(label, rank) for group, label, rank in chosen if group == name]
        plans = dict(schedules(picks))
        batch_name = f"dry-shore-{name}"
        config = carry.job_for(movie, FIRST, END, plans.items(), ((FIRST, END),))
        assert advances + config["limits"]["max_emulated_frames"] <= 50_000
        data, receipt = carry.batch(batch_name, movie, config, True)
        assert data.pop("baseline") == original
        advances += receipt["advances"]
        trials += len(data)
        for label, tape in data.items():
            result = shore_info(tape)
            outcomes[batch_name, label] = result, tape, receipt["candidates"][f"{label}.fm2"]
    assert trials <= 36
    baseline = shore_info({f: shore[f] for f in range(FIRST, END+1)})
    ranked = sorted(((-stats["end"]["x"], stats["shore"]["frame"], group, label)
                     for (group, label), (stats, tape, _) in outcomes.items()
                     if stats["shore"] and stats["min_integer_gap"] >= GAP and carry.live(tape[END])
                     and stats["end"]["speed"] == 40), key=lambda rank: rank)
    best = [dict(outcomes[group, label][0], batch=group, case=label)
            for _, _, group, label in ranked[:6]]
    result = dict(trials=trials, advances=advances, at_pace=len(ranked), comparison=baseline, best_native=best)
    if not ranked:
        return result
    _, _, batch_name, case = ranked[0]
    stats, tape, digest = outcomes[batch_name, case]
    if stats["end"]["x"] <= baseline["end"]["x"] and stats["shore"]["frame"] >= baseline["shore"]["frame"]:
        return result

    movie = OUT / batch_name / "candidates" / f"{case}.fm2"
    assert carry.digest(movie) == digest
    window.OUT, window.FIRST, window.LAST = OUT, FIRST, END
    pinned, sha = window.pin(movie, "earlier-wide-running")
    assert pinned == tape
    kept = HERE / "candidates/earlier-wide-running.fm2"
    kept.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, kept)
    return result | {"pinned": dict(stats, movie=kept.relative_to(HERE).as_posix(), movie_sha256=digest,
                                    trace_sha256=sha, matched=len(pinned), batch=batch_name, case=case)}


def run():
    world, shore, proof = controls()
    comparison = Compare()
    leaders, details = {}, {}
    for name, (_, pinned) in world.items():
        leaders[name], details[name] = comparison.prepare(pinned)
    return dict(controls=proof, comparison=details, total_model_moves=comparison.checks,
                native=native(world, leaders, shore))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
