#!/usr/bin/env python3
"""Retune the stock NES return from E569's observed pipe footing."""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "local/experiments/E574"
E569 = HERE.parent / "E569-four-two-sixteenth-roof-release"
E518 = HERE.parent / "E518-four-two-early-high-pipe-chain"
MOVIE = E569 / "candidates/west-7632-support.fm2"
FIRST, SUPPORT, GATE, LAST, END = 7653, 7660, 7710, 7712, 7714
PLAYABLE, LEFT = 7940, 2

spec = spec_from_file_location("e574_return", HERE.parent /
                              "E554-four-two-7656-pipe-return/return_from_support.py")
ordinary = module_from_spec(spec)
spec.loader.exec_module(ordinary)
carry, direct, return_path, stairs, window = (
    ordinary.carry, ordinary.direct, ordinary.return_path, ordinary.stairs, ordinary.window
)
ordinary.FIRST, ordinary.STEER_END, ordinary.LAUNCH_END = SUPPORT, 7672, 7672
ordinary.LAST, ordinary.MAX_MOVES, ordinary.MAX_WIDTH = LAST, 2_500_000, 150_000


def controls():
    tile, terrain_hash = return_path.terrain()
    quote = carry.load(E569 / "evidence.json")["pinned"]["best-support"]
    rows, sha = carry.pin_samples(MOVIE, OUT.parent / "E569/fceux-west-7632-support-minimal")
    assert (sha, carry.digest(MOVIE)) == (quote["trace_sha256"], quote["movie_sha256"])
    assert carry.fm2.read_movie(MOVIE)[3][:7161] == carry.fm2.read_movie(direct.SOURCE)[3][:7161]
    assert all(direct.same_room(rows[f]) for f in range(FIRST, LAST))
    assert return_path.trim.world_eight(rows[LAST]) and rows[LAST][0x0e] == 3
    at = stairs.pose(rows[SUPPORT])
    assert (at.x, at.y, at.motion[:2], at.state) == (14979, 128, (-24, 16), 0)
    for f in range(FIRST+1, LAST+1):
        old, new = rows[f-1], rows[f]
        assert stairs.wall.step(stairs.pose(old), new[0x6fc]) == stairs.pose(new), f
        assert carry.x16(new) - carry.x16(old) == carry.signed(new[0x57]), f
    incumbent = E518 / "candidates/third-high-pipe-repaired-suffix.fm2"
    earlier, baseline_sha = carry.pin_samples(incumbent, OUT.parent / "E518/fceux-repaired-minimal")
    assert (earlier[GATE][0x0e], earlier[GATE+1][0x0e]) == (8, 3)
    assert return_path.trim.world_eight(earlier[GATE+1])
    return tile, rows, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=sha,
                           dry_geometry_sha256=terrain_hash, ordered_updates=LAST-FIRST,
                           parent=[carry.pose(f, rows[f]) for f in (SUPPORT, GATE, GATE+1, LAST)],
                           incumbent_trace_sha256=baseline_sha,
                           incumbent=[carry.pose(f, earlier[f]) for f in (GATE, GATE+1)])


def phase_inputs(rows):
    variants = {}
    for coasts in range(SUPPORT-FIRST+1):
        start = stairs.pose(rows[FIRST])
        pads = []
        for f in range(FIRST+1, SUPPORT+1):
            raw = rows[f][0x6fc] & ~LEFT
            if f <= SUPPORT-coasts:
                raw |= LEFT
            start = stairs.wall.step(start, raw)
            measured = stairs.pose(rows[f])
            assert start._replace(motion=(start.motion[0], measured.motion[1], *start.motion[2:])) == measured
            assert start.motion[0] == -24
            pads.append(raw)
        variants[start.motion[1]] = start, bytes(pads)
    assert len(variants) == 8
    assert variants[16][1] == bytes(rows[f][0x6fc] for f in range(FIRST+1,SUPPORT+1))
    return variants


def first_left_support(rows, entry):
    return next(f for f in range(SUPPORT + 1, entry + 1)
                if direct.on_pipe(stairs.pose(rows[f]), ordinary.LEFT_PIPE))


def verify_phases(rows, phases):
    carry.OUT = OUT
    named = [(f"force-{force}", tuple(map(direct.mask, pads)))
             for force, (_, pads) in sorted(phases.items())]
    job = carry.job_for(MOVIE, FIRST, SUPPORT, named, ((FIRST, SUPPORT),))
    assert job["limits"]["max_emulated_frames"] <= 8_000
    samples, receipt = carry.batch("fall-phases", MOVIE, job, True)
    assert all(rows[f] == ram for f, ram in samples["baseline"].items())
    verified = {}
    for force, (target, pads) in sorted(phases.items()):
        tape = samples[f"force-{force}"]
        assert tape[FIRST] == rows[FIRST]
        for f, pad in enumerate(pads, FIRST+1):
            assert direct.same_room(tape[f]) and tape[f][0x6fc] == pad
            assert stairs.wall.step(stairs.pose(tape[f-1]), pad) == stairs.pose(tape[f]), (force, f)
        assert stairs.pose(tape[SUPPORT]) == target
        verified[force] = carry.pose(SUPPORT, tape[SUPPORT])
    return dict(advances=receipt["advances"], trace_sha256=receipt["trace_sha256"], states=verified)


class Return(ordinary.Search):
    def __init__(self, pose, tile):
        super().__init__(pose, tile)
        self.ranks = {}
        self.grounded = None

    def ground_approach(self, after, path, route):
        if not direct.on_pipe(after, ordinary.LEFT_PIPE) or after.motion[0] != -40:
            return
        follow = (direct.LEFT, direct.DOWN)
        walking = self.step(after, follow[0])
        finish = self.step(walking, follow[1])
        if walking.sides != 3 or finish.sides != 3 or not return_path.mouth(finish, self.tile):
            return
        rank = LAST, after.x, finish.x, route, path + bytes(follow)
        if self.grounded is None or rank < self.grounded:
            self.grounded = rank

    def down(self, before, f, path, route):
        pads = (direct.DOWN,) if before.state == 0 else (direct.DOWN, direct.DOWN | LEFT)
        for pad in pads:
            after = self.step(before, pad)
            if after.sides != 3:
                continue
            if direct.on_pipe(after, ordinary.LEFT_PIPE):
                nearest = self.closest.get(f)
                if nearest is None or after.x < nearest.x:
                    self.closest[f] = after
            if not return_path.mouth(after, self.tile):
                if f == GATE:
                    self.ground_approach(after, path + bytes((pad,)), route)
                continue
            # With no side reset, the previous signed speed equals the
            # last displacement. Recover the 7710 position on late latches.
            gate = after.x if f == GATE else before.x
            if f == GATE+2:
                gate -= before.motion[0]
            self.entries[(route, f)] += 1
            inputs = path + bytes((pad,))
            rank = f, gate, after.x, inputs
            if route not in self.ranks or rank < self.ranks[route]:
                self.ranks[route] = rank
                self.best[route] = f, after.x, inputs


def screen(tile, phases):
    checks, choices, grounded = {}, [], []
    for force, (root, _) in sorted(phases.items()):
        trial = Return(root, tile)
        report = trial.run()
        entries = {}
        for route, (entry, gate, x, pads) in trial.ranks.items():
            entries[route] = dict(entry=entry, x_on_7710=gate/16, latch_x=x/16)
            choices.append((entry, gate, x, force, route, pads))
        checks[force] = dict(moves=report["moves"], cutoff=report["limit"], unfinished=report["unfinished"],
                             peak=max((g+a for _,g,a in report["widths"]), default=0),
                             entries=report["entries"], westmost=report["westmost_on_left_pipe"], leaders=entries)
        if trial.grounded:
            entry, gate, x, route, pads = trial.grounded
            grounded.append((entry, gate, x, force, route, pads))
    return min(choices, default=None), min(grounded, default=None), checks


def verify(leader, rows, phases):
    date, gate, x, force, route, path = leader
    carry.OUT = OUT
    early = phases[force][1]
    suffix = early + path + bytes(rows[f][0x6fc] for f in range(date+1, END+1))
    masks = tuple(map(direct.mask, suffix))
    label = "earlier-left-support"
    job = carry.job_for(MOVIE, FIRST, END, [(label, masks)], ((FIRST, END),))
    assert job["limits"]["max_emulated_frames"] <= 8_000
    samples, receipt = carry.batch(label, MOVIE, job, True)
    assert all(rows[f] == ram for f,ram in samples["baseline"].items())
    verified = samples[label]
    assert stairs.pose(verified[SUPPORT]) == phases[force][0]
    for f in range(FIRST+1,date+1):
        assert direct.same_room(verified[f-1])
        assert stairs.wall.step(stairs.pose(verified[f-1]), verified[f][0x6fc]) == stairs.pose(verified[f])
    assert carry.x16(verified[GATE]) == gate and carry.x16(verified[date]) == x
    assert next(f for f,r in verified.items() if r[0xe] == 3) == date
    assert return_path.trim.world_eight(verified[date])
    path_movie = OUT / receipt["batch"] / "candidates" / f"{label}.fm2"
    assert carry.digest(path_movie) == receipt["candidates"][path_movie.name]
    control = carry.fm2.read_movie(MOVIE)[3]
    edits = carry.fm2.read_movie(path_movie)[3]
    assert control[:FIRST] == edits[:FIRST] and control[date:] == edits[date:]
    assert all((a[0],a[2]) == (b[0],b[2]) for a,b in zip(control,edits,strict=True))
    window.OUT, window.FIRST, window.LAST = OUT, FIRST, PLAYABLE
    pinned, sha = window.pin(path_movie, label)
    assert all(pinned[f] == r for f,r in verified.items())
    playable = next(f for f,r in pinned.items() if f > date and r[0xe] == 8 and return_path.trim.world_eight(r))
    kept = HERE / "candidates" / "retuned-return.fm2"
    kept.parent.mkdir(exist_ok=True)
    shutil.copyfile(path_movie, kept)
    return dict(movie=kept.relative_to(HERE).as_posix(), movie_sha256=carry.digest(kept),
                trace_sha256=sha, native_trace_sha256=receipt["trace_sha256"],
                exact_samples=len(verified), playable_8_1=playable, force=force, way=route,
                first_left_support=first_left_support(pinned, date),
                changed_frames=[f for f, (a, b) in enumerate(zip(control, edits, strict=True), 1) if a != b],
                points=[carry.pose(f,pinned[f]) for f in sorted({SUPPORT,GATE,GATE+1,date,playable})])


def describe(leader):
    date, gate, x, force, route, pads = leader
    return dict(entry=date, x_on_7710=gate/16, latch_x=x/16, force=force, way=route,
                return_inputs=list(map(direct.mask,pads)))


def run():
    tile, rows, proof = controls()
    proof["parent_first_left_support"] = first_left_support(rows, LAST)
    phases = phase_inputs(rows)
    physical_phases = verify_phases(rows, phases)
    best, grounded, checks = screen(tile, phases)
    root = stairs.pose(rows[SUPPORT])
    bound = {f:(root.x + ordinary.allowance(root.motion[0], f-SUPPORT))/16 for f in range(GATE,LAST+1)}
    result = dict(controls=proof, projections=bound, physical_phases=physical_phases,
                  fall_inputs={force:list(map(direct.mask,pads)) for force,(_,pads) in sorted(phases.items())},
                  comparisons=checks)
    parent = LAST, carry.x16(rows[GATE]), carry.x16(rows[LAST])
    if best:
        result["leader"] = describe(best)
    if grounded:
        result["grounded_leader"] = describe(grounded)
    if grounded and grounded[:3] <= parent and (not best or grounded[:3] <= best[:3]):
        report = verify(grounded, rows, phases)
        assert report["first_left_support"] <= GATE
        result["pinned"] = report
    elif best and best[:3] < parent:
        result["pinned"] = verify(best, rows, phases)
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
