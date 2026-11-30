#!/usr/bin/env python3
"""Compare the supported 6904 jump into the first 4-2 brick bump."""

from collections import Counter
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E512"
E500 = HERE.parent / "E500-four-two-before-second-strip-reset"
E487 = HERE.parent / "E487-four-two-first-strip-head-contact"
E218 = HERE.parent / "E218-four-two-first-strip-coast"
MOVIE = E500 / "candidates/second-strip-gap123.fm2"
PIN = OUT.parent / "E500/fceux-gap123"
START, EDGE, LAUNCH, HEAD, SHELF, END, SHORE = 6896, 6903, 6904, 6914, 6926, 6938, 7055
CAP, WALK_END, BUMP_X, A, R, RB, BOTH, B = 40, 765*16, 792*16, 128, 1, 65, 67, 64

spec = spec_from_file_location("e500", E500 / "approach.py")
old = module_from_spec(spec)
spec.loader.exec_module(old)
carry, window, prior, floor = old.carry, old.window, old.prior, old.floor


def controls():
    comparison, sha = carry.pin_samples(MOVIE, PIN)
    proof = carry.load(E500 / "evidence.json")["refined"]["pinned"][0]
    assert (sha, carry.digest(MOVIE)) == (proof["trace_sha256"], proof["sha256"])
    start_movie = E218 / "candidates/west-camera-coast.fm2"
    pinned, start_sha = carry.pin_samples(start_movie, OUT.parent / "E218/fceux-hold-001")
    folder = OUT.parent / "E487/braked-running"
    receipt = carry.load(folder / "run.json")
    expected = carry.load(E487 / "evidence.json")["delayed_receipt"]
    archive_sha = carry.digest(folder / "trace.csv")
    label = "run-a3-on-6904-brake5-0"
    old_movie = folder / "candidates" / f"{label}.fm2"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert archive_sha == expected["trace_sha256"] == receipt["outputs_sha256"]["trace.csv"]
    assert carry.digest(old_movie) == receipt["candidate_sha256"][old_movie.name]
    rows = {f:ram for name,f,ram in carry.observed(folder) if name == label and f <= SHELF}
    assert rows[START] == pinned[START] and rows[SHELF] == comparison[SHELF]
    assert carry.fm2.read_movie(old_movie)[3][:SHELF] == carry.fm2.read_movie(MOVIE)[3][:SHELF]
    assert carry.x16(rows[START]) == 11969 and rows[START][0xCE] == 112
    for f in range(START+1,HEAD+1):
        x, motion = window.motion(rows[f-1])
        after = prior.trajectory(f <= LAUNCH, f == LAUNCH, motion, rows[f][0x6FC])
        assert (x+after[0],after) == window.motion(rows[f])
        assert carry.camera(rows[f]) == (x+after[0])//16-112
    for f in range(START,EDGE+1):
        assert rows[f][0xCE] == 112 and not rows[f][0x1D]
        assert floor.tile(rows[f],752,144) and not floor.tile(rows[f],768,144)
    assert floor.tile(rows[HEAD-1],800,80) == 0xC0 and floor.tile(rows[HEAD],800,80) == 0x23
    return comparison, rows, dict(e218_trace_sha256=start_sha,e487_trace_sha256=archive_sha,e500_trace_sha256=sha,
                                  edge=carry.pose(EDGE,rows[EDGE]), bump=carry.pose(HEAD,rows[HEAD]),
                                  shelf=carry.pose(SHELF,rows[SHELF]))


def approach(rows):
    @cache
    def transitions(frame_kind, motion):
        grounded, jumping = frame_kind
        candidates = window.choices(grounded and not jumping).values()
        outputs = {}
        for raw in sorted(candidates,key=lambda pad:(pad != RB,pad)):
            after = prior.trajectory(grounded,jumping,motion,raw)
            outputs.setdefault(after,raw)
        return tuple(outputs.items())

    active = {window.motion(rows[START]):b""}
    work, layers, ground = 0, {}, None
    for f in range(START+1,HEAD+1):
        following = {}
        for (x, motion), path in active.items():
            for next_motion, raw in transitions((f<=LAUNCH,f==LAUNCH),motion):
                work += 1
                end = x + next_motion[0]
                if end + CAP*(HEAD-f) < BUMP_X:
                    continue
                if f <= EDGE and (end >= WALK_END or f == EDGE and next_motion[2] < 25):
                    continue
                following.setdefault((end,next_motion), path+bytes((raw,)))
        active = following
        if f == EDGE:
            ground = active
        layers[f] = len(active)
        assert work <= 1_000_000 and len(active) <= 80_000
    assert any(x == carry.x16(rows[HEAD]) for x,_ in active)
    ranked = sorted(active,key=lambda pair:(pair[0],pair[1][0],pair[1][3] != 1,pair[1][1]),reverse=True)
    ranked = ranked[:12]
    candidates = [dict(x16=x,motion=motion,pads=list(active[(x,motion)])) for x,motion in ranked]
    assert ground is not None
    max_edge = max(ground,key=lambda pair:(pair[1][0],pair[0],pair[1][1]))
    return candidates, dict(moves=work,layers=layers,fastest_edge=dict(x16=max_edge[0],motion=max_edge[1],
                           pads=list(ground[max_edge])),head_x16_range=[min(x for x,_ in active),max(x for x,_ in active)],
                           selected=candidates)


def opening(candidates, anchor, comparison):
    plans = {}
    for n, schedule in enumerate(candidates):
        for a_option in ("2", "3", "4", "5", "release"):
            pads = [RB] * (END-START)
            pads[:HEAD-START] = schedule["pads"]
            dates = (LAUNCH,6906,6907,6908) if a_option == "release" else range(LAUNCH,LAUNCH+int(a_option))
            for f in dates:
                pads[f-START-1] |= A
            plans[f"head-{n}-a{a_option}"] = tuple(map(window.controller_text,pads))
    carry.OUT = OUT
    job = carry.job_for(MOVIE,START,END,plans.items(),((START,END),))
    assert len(job["trials"]) <= 60 and job["limits"]["max_emulated_frames"] <= 9_600
    tapes, receipt = carry.batch("approach",MOVIE,job,True)
    baseline = tapes.pop("baseline")
    assert all(baseline[f] == anchor[f] for f in range(START,SHELF+1))
    assert all(baseline[f] == comparison[f] for f in range(SHELF,END+1))
    useful, report = {}, {}
    entry = window.motion(baseline[SHELF])
    for name, tape in tapes.items():
        assert tape[START] == baseline[START]
        assert tape[EDGE][0x1D] == 0 and tape[EDGE][0x700] >= 25 and tape[LAUNCH][0x9F] >= 128
        head = next((f for f in tape if f > LAUNCH and tape[f][0x784] == 16 and
                     floor.tile(tape[f],800,80) == 0x23),None)
        if head is None:
            report[name] = None
            continue
        position, motion = window.motion(tape[SHELF])
        grounded = tape[SHELF][0xCE] == 112 and tape[SHELF][0x1D] == 0
        first_shelf = next((f for f in range(head+1,END+1) if tape[f][0xCE] == 112 and tape[f][0x1D] == 0),None)
        report[name] = dict(head=carry.pose(head,tape[head]), first_shelf=first_shelf, shelf=carry.pose(SHELF,tape[SHELF]))
        if grounded and position >= entry[0] and motion[0] == CAP and (position,motion) != entry:
            useful.setdefault((position,motion), name)
    names = [useful[key] for key in sorted(useful,reverse=True)[:4]]
    verified = {n: carry.digest(OUT/"approach/candidates"/f"{n}.fm2") for n in names}
    assert all(verified[n] == receipt["candidates"][f"{n}.fm2"] for n in names)
    receipt.pop("candidates")
    groups = Counter((r["head"]["frame"],r["head"]["y"],r["head"]["speed"]) for r in report.values() if r)
    return {n:tapes[n] for n in names}, plans, dict(receipt=receipt, projected_roots=verified,
                    observed_head_groups={f"{f}/{y}/{s}": v for (f,y,s),v in sorted(groups.items())}, candidates=report)


def bridge(roots, plans, comparison):
    if not roots:
        return None
    projected, phases = {}, {}
    for name, tape in roots.items():
        _, group, summary = old.search(tape,comparison)
        projected[name] = summary
        for state, result in group.items():
            phases.setdefault(state, (name,result))
    options = {str(i): key for i,key in enumerate(phases.values())}
    phase_ids = {state: str(i) for i,state in enumerate(phases)}
    floor.CHECKS, floor.LAYER_LIMIT, floor.GAP = 30_000_000, 250_000, 123
    _, exact = floor.exhaustive(phase_ids,comparison)
    exact["distinct_phases"] = len(phases)
    result = dict(precontact=projected, exact=exact, native=None, pinned=None)
    choices = []
    for gap, (x,label,path) in exact["best_6971_raw40"].items():
        assert gap >= 123
        if (x,gap) > (carry.x16(comparison[6971]),123):
            choices.append((gap,x,options[label],path))
    sufficient = sorted(choices,reverse=True)[:2]
    if not sufficient:
        return result

    tapes = {}
    for index, (gap, x, (name, phase), path) in enumerate(sufficient):
        for launch, hold in product(range(6972,6975), (15,17)):
            pads = list(plans[name][:SHELF-START])
            pads += list(map(window.controller_text,phase["buttons"]))
            pads += list(map(window.controller_text,(B,BOTH,*([RB]*9))))
            pads += list(map(window.controller_text,path))
            pads += list(carry.route(6971,SHORE,[(launch,hold)]))
            tapes[f"x{index}-j{launch}-a{hold}"] = tuple(pads)
    job = carry.job_for(MOVIE,START,SHORE,tapes.items(),((START,SHORE),))
    assert len(tapes) <= 12 and job["limits"]["max_emulated_frames"] <= 9_000
    played, proof = carry.batch("shore",MOVIE,job,True)
    baseline = played.pop("baseline")
    assert all(baseline[f] == comparison[f] for f in range(SHELF,SHORE+1))
    promising = {}
    for name, rows in played.items():
        x,y,speed,gap,state,_ = prior.mark(rows[SHORE])
        if carry.live(rows[SHORE]) and (y,speed,state) == (176,CAP,0) and gap >= 123:
            promising[name] = x,gap
    candidate = max(promising,key=promising.get,default=None)
    if candidate and promising[candidate] > (carry.x16(comparison[SHORE]),123):
        movie = OUT/"shore/candidates"/f"{candidate}.fm2"
        assert carry.digest(movie) == proof["candidates"][movie.name]
        window.OUT,window.FIRST,window.LAST = OUT,START,SHORE
        replay, sha = window.pin(movie,"faster-shore")
        assert replay == played[candidate]
        retained = HERE/"candidates/faster-head-bump-shore.fm2"
        retained.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,retained)
        result["pinned"] = dict(movie=retained.relative_to(HERE).as_posix(),movie_sha256=carry.digest(retained),
                                trace_sha256=sha,matches=len(replay),
                                points={f:carry.pose(f,replay[f]) for f in (EDGE,HEAD,SHELF,6971,6982,SHORE)})
    proof.pop("candidates")
    result["native"] = dict(proof, promising=promising)
    return result


def run():
    control, archive, validated = controls()
    states, model = approach(archive)
    roots, plans, observed = opening(states,archive,control)
    onward = bridge(roots,plans,control)
    return dict(control=validated,model=model,native=observed,onward=onward)


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
