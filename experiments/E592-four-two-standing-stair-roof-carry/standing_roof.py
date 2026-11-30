#!/usr/bin/env python3
"""Measure a standing jump onto the stock NES 4-2 warp roof."""

import argparse
import csv
import importlib.util
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E592"
OPEN_FRAME, OPEN_X, CAP, EDGE = 7268, 993, 40, 957*16
BRANCH, INTERMEDIATE, END, PIN_END = 7520, 7546, 7615, 7630
HEIGHTS = tuple(range(32,177,16))


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    imported = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(imported)
    return imported


stair = module("standing_roof_parent", EXP / "E577-four-two-earliest-y96-roof-contact/direct.py")
jump = module("standing_roof_arc", EXP / "E350-four-two-direct-roof-jumps/jump.py")
slow = module("standing_roof_fall", EXP / "E348-four-two-slow-gravity-roof/slow.py")
carry, stairs, earlier = stair.carry, stair.stairs, stair.earlier
carry.OUT = earlier.OUT = OUT


def cap_x(frame):
    return OPEN_X + CAP*(frame-OPEN_FRAME)


def describe(frame, ram):
    return carry.pose(frame,ram) | dict(cached_speed=ram[0x700], fall_force=ram[0x70a],
                                       vertical_fraction=ram[0x416], warp_control=ram[0x6d6])


def gather():
    tile_sha = stairs.setup_terrain()
    bases, source_sha = stair.base_movies()
    parent, support, archive_sha = bases["hold32-7484"]
    control = EXP / "E579-four-two-earlier-west-offset-turn/candidates/earlier-offset-support.fm2"
    drops, drop_sha = carry.pin_samples(control, LOCAL / "E579/fceux-earlier-offset-support-minimal")
    assert (carry.x16(drops[7660]), drops[7660][0x57], drops[7660][0xce]) == (14969, 232, 128)
    limit = carry.x16(drops[7660])-sum(min(CAP,24+2*i) for i in range(1,7710-7660+1))
    assert limit == 13025
    terrain = LOCAL / "E025/fresh-r000-001/columns.csv"
    assert carry.digest(terrain) == tile_sha
    with terrain.open(newline="") as handle:
        upper = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])[:2]
                 for row in csv.DictReader(handle) if row["visit"] == "10" and int(row["world_column"]) < 60}
    # A solid head hit at probe Y+18 has Y>=46 in this approach,
    # already below the Y32–36 shallow support band of the main roof.
    assert set(upper) == set(range(60)) and all(set(s) <= {0,0xc2} for s in upper.values())
    assert all(stairs.wall.solid(x,64) for x in range(768,960,16))
    assert not stairs.wall.solid(767,64)
    return parent, support, limit, dict(
        terrain_sha256=tile_sha, e400_stair_trace_sha256=archive_sha, e311_source_trace_sha256=source_sha,
        e579_trace_sha256=drop_sha, baseline_support=describe(7660,drops[7660]), favorable_7710=limit/16)


def eligible_ages(kind):
    gravity, velocity, rise, _, _ = kind
    saturation = (-velocity*256+rise-1)//rise
    allowable, moves = {}, 0
    for hold in range(1,saturation+1):
        _, samples = jump.arc(kind,hold)
        for height in HEIGHTS:
            for age, (y, speed, _, _) in enumerate(samples,1):
                world_y = y+height-32
                moves += 1
                if speed >= 0 and 32 <= world_y <= 36:
                    allowable.setdefault(height,{}).setdefault(age,hold)
                elif world_y > 36 and speed >= 0:
                    break
    return allowable,moves


def air_displacements(ages, ceiling):
    positions = dict.fromkeys(range(-ceiling,ceiling+1),0)
    land = {}
    counts = 0
    for age in range(1,max(ages)+1):
        following = {}
        for raw,x in positions.items():
            for after in range(max(-24,raw-2),min(24,raw+2)+1):
                counts += 1
                moved = x+after
                following[after] = max(following.get(after,-10000),moved)
                if after <= 0:
                    following[0] = max(following.get(0,-10000),moved+16)
        positions = following
        if age in ages:
            for speed, x in positions.items():
                land[speed] = max(land.get(speed,-10000),x-CAP*age)
    return land,counts


def ground_release_lanes(land):
    active, buckets, departures = {}, {}, {}
    moves, peaks = 0, 0
    directions = {raw: tuple(set(slow.envelope.ground_choices(raw))) for raw in range(-CAP,CAP+1)}
    for f in range(OPEN_FRAME+1,7636):
        following, starts = {}, set()
        for raw,x in active.items():
            for speed in directions[raw]:
                moves += 1
                moved = x+speed
                following[speed] = max(following.get(speed,-10000),min(EDGE-1,moved))
                if speed > 0 and f >= 7626:
                    starts.update((pre+speed,speed) for pre in range(EDGE-speed,min(EDGE-1,x)+1))
        for raw, delta in land.items():
            # The last slow jump may touch this frame. Grant this
            # possibility at every date and at every lesser roof X.
            x = min(EDGE-1,cap_x(f)+delta)
            if x >= 756*16:
                following[raw] = max(following.get(raw,-10000),x)
        active = following
        peaks = max(peaks,len(active))
        if f >= 7626:
            departures[f] = starts
            buckets[f] = dict(pairs=len(starts), least_raw=min((v for _,v in starts),default=None),
                              west_x=min((x for x,_ in starts),default=None),
                              east_x=max((x for x,_ in starts),default=None))
    return buckets,departures,moves,peaks


def forced_fast_drop(starts,tiles,limit):
    release = 7632
    runs, number = {}, 0
    for samples, fractions in slow.group_fractions(112):
        active = set(starts)
        end = release+len(samples)
        moves, widths, targets = 0, [], set()
        for age,y in enumerate(samples,1):
            children = set()
            for x,raw in active:
                for v in range(max(-24,raw-2),min(40,raw+2)+1):
                    moves += 1
                    for next_x,speed,tag in slow.envelope.collision(x+v,v,y,tiles):
                        if tag in ("roof","wall"):
                            continue
                        if tag in ("support","bypass"):
                            assert release+age==end
                            forecast = next_x+slow.envelope.return_allowance(speed,7710-end)
                            if forecast <= limit-1:
                                targets.add((next_x,speed,tag,forecast))
                        else:
                            optimistic_air = earlier.prior.favorable(speed,len(samples)-age,next_x>=EDGE)
                            if next_x+optimistic_air-CAP*(7710-end) <= limit-1:
                                children.add((next_x,speed))
            active = children
            widths.append(len(active))
            assert len(active) <= 150_000
            if not active:
                break
        number += moves
        assert number <= 2_000_000
        runs[fractions[0]] = dict(fall_updates=len(samples),moves=moves,widths=widths,
                                  projected_supports_or_bypasses=sorted(targets))
    return dict(ordered_checks=number,release=release,profiles=runs,
                improving=sum(len(r["projected_supports_or_bypasses"]) for r in runs.values()))


def compare(limit, tiles):
    archives = [LOCAL / "E348" / name for name in ("screen.json","remaining.json")]
    before,after = (carry.load(p) for p in archives)
    complete = EXP / "E348-four-two-slow-gravity-roof/evidence.json"
    receipt = carry.load(complete)
    profiles = before["reports"]+after["reports"]
    assert before["controls"] == after["controls"] == receipt["controls"]
    assert len(profiles) == receipt["complete_profiles"] == 11
    assert sum(r["advances"] for r in profiles) == receipt["advances"]
    assert after["interrupted"] is None and receipt["late_all_edge_pairs"] == 7633
    wall = int(receipt["controls"]["wall_projection"]*16)
    result, total, additional = {}, 0, None
    for kind in jump.CLASSES[1:]:
        gravity,_,_,_,ceiling = kind
        ages, vertical_checks = eligible_ages(kind)
        times = set().union(*(set(rows) for rows in ages.values()))
        assert OPEN_X+max(times)*CAP < 756*16
        deficit, air_checks = air_displacements(times,ceiling)
        releases, outgoing, ground_checks, peak = ground_release_lanes(deficit)
        total += vertical_checks+air_checks+ground_checks
        earliest = next((f for f,row in releases.items() if row["pairs"]),None)
        archived = [p for p in profiles if p["gravity"] == gravity]
        assert sorted(v for p in archived for v in p["fractions"]) == list(range(256))
        candidate = [p["ground_position_bounds"][str(earliest or 7635)] for p in archived]
        minimum = min(data[key]["projected_x16"] for data in candidate for key in ("best_support","best_bypass")
                      if data[key] is not None)
        later = [p["ground_position_bounds"]["7633"] for p in archived]
        later_min = min(data[key]["projected_x16"] for data in later for key in ("best_support","best_bypass")
                        if data[key] is not None)
        assert later_min>limit and wall>limit
        closed = min(wall,minimum)>limit
        if gravity==112 and earliest==7632:
            assert len(outgoing[earliest])==148 and min(v for _,v in outgoing[earliest])==17
            additional = forced_fast_drop(outgoing[earliest],tiles,limit)
            closed = additional["improving"]==0
        result[gravity] = dict(shortest_by_height={h: min(rows) for h,rows in ages.items()},
                               fastest_hold_by_height={h: rows[min(rows)] for h,rows in ages.items()},
                               vertical_checks=vertical_checks, air_checks=air_checks, ground_checks=ground_checks,
                               earliest_ground_phase=earliest, distinct_ground_speeds=peak,
                               cap_x_deficit=max(deficit.values())/16, departures=releases,
                               favorable_first_release_without_wall=minimum/16,
                               favorable_first_release_with_wall=min(wall,minimum)/16,
                               favorable_later_release_without_wall=later_min/16, closed=closed)
    assert total <= 2_000_000
    return dict(ordered_checks=total, forces=result, force112_first_drop=additional,
                archived_fall_sha256={p.name: carry.digest(p) for p in archives},
                complete_fall_receipt_sha256=carry.digest(complete))


def finish_pin(label, rows, parent, play):
    _, lines, indexes, original = carry.fm2.read_movie(parent)
    edits = dict(edits=[dict(frame=END+1,length=PIN_END-END,buttons="R.....B.")])
    export = carry.fm2.edited_movie(lines,indexes,edits)
    chosen = OUT / "standing-stair-roof.fm2"
    if play and not chosen.exists():
        chosen.write_bytes(export)
    assert chosen.read_bytes()==export
    pads = carry.fm2.read_movie(chosen)[3]
    assert pads[:END]==original[:END] and pads[PIN_END:]==original[PIN_END:]
    assert all(a[::2]==b[::2] for a,b in zip(original,pads,strict=True))
    replay,digest = earlier.original_start(chosen,"standing-roof",BRANCH,PIN_END,play)
    assert rows=={f:replay[f] for f in rows}
    first = next(f for f,r in rows.items() if f>INTERMEDIATE and r[0x1d]==0 and r[0xce]==32)
    lock = next(f for f,r in replay.items() if r[0x6d6]==6)
    assert lock>END and carry.camera(replay[lock])==770 and replay[lock][0x70a]==112
    for f in range(END+1,PIN_END+1):
        assert carry.live(replay[f]) and replay[f][0x6fc]==65
        assert stairs.wall.step(stairs.pose(replay[f-1]),65)==stairs.pose(replay[f])
    retained = HERE / "candidates/standing-stair-roof.fm2"
    if play and not retained.exists():
        retained.parent.mkdir(exist_ok=True)
        shutil.copyfile(chosen,retained)
    assert carry.digest(retained)==carry.digest(chosen)
    return dict(case=label,movie=retained.name,movie_sha256=carry.digest(chosen),trace_sha256=digest,
                matching_native_samples=len(rows),first_roof_gap_x=(cap_x(first)-carry.x16(replay[first]))/16,
                lock_gap_x=(cap_x(lock)-carry.x16(replay[lock]))/16,
                first_roof=describe(first,replay[first]),lock=describe(lock,replay[lock]))


def native(parent, base, play):
    plans = {}
    for delay, hold in product((1,2),range(1,9)):
        takeoff = INTERMEDIATE+delay+1
        changes = ((INTERMEDIATE+1,takeoff-1,"......B."),)
        plans[f"wait{delay}-a{hold}"] = (takeoff,carry.route(BRANCH,END,((7521,13),(takeoff,hold)),changes))
    schedule = [(label, pads) for label,(_,pads) in plans.items()]
    job = carry.job_for(parent,BRANCH,END,schedule,((BRANCH,END),))
    assert len(job["trials"]) == 16 and job["limits"]["max_emulated_frames"] <= 10_000
    traces, receipt = carry.batch("stair",parent,job,play)
    unchanged = traces.pop("baseline")
    assert all(base[f] == unchanged[f] for f in unchanged if f in base)
    observations, feasible = {}, []
    for label, rows in traces.items():
        takeoff,_ = plans[label]
        before, take, foot = (rows[f] for f in (takeoff-1,takeoff,INTERMEDIATE))
        assert (carry.x16(foot),foot[0xce],foot[0x1d],foot[0x57]) == (12097,48,0,0)
        assert not before[0x0d]&128 and before[0x700] < 16
        assert take[0x70a] == 112 and take[0x1d] == 1 and take[0x0d]&128
        assert all(carry.live(r) for r in rows.values())
        for f in range(BRANCH+1,END+1):
            assert stairs.wall.step(stairs.pose(rows[f-1]),rows[f][0x6fc]) == stairs.pose(rows[f]), (label,f)
        first = next((f for f,r in rows.items() if f>takeoff and r[0x1d]==0 and r[0xce]==32
                      and carry.x16(r)>=756*16),None)
        lock = next((f for f,r in rows.items() if r[0x6d6]==6),None)
        observations[label] = dict(launch=describe(takeoff,take), first_roof=describe(first,rows[first]) if first else None,
                                   lock=describe(lock,rows[lock]) if lock else None)
        if first and rows[first][0x70a]==112:
            feasible.append((-carry.x16(rows[END]),first,label))
    pinned = None
    if feasible:
        _, _, label = min(feasible)
        movie = OUT / "stair/candidates" / f"{label}.fm2"
        assert receipt["candidates"][movie.name] == carry.digest(movie)
        source, chosen = (carry.fm2.read_movie(p)[3] for p in (parent,movie))
        assert chosen[:BRANCH]==source[:BRANCH] and chosen[END:]==source[END:]
        assert all(a[::2]==b[::2] for a,b in zip(chosen,source,strict=True))
        pinned = finish_pin(label,traces[label],movie,play)
    return dict(advances=receipt["advances"], native_trace_sha256=receipt["trace_sha256"],
                native_force112_roof=len(feasible), trials=observations, pinned=pinned)


def run(play):
    parent, base, limit, control = gather()
    _, tiles, _, _, _ = slow.envelope.verified_setup()
    return dict(control=control, bound=compare(limit,tiles), actual=native(parent,base,play))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play",action="store_true")
    print(json.dumps(run(parser.parse_args().play),indent=2))
