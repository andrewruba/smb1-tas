#!/usr/bin/env python3
"""Replay a stock NES World 8 room carry from two authenticated source entries."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent
OUT = ROOT / "local/experiments/E560"
E122 = EXP / "E122-four-two-facing-clip-exit"
E518 = EXP / "E518-four-two-early-high-pipe-chain"
E551 = EXP / "E551-four-two-gap132-precrest-force"
E558 = EXP / "E558-four-two-gap132-source-force"
FINISH, DONOR_START, DONOR_END = 7940, 7236, 7714
PHASE_DELTA = 6
PHASE_FIRST, PHASE_END = 7257+PHASE_DELTA, 7332+PHASE_DELTA
PADS = ("........", "R.......", ".L......", "RL......", "......B.", "R.....B.", ".L....B.", "RL....B.")
A = 128

sys.path.insert(0, str(EXP / "E552-four-two-gap133-vine-source"))
import source
from source import carry, observe


def eights(ram):
    return tuple(ram[address] for address in (0x75f, 0x75c, 0x770, 0x772, 0x0e, 0x750, 0x751))


def world_eight(ram):
    return eights(ram) == (7, 0, 1, 3, 3, 48, 0)


def eight_one(ram):
    return eights(ram) == (7, 0, 1, 3, 8, 48, 0)


def ready(ram):
    return eights(ram) == (3, 1, 1, 3, 8, 47, 0)


def grounded(ram, y):
    return ready(ram) and (ram[0x1d], ram[0xce], ram[0x9f]) == (0, y, 0)


def controls():
    earlier = carry.load(E558 / "evidence.json")["pinned"]
    later = carry.load(E551 / "evidence.json")["vine"]["entry"]["retained"]
    data = {"E558": (E558 / earlier["path"], earlier, "fceux-capped-force-entry-offscreen", 7167, 7242),
            "E551": (E551 / later["movie"], later, "fceux-precrest-one-row-entry-offscreen", 7168, 7243)}
    roots, proof = {}, {}
    for name, (movie, pinned, archive, latch, first) in data.items():
        rows, sha = carry.pin_samples(movie, OUT.parent / name / archive)
        assert (carry.digest(movie), sha) == (pinned["movie_sha256"], pinned["trace_sha256"])
        assert first == pinned["intended_room"]
        for f in range(latch, latch+49):
            assert rows[f][0x0e] == 3 and rows[f][0x6ff] == 0 and carry.camera(rows[f]) == 1216
            assert rows[f][0x750:0x752] == bytes((47, 0))
        assert not ready(rows[first-1]) and grounded(rows[first], 176)
        assert (carry.x16(rows[first]), rows[first][0x57], rows[first][0x705], carry.camera(rows[first])) == (384, 0, 0, 0)
        roots[name] = (movie, rows, first, latch)
        proof[name] = dict(first_ready=observe(first, rows[first]), interval=rows[first][0x77f], trace_sha256=sha,
                           movie_sha256=carry.digest(movie))
    assert all(carry.digest(source.GAME_DIR / p) == h for p, h in source.GAME_SOURCE.items())
    return roots, proof


def pads(movie):
    _, lines, indices, _ = carry.fm2.read_movie(movie)
    return {f: lines[index].split(b"|")[2].decode("ascii") for f, index in enumerate(indices, 1)}


def donors():
    e122 = carry.load(E122 / "evidence.json")["world_eight_replay"]
    e518 = carry.load(E518 / "evidence.json")["force_matched_suffix"]
    theaters = {"E122": (E122 / "candidates/world-eight-7711.fm2", "E122/fceux-retimed-roof-001",
                         e122["hashes"]["movie"], e122["trace_sha256"]),
                "E518": (E518 / "candidates/third-high-pipe-repaired-suffix.fm2", "E518/fceux-repaired-minimal",
                         e518["movie_sha256"], e518["trace_sha256"])}
    data, proof = {}, {}
    for name, (movie, archive, movie_sha, trace_sha) in theaters.items():
        rows, actual_sha = carry.pin_samples(movie, OUT.parent / archive)
        assert (carry.digest(movie), actual_sha) == (movie_sha, trace_sha)
        assert world_eight(rows[7711]) and not world_eight(rows[7710]) and eight_one(rows[7933])
        data[name] = (pads(movie), rows)
        proof[name] = dict(movie_sha256=movie_sha, trace_sha256=trace_sha, recorded_start=min(rows))
    assert all(data["E122"][0][f] == data["E518"][0][f] for f in range(DONOR_START+1, 7274))
    return data, proof


def batch(name, movie, branch, end, schedules, reference, budget, play):
    carry.OUT = OUT
    config = carry.job_for(movie, branch, end, schedules.items(), ((branch, end),))
    assert config["limits"]["max_emulated_frames"] <= budget
    tapes, receipt = carry.batch(name, movie, config, play)
    control = tapes.pop("baseline")
    assert all(control[f] == reference[f] for f in control.keys() & reference.keys())
    return tapes, receipt


def position(f, ram):
    return dict(observe(f, ram), interval=ram[0x77f], warp=ram[0x6d6], scroll_lock=ram[0x723])


def first(rows, test):
    return next((f for f, ram in rows.items() if test(f, ram)), None)


def motion(ram):
    return (carry.x16(ram), carry.camera(ram), *(ram[i] for i in (0xce, 0x9f, 0x1d, 0x57, 0x705, 0x33, 0x45,
                                                                  0x433, 0x416, 0x6d6, 0x723)))


def score(tape):
    raised = first(tape, lambda f, r: 7299 < f <= 7350 and grounded(r, 112))
    roof = first(tape, lambda f, r: f >= 7420 and grounded(r, 32))
    warp = first(tape, lambda _, r: ready(r) and r[0x6d6] == 6)
    latch = first(tape, lambda _, r: world_eight(r))
    playable = first(tape, lambda _, r: eight_one(r))
    result = {"raised_floor": raised, "roof": roof, "warp": warp, "world_eight": latch, "playable_8_1": playable}
    return dict(result, check_points={k: position(f, tape[f]) for k, f in result.items() if f is not None},
                at_7710=position(7710, tape[7710]))


def relative(roots, references, play):
    measured, report = {}, {}
    for name, (movie, original, first_ready, _) in roots.items():
        recipes = {donor: tuple(inputs[f] for f in range(DONOR_START+1, DONOR_END+1))
                   for donor, (inputs, _) in references.items()}
        tapes, receipt = batch(f"retime-{name}", movie, first_ready, FINISH, recipes, original, 10500, play)
        comparisons = {}
        offset = first_ready-DONOR_START
        for donor, tape in tapes.items():
            reference = references[donor][1]
            present = [f for f in reference if first_ready <= f+offset < 7711+offset]
            differing = [f for f in present if motion(tape[f+offset]) != motion(reference[f])]
            comparisons[donor] = dict(score(tape), aligned=len(present), distinct_motion_rows=len(differing),
                                      first_differing_relative=differing[0] if differing else None)
            measured[name, donor] = (tape, receipt)
        report[name] = dict(receipt=source.trimmed(receipt), outcomes=comparisons)
    return measured, report


def candidate(case, receipt):
    file = OUT / receipt["batch"] / "candidates" / f"{case}.fm2"
    assert carry.digest(file) == receipt["candidates"][file.name]
    return file


def early_phase(retimed, play):
    original, prior = retimed["E558", "E518"]
    movie = candidate("E518", prior)
    base = pads(movie)
    assert grounded(original[7258+PHASE_DELTA], 176)
    trials = {}
    for p0, p1, launch in product(range(len(PADS)), range(len(PADS)), (7260, 7261, 7262)):
        changes = {7258: PADS[p0], 7259: PADS[p1]}
        if launch == 7260:
            changes[7260] = "R......A"
        if launch == 7262:
            changes[7261] = base[7261+PHASE_DELTA][:-1] + "."
        name = f"p{p0}{p1}-a{launch}"
        trials[name] = tuple(changes.get(f-PHASE_DELTA, base[f]) for f in range(PHASE_FIRST+1, PHASE_END+1))
    tapes, receipt = batch("gap-phase", movie, PHASE_FIRST, PHASE_END, trials, original, 23000, play)
    assert tapes["p05-a7261"] == {f: original[f] for f in range(PHASE_FIRST, PHASE_END+1)}
    target = 7316+PHASE_DELTA
    expected = original[target]
    pace, measured, dates = Counter(), [], Counter()
    for name, tape in tapes.items():
        launch = int(name.split("-a")[1])+PHASE_DELTA
        if not grounded(tape[launch-1], 176) or tape[launch][0x1d] != 1 or not tape[launch][0x0d] & A:
            pace["missed_launch"] += 1
            continue
        dates[launch] += 1
        at = tape[target]
        if not grounded(at, 112) or at[0x57] != 40:
            pace["unmatched_raised_floor"] += 1
            continue
        farthest = carry.x16(at)-carry.x16(expected)
        if farthest < 0:
            pace["trailing_raised_floor"] += 1
            continue
        if motion(at) == motion(expected):
            pace["same_raised_floor"] += 1
            continue
        pace["different_on_pace_raised_floor"] += 1
        measured.append((farthest, name, at))
    # Compare the farthest measured phases first, retaining distinct supported motion.
    measured.sort(key=lambda entry: (-entry[0], entry[1]))
    leaders = {}
    for gain, name, at in measured:
        leaders.setdefault(motion(at), (name, gain))
    kept = list(leaders.values())[:2]
    checkpoints = {}
    for f in (7268+PHASE_DELTA, target, PHASE_END):
        best = max(carry.x16(tape[f]) for tape in tapes.values())
        checkpoints[f] = dict(unchanged_x16=carry.x16(original[f]), best_x16=best,
                              ties=sum(carry.x16(tape[f]) == best for tape in tapes.values()))
    outcome = dict(receipt=source.trimmed(receipt), launch_dates=dict(sorted(dates.items())),
                   classes=dict(pace), distinct_on_pace_phases=len(leaders), checkpoints=checkpoints,
                   leading=[dict(case=name, gain_x16=gain, floor=position(target, tapes[name][target]))
                            for name, gain in kept])
    if not kept:
        return {}, outcome
    schedules = {name: trials[name] for name, _ in kept}
    complete, finish_receipt = batch("gap-carry", movie, PHASE_FIRST, FINISH, schedules, original, 10000, play)
    assert all(all(tape[f] == tapes[name][f] for f in range(PHASE_FIRST, PHASE_END+1)) for name, tape in complete.items())
    outcome["complete"] = dict(receipt=source.trimmed(finish_receipt),
                               outcomes={name: score(tape) for name, tape in complete.items()})
    return {name: (tape, finish_receipt) for name, tape in complete.items()}, outcome


def pin_case(name, donor, rows, receipt, root, play, keep):
    original, control, first_ready, latch = root
    movie = candidate(donor, receipt)
    before, after = carry.fm2.read_movie(original)[3], carry.fm2.read_movie(movie)[3]
    assert len(before) == len(after) and before[:first_ready] == after[:first_ready]
    assert all(a[0::2] == b[0::2] for a, b in zip(before, after))
    source.OUT = OUT
    observations, proof = source.pin(movie, name, latch, FINISH, play)
    assert all(observations[f] == control[f] for f in range(latch, first_ready+1))
    assert all(observations[f] == ram for f, ram in rows.items())
    result = dict(score(observations), first_room_frame=first_ready,
                  matches=len(rows), **proof)
    world_latch = result["world_eight"]
    if world_latch is not None:
        set_timer = first(observations, lambda f, r: f > world_latch and r[0x73c] == 7 and r[0x7a0] == 7)
        dec_timer = first(observations, lambda f, r: f > set_timer and r[0x73c] == 7 and r[0x7a0] == 6)
        result["lives_screen"] = dict(timer_start=set_timer, first_interval_decrement=dec_timer)
    if keep:
        target = HERE / "candidates" / f"{name}.fm2"
        if play and not target.exists():
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(movie, target)
        assert carry.digest(target) == carry.digest(movie)
        result["movie"] = target.relative_to(HERE).as_posix()
    return result


def verified(roots, relative_result, variants, play):
    # Pin the same continuation for both actual source arrivals.
    comparison = {}
    for origin in roots:
        data, receipt = relative_result[origin, "E122"]
        comparison[origin] = pin_case(f"{origin.lower()}-matched-room", "E122", data, receipt,
                                      roots[origin], play, origin == "E558")
    if variants:
        def rank(data):
            points = score(data)
            return (points["playable_8_1"] or 10000, points["world_eight"] or 10000, points["at_7710"]["x16"])
        principal = relative_result["E558", "E518"][0]
        best = min(variants, key=lambda name: rank(variants[name][0]))
        if rank(variants[best][0]) < rank(principal):
            rows, receipt = variants[best]
            comparison["new_gap"] = pin_case("earlier-gap-room", best, rows, receipt, roots["E558"], play, True)
    return comparison


def run(play, original_start):
    anchors, pin_proofs = controls()
    archive, donor_proofs = donors()
    retimed, report = relative(anchors, archive, play)
    changed, phases = early_phase(retimed, play)
    replayed = verified(anchors, retimed, changed, play) if original_start else None
    return dict(controls=pin_proofs, donors=donor_proofs, relative=report,
                gap=phases, pinned=replayed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--pin", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.play, args.pin), indent=2))
