#!/usr/bin/env python3
"""Check the first second-strip west side on the fixed dry 4-2 fall."""

from collections import Counter
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "local/experiments/E500"
E496 = HERE.parent / "E496-four-two-adjacent-floor-restarts"
spec = spec_from_file_location("e496", E496 / "restart.py")
floor = module_from_spec(spec)
spec.loader.exec_module(floor)
carry, window, prior = floor.carry, floor.window, floor.prior

FIRST, DEPART, STOP = 6926, 6929, 6938
FLOOR, HOLD, PACE, BRIDGE, SHORE = 6949, 6953, 6971, 6982, 7055
FACEEAST, CAP, B, RB, BOTH = 851*16, 40, 64, 65, 67
MAX_MOVES, MAX_LAYER = 1_000_000, 80_000


def support_rows(row):
    assert [floor.tile(row, x, 144) for x in range(816, 881, 16)] == [0xc0, 0, 0, 0xc0, 0xc1]
    assert all(floor.tile(row, x, 160) == 0 for x in (848, 864))


def bump_state(motion):
    return (0, *motion[1:])


def recover(cam, x, motion):
    states = {}
    for f in range(STOP + 1, PACE + 1):
        raw = B if f == 6939 else BOTH if f == 6940 or FLOOR < f <= HOLD else RB
        motion = prior.trajectory(f > FLOOR, False, motion, raw)
        x += motion[0]
        if f == HOLD:
            gap = x // 16 - cam
        states[f] = x, motion
    return gap, states


def compare_reset(rows, after_recovery=False):
    for f in range(FIRST+1, STOP+1):
        raw = rows[f][0x6FC]
        assert not raw & 128
        x, motion = window.motion(rows[f-1])
        preceding = prior.trajectory(f <= DEPART, False, motion, raw)
        before_contact = x + preceding[0]
        if f < STOP:
            assert before_contact < FACEEAST
            assert rows[f][0x490] == 255
            after = before_contact, preceding
        else:
            assert before_contact >= FACEEAST
            assert (rows[f][0xCE], rows[f][0x490], rows[f][0x785]) == (132, 254, 16)
            after = before_contact - 16, bump_state(preceding)
        assert after == window.motion(rows[f]), f
        assert carry.camera(rows[f]) == before_contact // 16 - 112
    if after_recovery:
        cam = carry.camera(rows[STOP])
        gap, states = recover(cam, *window.motion(rows[STOP]))
        for f, motion in states.items():
            assert motion == window.motion(rows[f]), f
            assert carry.camera(rows[f]) == (cam if f <= HOLD else motion[0] // 16 - gap)


def controls():
    rows, sha = carry.pin_samples(prior.MOVIE, prior.PIN)
    previous = carry.load(prior.E489 / "evidence.json")
    witness = previous["lift_carry"]["pinned"]["changed"]
    assert (sha, carry.digest(prior.MOVIE)) == (witness["trace_sha256"], witness["movie_sha256"])
    new, pinned = floor.original()
    compare_reset(rows)
    joined = {f: rows[f] if f < FLOOR else new[f] for f in range(FIRST, PACE+1)}
    compare_reset(joined, True)
    assert [rows[f][0xCE] for f in range(FIRST, FLOOR+1)] == [
        112,112,112,112,112,113,114,115,118,121,124,128,132,136,140,144,148,152,156,160,164,168,172,176]
    for f in range(FIRST, FLOOR+1):
        support_rows(rows[f])
        assert rows[f][0x754] == 1
    verified = Counter()
    for batch, key in (("opening", "opening"), ("recover", "recovery")):
        path = OUT.parent / "E489" / batch
        proof = carry.load(path / "run.json")
        toolchain = carry.load(floor.ROOT / "toolchain.json")
        assert proof["status"] == "complete" and proof["counters"]["control_replays"] == 1
        assert proof["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        assert proof["hashes_sha256"]["movie"] == previous["root"]["movie_sha256"]
        assert carry.digest(path / "trace.csv") == previous[key]["trace_sha256"] == proof["outputs_sha256"]["trace.csv"]
        tapes = {}
        for name, f, ram in carry.observed(path):
            if f <= FLOOR:
                tapes.setdefault(name, {})[f] = ram
        for tape in tapes.values():
            if tape[FIRST] != rows[FIRST] or tape[DEPART][0x1D] != 2 or tape[STOP][0x785] != 16:
                continue
            if any(tape[f][0x6FC] & 128 or tape[f][0xCE] != rows[f][0xCE] for f in range(FIRST+1, STOP+1)):
                continue
            compare_reset(tape)
            verified[batch] += 1
    return rows, new, dict(e489_trace=sha, e492=pinned, matched_archived_reset_paths=dict(verified),
                           original_support=carry.pose(FIRST, rows[FIRST]), reset=carry.pose(STOP, rows[STOP]))


def search(rows, incumbent):
    @cache
    def transitions(ground, motion):
        choices = window.choices(ground).values()
        return tuple({prior.trajectory(ground, False, motion, p): p for p in reversed(tuple(choices))}.items())

    active = {window.motion(rows[FIRST]): b""}
    states, updates = {}, 0
    for f in range(FIRST + 1, STOP + 1):
        following = {}
        for (x, motion), buttons in active.items():
            for next_motion, raw in transitions(f <= DEPART, motion):
                updates += 1
                end = x + next_motion[0]
                if end + CAP*(STOP-f) < FACEEAST or (f == DEPART and end < 829*16):
                    continue
                if f < STOP:
                    assert end < FACEEAST
                following.setdefault((end, next_motion), buttons + bytes((raw,)))
        active = following
        states[f] = len(active)
        assert states[f] <= MAX_LAYER and updates <= MAX_MOVES

    stops, best, leaders, phases = Counter(), {}, [], {}
    for (x, motion), buttons in active.items():
        cam = x // 16 - 112
        stop = x-16, bump_state(motion)
        assert cam in (739,740)
        gap, forecast = recover(cam, *stop)
        updates += len(forecast)
        pace, last_motion = forecast[PACE]
        stops[cam] += 1
        result = dict(camera=cam, reset_x16=stop[0], reset_motion=stop[1], held_x16=forecast[HOLD][0],
                      last_held_gap=gap, floor_x16=forecast[FLOOR][0], floor_motion=forecast[FLOOR][1],
                      pace_x16=pace, pace_raw=last_motion[0], buttons=list(buttons))
        phases.setdefault((cam, *forecast[FLOOR]), result)
        rank = (gap >= 122, pace, gap, last_motion[0], stop[0], buttons)
        if cam not in best or rank > best[cam][0]:
            best[cam] = rank, result
        if last_motion[0] == 40 and gap >= 122 and (pace, gap) > (carry.x16(incumbent[PACE]), 122):
            leaders.append((rank, result))
    assert updates <= MAX_MOVES
    leaders.sort(reverse=True, key=lambda pair: pair[0])
    return ([r for _,r in leaders[:8]], phases,
            dict(layers=states, moves=updates, stop_motion_states=dict(stops),
                 best={cam:r for cam,(_,r) in best.items()}, eligible=len(leaders)))


def replay(leaders, rows, incumbent):
    if not leaders:
        return None, None
    named = {}
    for (n, leader), launch, duration in product(enumerate(leaders), range(6970, 6975), (15,17)):
        pads = [RB] * (SHORE-FIRST)
        pads[:STOP-FIRST] = leader["buttons"]
        pads[6939-FIRST-1], pads[6940-FIRST-1] = B, BOTH
        pads[6950-FIRST-1:6953-FIRST] = [BOTH] * 4
        for f in range(launch, launch + duration):
            pads[f-FIRST-1] |= 128
        named[f"stop-{n}-j{launch}-a{duration}"] = tuple(map(window.controller_text, pads))
    assert len(named) <= 80
    carry.OUT = OUT
    job = carry.job_for(prior.MOVIE, FIRST, SHORE, named.items(), ((FIRST, SHORE),))
    assert job["limits"]["max_emulated_frames"] <= 17_600
    tapes, receipt = carry.batch("carry", prior.MOVIE, job, True)
    assert tapes.pop("baseline") == {f: rows[f] for f in range(FIRST, SHORE+1)}
    finalists = []
    for name, tape in tapes.items():
        assert tape[FIRST] == rows[FIRST]
        result = leaders[int(name.split("-")[1])]
        assert carry.x16(tape[STOP]) == result["reset_x16"] and carry.camera(tape[STOP]) == result["camera"]
        assert carry.x16(tape[FLOOR]) == result["floor_x16"] and carry.x16(tape[HOLD]) == result["held_x16"]
        x, y, speed, gap, status, _ = prior.mark(tape[SHORE])
        if carry.live(tape[SHORE]) and (y, speed, status) == (176, 40, 0) and gap >= 122:
            finalists.append((x, gap, name, tape))
    proof = None
    if finalists:
        x, gap, name, tape = max(finalists, key=lambda item: item[:3])
        if (x, gap) > (carry.x16(incumbent[SHORE]), 122):
            movie = OUT / "carry/candidates" / f"{name}.fm2"
            assert carry.digest(movie) == receipt["candidates"][movie.name]
            window.OUT, window.FIRST, window.LAST = OUT, FIRST, SHORE
            pinned, sha = window.pin(movie, "approach")
            assert pinned == tape
            retained = HERE / "candidates/earlier-second-strip-reset.fm2"
            retained.parent.mkdir(exist_ok=True)
            shutil.copyfile(movie, retained)
            proof = dict(movie=retained.relative_to(HERE).as_posix(), movie_sha256=carry.digest(retained),
                         trace_sha256=sha, matched_samples=len(pinned),
                         samples={f:carry.pose(f,pinned[f]) for f in (STOP,FLOOR,HOLD,PACE,BRIDGE,SHORE)})
    receipt.pop("candidates")
    return dict(receipt, dry_shores=len(finalists), best_x16=max((x for x, _, _, _ in finalists), default=None)), proof


def onward(phases, row, incumbent, initial):
    originals = {str(i): result for i, result in enumerate(phases.values())}
    phases = {key: str(i) for i, key in enumerate(phases)}
    floor.CHECKS, floor.LAYER_LIMIT = 30_000_000, 250_000
    _, model = floor.exhaustive(phases, incumbent)
    model["distinct_floors"] = len(phases)
    model["best_6971_raw40"] = {
        gap: dict(x16=x, prepared=originals[label], ground_inputs=ground)
        for gap, (x, label, ground) in model["best_6971_raw40"].items()}
    finish, plans = 7059, {}
    leaders = model["best_6971_raw40"]
    fastest_wide = max((g for g in leaders if g > 122), default=None)
    fastest = [g for g in (122, fastest_wide) if g in leaders
               and (g > 122 or leaders[g]["x16"] > initial["best_x16"] - 40*(SHORE-PACE))]
    for gap in fastest:
        p = leaders[gap]
        pads = [RB] * (finish-FIRST)
        pads[:STOP-FIRST] = p["prepared"]["buttons"]
        pads[6939-FIRST-1], pads[6940-FIRST-1] = B, BOTH
        pads[FLOOR-FIRST:PACE-FIRST] = p["ground_inputs"]
        for launch, hold in product(range(6970,6975), (15,17)):
            trial = pads.copy()
            trial[launch-FIRST-1] = RB
            for f in range(launch,launch+hold):
                trial[f-FIRST-1] |= 128
            plans[f"gap{gap}-j{launch}-a{hold}"] = tuple(map(window.controller_text, trial))
        if gap > 122:
            for launch, release in product(range(6972,6975), range(6980,6983)):
                trial = pads.copy()
                for f in (*range(launch,launch+17), *range(6999,7017)):
                    trial[f-FIRST-1] |= 128
                trial[release-FIRST-1] = RB
                plans[f"gap{gap}-j{launch}-r{release}-vine6999"] = tuple(map(window.controller_text, trial))
    assert len(plans) <= 29
    if not plans:
        return dict(model=model, native=None, pinned=None)
    carry.OUT = OUT
    job = carry.job_for(prior.MOVIE, FIRST, finish, plans.items(), ((FIRST, finish),))
    assert job["limits"]["max_emulated_frames"] <= 11_100
    tapes, receipt = carry.batch("refined", prior.MOVIE, job, True)
    baseline = tapes.pop("baseline")
    assert all(baseline[f] == row[f] for f in range(FIRST, SHORE+1))
    results = {}
    for name, tape in tapes.items():
        intended_gap = int(name.split("-")[0].removeprefix("gap"))
        assert carry.x16(tape[STOP]) == leaders[intended_gap]["prepared"]["reset_x16"]
        assert carry.x16(tape[FLOOR]) == leaders[intended_gap]["prepared"]["floor_x16"]
        x, y, speed, gap, status, _ = prior.mark(tape[SHORE])
        if not carry.live(tape[SHORE]) or (y, speed, status) != (176, 40, 0) or gap != intended_gap:
            continue
        vine, piranha = [], []
        for f in range(7000, finish+1):
            for slot in range(6):
                ram = tape[f]
                if not ram[0x0F+slot]:
                    continue
                actor, actor_x = ram[0x16+slot], 256*ram[0x6E+slot]+ram[0x87+slot]
                if actor == 0x2F and actor_x == 1024:
                    vine.append(f)
                elif actor == 0x0D and actor_x == 1352:
                    piranha.append(f)
        results[name] = dict(gap=gap, x16=x, first_vine=min(vine, default=None),
                             first_plant=min(piranha, default=None),
                             ordinary_slots_7059=sum(map(bool, tape[finish][0x0F:0x14])))
    proof = []
    for gap in sorted({r["gap"] for r in results.values()}, reverse=True):
        eligible = [name for name, r in results.items() if r["gap"] == gap]
        winner = max(eligible, key=lambda name: (results[name]["x16"], bool(results[name]["first_vine"]), name))
        movie = OUT / "refined/candidates" / f"{winner}.fm2"
        assert carry.digest(movie) == receipt["candidates"][movie.name]
        window.OUT, window.FIRST, window.LAST = OUT, FIRST, finish
        samples, dig = window.pin(movie, f"gap{gap}")
        assert samples == tapes[winner]
        retained = HERE / "candidates" / f"second-strip-gap{gap}.fm2"
        shutil.copyfile(movie, retained)
        proof.append(dict(name=winner, movie=retained.relative_to(HERE).as_posix(), sha256=carry.digest(retained),
                          trace_sha256=dig, matches=len(samples), **results[winner],
                          points={f:carry.pose(f,samples[f]) for f in (STOP,FLOOR,HOLD,PACE,BRIDGE,SHORE,finish)}))
    receipt.pop("candidates")
    return dict(model=model, native=dict(receipt, results=results), pinned=proof)


def run():
    rows, incumbent, authentic = controls()
    selected, phases, modeled = search(rows, incumbent)
    native, pinned = replay(selected, rows, incumbent)
    refined = onward(phases, rows, incumbent, native) if pinned else None
    return dict(controls=authentic, model=modeled, native=native, pinned=pinned, refined=refined)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
