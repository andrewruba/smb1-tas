#!/usr/bin/env python3
"""Test a later drop from the stock 4-2 shelf with ordinary controller inputs."""

from collections import Counter
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E507"
E487 = HERE.parent / "E487-four-two-first-strip-head-contact"
E500 = HERE.parent / "E500-four-two-before-second-strip-reset"
MOVIE = E500 / "candidates/second-strip-gap123.fm2"
PIN = OUT.parent / "E500/fceux-gap123"
FIRST, LAND, BRIDGE, SHORE = 6922, 6926, 6982, 7059
CAP, EDGE, SIDE = 40, 829*16, 851*16
RB, LB, BOTH, B, A = 65, 66, 67, 64, 128
HEIGHT = (112,112,113,114,115,118,121,124,128,132,136,140,144,148,152,156,160,164,168,172,176)

spec = spec_from_file_location("e500", E500 / "approach.py")
old = module_from_spec(spec)
spec.loader.exec_module(old)
carry, window, physics = old.carry, old.window, old.prior


def controls():
    pinned, sha = carry.pin_samples(MOVIE, PIN)
    earlier = carry.load(E500 / "evidence.json")["refined"]["pinned"][0]
    assert (carry.digest(MOVIE), sha) == (earlier["sha256"], earlier["trace_sha256"])
    archive = OUT.parent / "E487/braked-running"
    receipt = carry.load(archive / "run.json")
    archive_sha = carry.digest(archive / "trace.csv")
    expected = carry.load(E487 / "evidence.json")["delayed_receipt"]
    name = "run-a3-on-6904-brake5-0"
    archived_movie = archive / "candidates" / f"{name}.fm2"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert archive_sha == expected["trace_sha256"] == receipt["outputs_sha256"]["trace.csv"]
    assert carry.digest(archived_movie) == receipt["candidate_sha256"][archived_movie.name]
    raw = {f: ram for label, f, ram in carry.observed(archive) if label == name and FIRST <= f <= 6948}
    assert raw[LAND] == pinned[LAND]
    assert carry.fm2.read_movie(MOVIE)[3][:LAND] == carry.fm2.read_movie(archived_movie)[3][:LAND]
    for f in range(FIRST, 6939):
        old.support_rows(raw[f])
        if f < LAND:
            assert raw[f][0x1D] and raw[f][0xCE] < 112
        elif f < 6929:
            assert not raw[f][0x1D] and carry.x16(raw[f]) < EDGE
        else:
            assert raw[f][0xCE] == HEIGHT[f-6929]
    for f in range(FIRST+1, LAND+1):
        x, motion = window.motion(raw[f-1])
        next_motion = physics.trajectory(False, False, motion, raw[f][0x6FC])
        assert (x + next_motion[0], next_motion) == window.motion(raw[f])
    old.compare_reset(pinned)
    return pinned, raw, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=sha, archive_sha256=archive_sha,
                             native_movie_sha256=carry.digest(archived_movie), observations=carry.pose(FIRST, raw[FIRST]))


def model(start, pinned):
    @cache
    def transitions(grounded, motion):
        by_outcome = {}
        for raw in window.choices(grounded).values():
            result = physics.trajectory(grounded, False, motion, raw)
            by_outcome.setdefault(result, raw)
        return tuple(by_outcome.items())

    records, layers, late_shelf, seen = {}, {}, {}, Counter()
    work = 0
    for departure in (6930,6931):
        active = {window.motion(start):b""}
        latest = min(6940, departure+9)
        layers[departure] = {}
        for f in range(FIRST+1, latest+1):
            following = {}
            for (x, motion), prefix in active.items():
                for after, pad in transitions(LAND < f <= departure, motion):
                    work += 1
                    end = x + after[0]
                    if end + CAP*(latest-f) < SIDE:
                        continue
                    if f == LAND and not (800*16 <= end < EDGE):
                        continue
                    if LAND < f < departure and end >= EDGE or f == departure and end < EDGE:
                        continue
                    path = prefix + bytes((pad,))
                    if f == departure-1 and after[0] > 0:
                        rank = after[0], end, after[1]
                        if f not in late_shelf or rank > late_shelf[f][0]:
                            late_shelf[f] = rank, path
                    y = HEIGHT[max(0,f-departure)]
                    if end >= SIDE and 120 <= y < 136:
                        camera = end//16 - 112
                        observed = dict(depart=departure, frame=f, x16=end-16, y=y, camera=camera,
                                        face=after[3], speed=after[0], force=after[1], motion=after, buttons=list(path))
                        seen[f] += 1
                        if 738 <= camera <= 745:
                            key = f, end, after[1], after[3], after[4], after[5], after[6]
                            records.setdefault(key, observed)
                        continue
                    assert end < 852*16 or y > 116
                    following.setdefault((end,after),path)
            active = following
            layers[departure][f] = len(active)
            assert work <= 4_000_000 and len(active) <= 140_000

    leaders = []
    for f in sorted({r["frame"] for r in records.values()}):
        pool = [r for r in records.values() if r["frame"] == f]
        phases = {}
        pool.sort(key=lambda r:(r["x16"], r["face"] != 1, r["force"], r["speed"]), reverse=True)
        for r in pool:
            phases.setdefault((r["depart"],r["camera"],r["face"]),r)
        selected = list(phases.values())[:6]
        if len(selected) < 6:
            selected.extend(r for r in pool if r not in selected and len(selected) < 6)
        leaders.extend(selected)
    assert len(leaders) <= 18
    detail = dict(moves=work,layers=layers, modeled_first_side_counts=dict(sorted(seen.items())),
                  distinct_contacts=len(records), selected=leaders,
                  earlier_same_date_bridge=carry.pose(BRIDGE,pinned[BRIDGE]),
                  modeled_extra_shelf={f:dict(x16=r[0][1],raw=r[0][0],buttons=list(r[1]))
                                       for f,r in late_shelf.items()})
    return leaders, late_shelf, detail, records


def dry_recovery(records, incumbent):
    maxima = {}
    for frame, land_update in ((6938, 12), (6939, 11)):
        rows = [r for r in records.values() if r["frame"] == frame]
        if not rows:
            continue
        relative = max(r["x16"] - 16*r["camera"] for r in rows)
        best_reset = max(r["x16"] for r in rows)
        force, speed, advance = 255, 0, 0
        for update in range(2, 16):
            friction = 456 if update == 2 or update > land_update else 416
            increase, force = divmod(force + friction, 256)
            speed += increase
            advance += speed
        maxima[frame] = dict(reset_x16=best_reset, max_relative_x16=relative,
                             grant_x16=advance, max_held_gap_x16=relative+advance)
    assert all(r["max_held_gap_x16"] < 124*16 for r in maxima.values())
    assert maxima[6938]["max_held_gap_x16"] < 123*16

    phases = {}
    for r in records.values():
        if r["frame"] != 6939 or r["y"] != 132:
            continue
        _, forecasts = old.recover(r["camera"], r["x16"], old.bump_state(r["motion"]))
        phases.setdefault((r["camera"], *forecasts[old.FLOOR]), f"{len(phases)}")
    floor = old.floor
    # These model dates are relative to E500's first contact, one
    # update before the real delayed-floor trajectories.
    floor.PACE, floor.CHECKS, floor.LAYER_LIMIT = 6971, 30_000_000, 250_000
    floor.MAX_X = 902*16
    _, exact = floor.exhaustive(phases, incumbent)
    return dict(friction_grant=maxima, exact_ground=dict(exact, distinct_projected_floors=len(phases),
                                                        actual_pace_frame=floor.PACE+1))


def masks(buttons):
    return tuple(map(window.controller_text, buttons))


def schedules(leaders, extra):
    plans = {}
    prefixes = ((B,BOTH), (LB,RB), (B,RB), (RB,RB))
    for (n, r), (p, (one,two)) in product(enumerate(leaders), enumerate(prefixes)):
        pads = [RB] * (BRIDGE-FIRST)
        pads[:r["frame"]-FIRST] = r["buttons"]
        pads[r["frame"]-FIRST:r["frame"]-FIRST+2] = [one,two]
        floor_date = r["depart"]+20
        pads[floor_date-FIRST:floor_date-FIRST+4] = [BOTH] * 4
        plans[f"drop-{n}-restart{p}"] = masks(pads)
    jump_modes = [(hold, direction, 0) for hold, direction in product((2,5,9),(RB,BOTH))]
    jump_modes.extend(((10,RB,3), (10,RB,5)))
    for f, (_, path) in extra.items():
        for duration, launch_direction, release in jump_modes:
            pads = [RB] * (BRIDGE-FIRST)
            pads[:f-FIRST] = path
            pads[f-FIRST:f-FIRST+duration] = [RB|A]*duration
            pads[f-FIRST] = launch_direction|A
            if release:
                pads[f-FIRST+release-1] = RB
            plans[f"shelf-{f}-a{duration}-d{launch_direction}-r{release}"] = masks(pads)
    assert len(plans) <= 88
    return plans


def scoreboard(rows):
    departure = next((f for f in range(LAND+1,BRIDGE+1) if rows[f][0x1D] != 0), None)
    stops = [carry.pose(f,r) for f,r in rows.items() if carry.live(r) and r[0x785] == 16 and r[0x57] == 0]
    held = [carry.pose(f,r) for f,r in rows.items() if carry.live(r) and r[0x785] == 1]
    lower = next((carry.pose(f,r) for f,r in rows.items() if carry.live(r) and r[0xCE] == 176 and r[0x1D] == 0),None)
    top = next((carry.pose(f,r) for f,r in rows.items() if carry.live(r) and 852*16 <= carry.x16(r) < 908*16
                and r[0xCE] == 112 and r[0x1D] == 0),None)
    return dict(departure=departure, first_stop=stops[0] if stops else None, resets=len(stops),
                top=top, lower=lower, peak_hold=max(held,key=lambda r:(r["separation"],r["x"]),default=None),
                live=carry.live(rows[BRIDGE]), bridge=carry.pose(BRIDGE,rows[BRIDGE]))


def compare(plans, leaders, control):
    if not plans:
        return None, {}, {}
    carry.OUT = OUT
    job = carry.job_for(MOVIE, FIRST, BRIDGE, plans.items(), ((FIRST,BRIDGE),))
    assert job["limits"]["max_emulated_frames"] <= 12_400
    tapes, receipt = carry.batch("scout",MOVIE,job,True)
    baseline = tapes.pop("baseline")
    assert all(baseline[f] == control[f] for f in range(LAND,BRIDGE+1))
    assert carry.x16(baseline[FIRST]) == 12993
    scores = {}
    for name, tape in tapes.items():
        assert tape[FIRST] == baseline[FIRST]
        score = scoreboard(tape)
        if name.startswith("drop"):
            r = leaders[int(name.split("-")[1])]
            stop = score["first_stop"]
            assert score["departure"] == r["depart"]
            assert (stop["frame"],stop["x"],stop["y"],stop["camera"],stop["force"]) == (
                r["frame"],r["x16"]/16,r["y"],r["camera"],r["force"])
        else:
            setup = int(name.split("-")[1])
            assert (tape[setup][0xCE],tape[setup][0x1D]) == (112,0)
            assert tape[setup+1][0x9F] >= 128
        scores[name] = score
    return receipt, tapes, scores


def shore_followup(receipt, scores, control):
    x = carry.x16(control[BRIDGE])/16
    viable = {name: r for name,r in scores.items() if r["live"] and r["bridge"]["speed"] == 40
              and r["bridge"]["separation"] >= 123 and r["bridge"]["x"] >= x
              and (r["bridge"]["separation"],r["bridge"]["x"]) > (123,x)}
    if not viable:
        return None
    eligible = sorted(viable,key=lambda n:(viable[n]["bridge"]["separation"],viable[n]["bridge"]["x"]),reverse=True)[:2]
    # All lift edits start before the scout horizon, so use the common
    # original start and keep the measured early controller rows.
    plans = {}
    for n,(name, launch, hold) in enumerate(product(eligible, (6972,6973,6974), (15,17))):
        parent = OUT / "scout/candidates" / f"{name}.fm2"
        assert carry.digest(parent) == receipt["candidates"][parent.name]
        _,_,_,rows = carry.fm2.read_movie(parent)
        prefix = tuple(row[1] for row in rows[FIRST:launch-1])
        suffix = carry.route(launch-1,SHORE,[(launch,hold)])
        plans[f"{n}-{name}"] = prefix+suffix
    job = carry.job_for(MOVIE,FIRST,SHORE,plans.items(),((FIRST,SHORE),))
    assert job["limits"]["max_emulated_frames"] <= 9_000
    carried, proof = carry.batch("shore",MOVIE,job,True)
    unchanged = carried.pop("baseline")
    assert all(unchanged[f] == control[f] for f in range(LAND,SHORE+1))
    eligible = {}
    for name, tape in carried.items():
        x,y,speed,gap,state,_ = physics.mark(tape[7055])
        if carry.live(tape[7055]) and (y,speed,state) == (176,40,0) and x >= carry.x16(control[7055]):
            if gap >= 123 and (gap,x) > (123,carry.x16(control[7055])):
                eligible[name] = gap,x
    selected = None
    if eligible:
        name = max(eligible,key=eligible.get)
        movie = OUT / "shore/candidates" / f"{name}.fm2"
        assert carry.digest(movie) == proof["candidates"][movie.name]
        window.OUT,window.FIRST,window.LAST = OUT,FIRST,SHORE
        rows,sha = window.pin(movie,"delayed-shore")
        assert rows == carried[name]
        destination = HERE / "candidates/delayed-shore.fm2"
        destination.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,destination)
        selected = dict(movie=destination.relative_to(HERE).as_posix(),trace_sha256=sha,matches=len(rows),
                        movie_sha256=carry.digest(destination),shore=carry.pose(7055,rows[7055]))
    proof.pop("candidates")
    return dict(receipt=proof,qualifying=eligible,pinned=selected)


def run():
    control, archive, authentication = controls()
    leaders, extra, modeled, contacts = model(archive[FIRST],control)
    plans = schedules(leaders,extra)
    native, _, results = compare(plans,leaders,control)
    shore = shore_followup(native,results,control)
    if native:
        native.pop("candidates")
    live = {name:r for name,r in results.items() if r["live"] and r["bridge"]["speed"] == 40}
    best = max(live,key=lambda n:(live[n]["bridge"]["separation"],live[n]["bridge"]["x"]),default=None)
    compact = dict(native_trials=native, native_first_stops=dict(Counter(r["first_stop"]["frame"]
                   for r in results.values() if r["first_stop"])),
                   jumps_had_top=sum(r["top"] is not None for n,r in results.items() if n.startswith("shelf")),
                   live_bridge_at_cap=len(live),best_name=best,best_bridge=live.get(best),shore=shore)
    recoveries = dry_recovery(contacts, control)
    return dict(authenticated=authentication, model=modeled, native=compact, dry_recovery=recoveries)


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
