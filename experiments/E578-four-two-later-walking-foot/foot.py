#!/usr/bin/env python3
"""Replay a one-update-later walking jump in stock NES 4-2."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/"local/experiments/E578"
E571 = HERE.parent/"E571-four-two-sparse-crest-later-handoff"
spec = spec_from_file_location("e571_handoff", E571/"handoff.py")
handoff = module_from_spec(spec)
spec.loader.exec_module(handoff)
older, carry, window = handoff.older, handoff.carry, handoff.window

COMMON, PREP, LAUNCH, COAST, FLOOR, HELD, PACE = 6887, 6901, 6903, 6918, 6944, 6948, 6964
B, LB, RB, BOTH = "......B.", ".L....B.", "R.....B.", "RL....B."


def authenticate():
    control, _, _, proof = older.archive()
    reference = carry.load(E571/"evidence.json")["contact"]
    seed = ROOT/reference["path"]
    tape, trace_sha = carry.pin_samples(seed, handoff.OUT/"fceux-later-contact-diagnostic")
    assert carry.digest(seed) == reference["movie_sha256"]
    assert trace_sha == reference["trace_sha256"]
    assert (carry.x16(tape[6933]), carry.x16(control[6933])) == (12814, 12813)
    return {"e479": (older.MOVIE, control), "e571": (seed, tape)}, {
        "e479": proof, "e571": dict(movie_sha256=carry.digest(seed), trace_sha256=trace_sha)}


def replay(label, origin, baseline, begin, end, plans, ceiling):
    carry.OUT = OUT
    job = carry.job_for(origin, begin, end, plans.items(), ((begin,end),))
    assert len(job["trials"]) == len(plans) and job["limits"]["max_emulated_frames"] <= ceiling
    tapes, receipt = carry.batch(label, origin, job, True)
    assert all(r == baseline[f] for f,r in tapes.pop("baseline").items())
    checked = {}
    for name, tape in tapes.items():
        candidate = OUT/label/"candidates"/f"{name}.fm2"
        assert carry.digest(candidate) == receipt["candidates"][candidate.name]
        checked[name] = candidate,tape
    return checked, {k:v for k,v in receipt.items() if k!="candidates"}


def first_stop(tape):
    return next((f for f in range(6910,6928)
                 if (tape[f][0x57],tape[f][0x785],tape[f][0x490]) == (0,16,254)),None)


def eligible(roots):
    states = {}
    for name, (_, tape) in roots.items():
        first = first_stop(tape)
        if first is None or first < 6922:
            continue
        row = tape[first]
        if not (carry.live(row) and carry.x16(row) >= 790.5*16 and carry.camera(row) <= 681):
            continue
        fields = (0xce,0x1d,0x9f,0x416,0x433,0x0d,0x709,0x70a,0x785,0x490)
        state = (first, carry.camera(row), window.motion(row), tuple(row[a] for a in fields))
        states.setdefault(state,(name,first))
    return sorted(states.values(),key=lambda entry:(carry.x16(roots[entry[0]][1][entry[1]]),entry),reverse=True)


def opening(origins):
    roots, evidence = {}, {}
    for label, (movie, known) in origins.items():
        stock = older.p1(movie)
        assert (known[PREP][0xce], known[PREP][0x1d], known[PREP][0x33]) == (112,0,3)
        schedule = {}
        for (step, pad), length in product((("both",BOTH),("coast",B)),range(15,20)):
            prefix = [pad]
            for f in range(LAUNCH,FLOOR+1):
                inherited = "R.....B." if f == LAUNCH else (stock[f-1] if f <= COAST else B)
                prefix.append(inherited[:-1]+("A" if f < LAUNCH+length else "."))
            schedule[f"{label}-{step}-a{length}"] = tuple(prefix)
        tapes, receipt = replay(label,movie,known,PREP,FLOOR,schedule,8_750)
        evidence[label] = dict(receipt=receipt,paths={})
        for name, (candidate,tape) in tapes.items():
            assert tape[PREP]==known[PREP]
            assert (tape[PREP+1][0x1d],tape[LAUNCH][0x1d]) == (0,1)
            assert 16 <= tape[PREP+1][0x700] <= 24
            first = first_stop(tape)
            sampled = (PREP+1, LAUNCH, 6924, 6933, FLOOR) if name.endswith(("both-a17","coast-a15")) else ()
            evidence[label]["paths"][name] = dict(first_stop=carry.pose(first,tape[first]) if first else None,
                                    samples={f:carry.pose(f,tape[f]) for f in sampled})
            roots[name] = candidate,tape
    return roots, evidence


def offset_opening(roots, control):
    first, crossing = 6910, 6921
    projected, checks, matched = {}, 0, 0
    horizontal = older.older.horizontal
    for founder in ("e479-both-a17","e571-both-a17"):
        movie,tape = roots[founder]
        stock = carry.fm2.read_movie(movie)[3]
        start = window.motion(tape[first-1])
        original = start
        for f in range(first,crossing):
            assert tape[f][0x1d]!=0 and tape[f][0x490]==255
            original = horizontal(*original,tape[f][0x6fc],False)
            assert original == window.motion(tape[f])
            matched += 1
        coast = tape[crossing][0x6fc]
        dry, _ = horizontal(*original,coast,False)
        assert dry == 12615
        for begin,length,pad,fill in product(range(first,6918),range(1,6),(64,66),(False,True)):
            if begin+length > COAST+1:
                continue
            x, motion = start
            for f in range(first,crossing+1):
                chosen = tape[f][0x6fc]
                if begin <= f < begin+length:
                    chosen = pad
                elif fill and f <= COAST:
                    chosen = 65
                x, motion = horizontal(x,motion,chosen,False)
                checks += 1
            loss = dry-x
            if loss not in (24,25,26) or motion[0]!=24:
                continue
            drafts = projected.setdefault(loss,{})
            key = motion[1]
            drafts.setdefault(key,(founder,begin,length,pad,fill))
    assert checks <= 12_000

    ref, samples = control
    shared = carry.fm2.read_movie(ref)[3]
    plans, recipes = {}, {}
    for loss,drafts in sorted(projected.items()):
        for i, (force, recipe) in enumerate(sorted(drafts.items(),reverse=True)[:2]):
            founder,begin,length,pad,fill = recipe
            movie,_ = roots[founder]
            source = carry.fm2.read_movie(movie)[3]
            assert source[:COMMON] == shared[:COMMON]
            assert all((a[0],a[2]) == (b[0],b[2]) for a,b in zip(source[COMMON:FLOOR],shared[COMMON:FLOOR]))
            prefix = older.p1(movie)
            for hold in range(16,20):
                seq = list(prefix[COMMON:LAUNCH-1])
                for f in range(LAUNCH,FLOOR+1):
                    s = prefix[f-1]
                    if begin <= f < begin+length:
                        s = window.controller_text(pad)
                    elif fill and first <= f <= COAST:
                        s = RB
                    seq.append(s[:-1]+("A" if f < LAUNCH+hold else "."))
                name = f"dx{loss}-{i}-a{hold}"
                plans[name] = tuple(seq)
                recipes[name] = dict(founder=founder,begin=begin,length=length,pad=pad,fill=fill,
                                     loss=loss,raw_force=force)
    assert len(plans) <= 24
    if not plans:
        return {}, dict(checks=checks,matched=matched,force_counts={},receipt=None)
    tapes, receipt = replay("offset",ref,samples,COMMON,FLOOR,plans,9_200)
    for name, (_, tape) in tapes.items():
        first_hit = first_stop(tape)
        upper = next((f for f in range(crossing,FLOOR+1) if (tape[f][0xce],tape[f][0x1d]) == (48,0)),None)
        recipe = recipes[name]
        r = tape[crossing]
        assert carry.x16(r) == 12615-recipe["loss"] and r[0x57] == 24 and r[0x705]==recipe["raw_force"]
        recipe["crossing"] = carry.pose(crossing,r)
        recipe["first_stop"] = carry.pose(first_hit,tape[first_hit]) if first_hit else None
        recipe["upper_support"] = carry.pose(upper,tape[upper]) if upper else None
        recipe["f6933"] = carry.pose(6933,tape[6933])
    return tapes, dict(checks=checks,matched=matched,force_counts={loss:len(p) for loss,p in projected.items()},
                       receipt=receipt,recipes=recipes)


def finish(roots, selected, control):
    if not selected:
        return {}, None
    ref, data = control
    inputs = carry.fm2.read_movie(ref)[3]
    stock = older.p1(ref)
    plans, checkpoints = {}, {}
    for label, first in selected:
        movie,tape = roots[label]
        source = carry.fm2.read_movie(movie)[3]
        assert source[:COMMON] == inputs[:COMMON]
        assert all((a[0],a[2]) == (b[0],b[2]) for a,b in zip(source[COMMON:PACE],inputs[COMMON:PACE]))
        clear_row = next((f for f in range(6930,6941) if tape[f][0xce]>=72),None)
        if clear_row is None:
            continue
        for release in range(clear_row-1,clear_row+2):
            seq = list(older.p1(movie)[COMMON:first])+[LB]+[B]*(release-first-2)
            seq.extend(RB if f<6942 else stock[f-1] for f in range(release,PACE+1))
            assert len(seq)==PACE-COMMON
            name = f"{label}-r{release}"
            plans[name] = tuple(seq)
            checkpoints[name] = first,tape[first]
    if not plans:
        return {}, None
    tapes, receipt = replay("restarts",ref,data,COMMON,PACE,plans,10_000)
    assert len(tapes) <= 18
    measurements = {}
    for n, (_, tape) in tapes.items():
        first, ram = checkpoints[n]
        assert tape[first] == ram
        inward = [f for f in range(first+1,min(PACE,6945))
                  if (tape[f][0x57],tape[f][0x785],tape[f][0x490])==(0,16,253) and carry.x16(tape[f])>carry.x16(tape[f-1])]
        held = [f for f in range(first+1,PACE+1) if tape[f][0x785]==1]
        dry = next((f for f in range(first+1,PACE+1) if tape[f][0xce]==112 and tape[f][0x1d]==0),None)
        points = (first, *inward[-1:], *([dry] if dry else []), *held[-1:], FLOOR, HELD, PACE)
        measurements[n] = dict(last_inward=inward[-1] if inward else None,first_lower_floor=dry,
                               last_held=held[-1] if held else None,points={f:carry.pose(f,tape[f]) for f in points})
    return tapes, dict(receipt=receipt,measured=measurements)


def later_floor(routes):
    first, final = 6945, 6949
    states, matches = {}, 0
    horizontal = older.older.horizontal
    for _, tape in routes.values():
        row = tape[first]
        if not (carry.live(row) and (row[0xce], row[0x1d], carry.camera(row), row[0x785]) == (112,0,680,5)):
            continue
        x, motion = window.motion(row)
        states[motion] = max(x, states.get(motion,0))
        for f in range(first+1,final+1):
            assert (tape[f][0xce], tape[f][0x1d], carry.camera(tape[f]), tape[f][0x785]) == (112,0,680,5-(f-first))
            x, motion = horizontal(x, motion, tape[f][0x6fc], True)
            assert (x, motion) == window.motion(tape[f])
            matches += 1
    counts, moves = [len(states)], 0
    for _ in range(first+1,final+1):
        next_layer = {}
        for motion, x in states.items():
            for pad in window.choices(True).values():
                moved, after = horizontal(x, motion, pad, True)
                moves += 1
                if moved >= x:
                    next_layer[after] = max(moved, next_layer.get(after,0))
        states = next_layer
        counts.append(len(states))
    assert moves <= 100_000
    return dict(matched=matches,checks=moves,layers=counts,maximum_x16=max(states.values(),default=0),
                gap133_states=sum(x>=813*16 for x in states.values()))


def pin_route(roots, restarts):
    if restarts:
        name, result = max(restarts["measured"].items(), key=lambda pair:
                           (pair[1]["last_inward"] or 0, pair[1]["points"][pair[1]["last_held"]]["x"]))
        points = (PREP+1, LAUNCH, 6921, 6925, result["last_inward"], result["first_lower_floor"], result["last_held"], PACE)
    else:
        name = max(roots, key=lambda n:carry.x16(roots[n][1][first_stop(roots[n][1])]))
        points = (PREP+1, LAUNCH, first_stop(roots[name][1]), FLOOR)
    movie, tape = roots[name]
    window.OUT, window.FIRST, window.LAST = OUT, min(tape), max(tape)
    original, sha = window.pin(movie,"later-walking-foot")
    assert original == tape
    return dict(name=name,path=str(movie.relative_to(ROOT)),movie_sha256=carry.digest(movie),trace_sha256=sha,
                matches=len(tape),points={f:carry.pose(f,tape[f]) for f in points})


def run():
    origins, authentication = authenticate()
    roots, first = opening(origins)
    retimed, offsets = offset_opening(roots, origins["e479"])
    roots.update(retimed)
    ranked = eligible(roots)
    selected = ranked[:6]
    continuations, second = finish(roots,selected,origins["e479"])
    floor_phases, checks = older.floor_roots(continuations)
    held = handoff.held_screen(floor_phases)
    later = later_floor(continuations)
    pin = pin_route(continuations,second) if second else pin_route(roots,None)
    return dict(authenticated=authentication,opening=first,offsets=offsets,eligible=len(ranked),
                selected=selected,restarts=second,
                floor_phases=len(floor_phases),ground_checks=checks,held=held,later_floor=later,pin=pin)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
