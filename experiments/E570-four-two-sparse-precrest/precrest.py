#!/usr/bin/env python3
"""Find sparse stock NES controller changes before the first walking crest."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "local/experiments/E570"
E551 = HERE.parent / "E551-four-two-gap132-precrest-force"
E474 = HERE.parent / "E474-four-two-walking-crest-force"
BOOT = E551 / "candidates/precrest-lead.fm2"
EARLY, EDIT_END, WALK, CREST = 6887, 6899, 6902, 6910
STOP, CONTACT, FLOOR, CAP, SHORE = 6924, 6932, 6944, 6964, 7054
MAX_MOVES, MAX_EDITS, MAX_ROOTS = 750_000, 3, 8
RB, RIGHT, A = 65, 1, 128

spec = spec_from_file_location("e570_crest", E551 / "crest.py")
crest = module_from_spec(spec)
spec.loader.exec_module(crest)
crest.OUT = OUT
carry, hop, window = crest.carry, crest.hop, crest.window


def load_control():
    prov = carry.load(E551 / "evidence.json")["pinned"]
    stock, trace = carry.pin_samples(BOOT, OUT.parent / "E551/fceux-precrest-lead")
    assert (carry.digest(BOOT), trace) == (prov["movie_sha256"], prov["trace_sha256"])
    assert (carry.x16(stock[CAP]), carry.x16(stock[SHORE])) == (13597, 17197)
    older = E474 / "candidates/gap-133-shore.fm2"
    rows, sha = carry.pin_samples(older, OUT.parent / "E474/fceux-late-recover-shore")
    evidence = carry.load(HERE.parent / "E483-four-two-paired-crest-prep/evidence.json")
    assert sha == evidence["sources"]["e474_trace_sha256"]
    _, pads = crest.source_inputs(BOOT)
    _, old_pads = crest.source_inputs(older)
    assert old_pads[:EARLY] == pads[:EARLY]
    text, _ = crest.source_inputs(BOOT)
    assert text[WALK - 1][7] == "A"
    old_text, _ = crest.source_inputs(older)
    assert all(window.controller_text(RB) == old_text[f-1] for f in range(EARLY+1, EDIT_END+1))
    assert rows[CREST][0x57] == stock[CREST][0x57] == 24
    return stock, text, dict(parent_movie_sha256=carry.digest(BOOT), parent_trace_sha256=trace,
                             stock_movie_sha256=carry.digest(older), stock_trace_sha256=sha,
                             checkpoints={f:carry.pose(f, stock[f]) for f in
                                          (EARLY, CREST, STOP, CONTACT, FLOOR, CAP, SHORE)})


def advance(state, pad, f):
    x, motion = state
    after = hop.physics.step(motion, *hop.physics.input_class(pad, f<=WALK, f<WALK))
    return x+after[0], after


def openings(stock):
    anchor = window.motion(stock[CREST])
    reads = {f: stock[f][0x6fc] for f in range(EARLY+1, CREST+1)}
    start = window.motion(stock[EARLY])
    check = start
    for f, pad in reads.items():
        check = advance(check, pad, f)
        assert check == window.motion(stock[f]), (f, check, window.motion(stock[f]))
        assert carry.camera(stock[f]) == check[0]//16 - 112 and stock[f][0x490] == 255 and not stock[f][0x785]

    choices = (RB,) + tuple(pad for _, pad in hop.GROUND if pad != RB)
    states = {(start, 0): ()}
    moves, widths = 0, {}
    for f in range(EARLY+1, EDIT_END+1):
        upcoming = {}
        for (current, changed), path in states.items():
            for pad in choices if changed < MAX_EDITS else (RB,):
                after = advance(current, pad, f)
                moves += 1
                upcoming.setdefault((after, changed + (pad != RB)), path+(pad,))
        states = upcoming
        assert moves <= MAX_MOVES
        widths[f] = len(states)

    phases = {}
    for (state, edits), path in states.items():
        for f in range(EDIT_END+1, CREST+1):
            state = advance(state, reads[f], f)
            moves += 1
        assert moves <= MAX_MOVES
        x, motion = state
        if x//16 != 771 or motion[:1]+motion[2:5] != anchor[1][:1]+anchor[1][2:5]:
            continue
        force = motion[1]
        rank = -x, edits, path
        if force not in phases or rank < phases[force][0]:
            phases[force] = rank, state
    ranked = sorted(phases.values(), key=lambda record: record[0])
    return ranked, dict(moves=moves,widths=widths, distinct_forces=len(phases),
                        control_matched=len(reads),
                        selected=[dict(x=x/16, force=motion[1], edited=rank[1],
                                       pads=list(map(window.controller_text, rank[2])))
                                  for rank, (x, motion) in ranked])


def floor_tapes(stock, text, ranked, batch, offset, budget):
    named, expected = {}, {}
    for index, ((_, _, early), at_crest) in enumerate(ranked, offset):
        for count in range(8):
            tag = f"phase-{index}-coast-{count}"
            input_mask = list(text[EARLY:FLOOR])
            input_mask[:len(early)] = list(map(window.controller_text, early))
            for f in range(6912, 6919):
                row = input_mask[f-EARLY-1]
                assert row[6:] == "BA"
                input_mask[f-EARLY-1] = ("." if f >= 6919-count else "R") + row[1:]
            named[tag] = tuple(input_mask)
            expected[tag] = at_crest
    carry.OUT = OUT
    job = carry.job_for(BOOT, EARLY, FLOOR, named.items(),
                        ((EARLY, EARLY),(CREST,CREST),(STOP,STOP),(CONTACT,CONTACT),(FLOOR-1,FLOOR)))
    assert job["limits"]["max_emulated_frames"] <= budget
    tapes, proof = carry.batch(batch, BOOT, job, True)
    assert all(stock[f] == row for f, row in tapes.pop("baseline").items())
    roots, checks, rejects = {}, {}, Counter()
    shorter = []
    for name, samples in tapes.items():
        crest_sample = samples[CREST]
        if window.motion(crest_sample) != expected[name] or carry.camera(crest_sample) != 659:
            rejects["crest"] += 1
            continue
        floor = samples[FLOOR]
        if not (samples[FLOOR-1][0x1d] != 0 and carry.live(floor)
                and (floor[0xce],floor[0x1d],floor[0x490],floor[0x785],carry.camera(floor))
                == (112,0,255,4,680)):
            rejects["footing"] += 1
            if carry.live(floor) and (floor[0xce], floor[0x1d], carry.camera(floor)) == (112, 0, 680):
                x = carry.x16(floor)
                held_cap = x + 40*max(0, floor[0x785]-1)
                shorter.append((held_cap, x, name, floor))
            continue
        roots.setdefault(window.motion(floor),(name,samples))
        checks[name] = samples
    leaders = sorted(checks.items(), key=lambda entry: (-carry.x16(entry[1][FLOOR]), entry[0]))[:4]
    best_shorter = None
    if shorter:
        held_cap, _, label, floor = max(shorter)
        best_shorter = dict(case=label, footing=carry.pose(FLOOR, floor),
                            granted_x_at_hold_end=held_cap/16)
    return roots, proof, dict(steps=proof["advances"], trace_sha256=proof["trace_sha256"],
                              trials=proof["trials"], distinct_footings=len(roots),
                              rejected=dict(rejects), best_other_floor=best_shorter,
                              measured=[dict(case=name, checkpoints={f:carry.pose(f, samples[f])
                                            for f in (STOP, CONTACT, FLOOR)}) for name, samples in leaders])


def pin(best):
    _, movie, prefix, observed = best
    window.OUT, window.FIRST, window.LAST = OUT, EARLY, SHORE
    rows, sha = window.pin(movie, "sparse-precrest-shore")
    assert all(rows[f] == ram for f,ram in (prefix|observed).items())
    target = HERE / "candidates" / "crest-shore.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, target)
    return target, dict(movie=target.relative_to(HERE).as_posix(),movie_sha256=carry.digest(target),
                        trace_sha256=sha, matched=len(prefix|observed), **hop.shore_info(rows))


def source_carry(movie):
    e550 = HERE.parent / "E550-four-two-gap132-vine-composition"
    spec = spec_from_file_location("e570_source", e550 / "latch.py")
    branch = module_from_spec(spec)
    spec.loader.exec_module(branch)
    branch.OUT = OUT
    donor = E551 / "candidates/precrest-vine.fm2"
    earlier, trace = carry.pin_samples(donor, OUT.parent/"E551/fceux-precrest-vine-offscreen")
    prior = carry.load(E551/"evidence.json")["vine"]
    assert (carry.digest(donor), trace) == (prior["movie_sha256"], prior["trace_sha256"])
    text, _ = crest.source_inputs(donor)
    candidate = branch.write(movie,{f:text[f-1] for f in range(CAP+1,7164)}, OUT/"crest-vine.fm2")
    rows, sha = branch.original_start(candidate, "sparse-precrest-vine", CAP, 7174)
    x_gain = carry.x16(rows[7160])-carry.x16(earlier[7160])
    retained = x_gain > 0 and all(carry.live(rows[f]) and rows[f][0x57] == 40
                 and carry.x16(rows[f])//16 - carry.camera(rows[f]) == 132
                 and not branch.source_plant(rows[f]) for f in range(7059,7164))
    result = dict(movie_sha256=carry.digest(candidate),trace_sha256=sha,gain_on_7160=x_gain,
                  retained=retained,before_pipe=carry.pose(7160,rows[7160]))
    if retained:
        branch.LIMIT = 7167
        study = branch.scan(rows)
        result["brake"] = study
        if study and study["leaders"]:
            entry, proof = branch.replay("sparse-precrest", candidate, rows, study)
            kept = HERE / "candidates" / f"crest-entry-{proof['latch']}.fm2"
            shutil.copyfile(entry,kept)
            result["entry"] = dict(movie=kept.relative_to(HERE).as_posix(),**proof)
    return result


def run():
    stock, text, control = load_control()
    ranked, opened = openings(stock)
    groups = [(ranked[:MAX_ROOTS], "sparse-crest-floors", 0, 12_000)]
    if ranked[MAX_ROOTS:]:
        groups.append((ranked[MAX_ROOTS:], "remaining-crest-floors", MAX_ROOTS, 13_000))
    completed, leaders = {}, []
    for phases, name, offset, budget in groups:
        roots, proof, measured = floor_tapes(stock, text, phases, name, offset, budget)
        proposals, projected = crest.choose(roots, stock)
        completed[name] = dict(measured=measured, launch=projected)
        if proposals:
            leaders.append((proposals, proof))
    result = dict(control=control, openings=opened, comparisons=completed)
    if leaders:
        proposals, proof = min(leaders, key=lambda item: item[0][0][:4])
        outcomes, best = crest.replay(proposals, proof, stock)
        result["shore"] = outcomes
        if best:
            movie, proof = pin(best)
            result["pinned"] = proof
            result["vine"] = source_carry(movie)
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
