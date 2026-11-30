#!/usr/bin/env python3
"""Compare stock NES roof turns from the physically verified X769 warp room."""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E610"
E605 = EXP / "E605-four-two-last-catwalk-jump"
PARENT = E605 / "candidates/last-catwalk-jump.fm2"
FIRST, GATE, END = 7609, 7710, 7940
DATES = {7629:(7657,15105),7630:(7658,15061),7631:(7659,15004),7632:(7660,14988)}
REFERENCES = {
    7657: ("E442-four-two-right-pipe-phase-restart","early-right-pipe-return.fm2","fceux-early-carry-001"),
    7658: ("E471-four-two-conditional-world-eight-return","earlier-supported-return.fm2","pin-e278-coast-2"),
    7659: ("E564-four-two-early-low-pipe-launch","early-low-pipe.fm2","fceux-early-low-pipe-offscreen"),
    7660: ("E579-four-two-earlier-west-offset-turn","earlier-offset-return.fm2","fceux-earlier-offset-return"),
}

spec = importlib.util.spec_from_file_location("earlier_x769_turn", EXP / "E595-four-two-warp-lock-turn/warp_lock.py")
lock = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lock)
carry, earlier, roof, stairs, corner = lock.carry, lock.earlier, lock.roof, lock.stairs, lock.corner
lock.FIRST = lock.older.FIRST = earlier.START = FIRST
lock.DATES = DATES
lock.MAX_GROUND,lock.MAX_WIDTH = 350_000_000,2_000_000
earlier.OUT = carry.OUT = OUT


def projection(x, support):
    return x-sum(min(40,24+2*age) for age in range(1,GATE-support+1))


def authenticate():
    terrain_sha = stairs.setup_terrain()
    archive = LOCAL / "E605/fceux-last-7661-minimal"
    tape,trace = carry.pin_samples(PARENT,archive)
    proof = carry.load(E605 / "evidence.json")["pinned"]
    assert (carry.digest(PARENT),trace)==(proof["sha256"],proof["trace_sha256"])
    assert tape[7161][0x0e]==3 and tape[7161][0x6ff]==0 and carry.live(tape[7236])
    assert all(tape[f][0x750:0x752]==bytes((47,0)) for f in range(7161,7237))
    assert (carry.x16(tape[7596]),tape[7596][0x6d6],tape[7595][0x6d6])==(14110,6,0)
    assert (carry.x16(tape[FIRST]),tape[FIRST][0x57],tape[FIRST][0x705],tape[FIRST][0x416])==(14630,40,180,128)
    assert (carry.x16(tape[7660]),tape[7660][0xce],tape[7660][0x57],tape[7660][0x1d])==(14988,128,232,0)
    tiles = roof.terrain(tape[FIRST])
    x770, dx = carry.pin_samples(EXP / REFERENCES[7659][0] / "candidates" / REFERENCES[7659][1],
                                LOCAL / "E564" / REFERENCES[7659][2])
    assert (carry.camera(x770[7596]),carry.x16(x770[7596]),x770[7596][0x6d6]) == (770,14113,6)
    assert tiles == roof.terrain(x770[FIRST])
    for f in range(7596,7662):
        raw=tape[f]
        assert carry.live(raw) and carry.camera(raw)==769 and raw[0x6d6]==6
        assert roof.terrain(raw)==tiles and not any(raw[0x0f:0x15])
        if f>7596:
            assert stairs.wall.step(stairs.pose(tape[f-1]),raw[0x6fc])==stairs.pose(raw),f
    assert all(tiles[c,4] for c in range(54,60))
    assert all(not tiles[c,3] for c in range(54,62))
    assert not tiles[60,4] and not tiles[61,4]
    # Read the absolute pipe foot tiles from the live circular map.
    actual = tape[7660]
    assert all(actual[0x5d0+(x//16&15)+160-32]==v for x,v in ((800,16),(816,17)))
    assert all(x770[7659][0x5d0+(x//16&15)+160-32]==v for x,v in ((800,16),(816,17)))
    probes = lock.checked_roof(tape)
    return tape,tiles,dict(e605_trace_sha256=trace,e564_trace_sha256=dx,terrain_sha256=terrain_sha,
                    roof_probe_pairs=probes,matched_moves=7661-7596,e605_lock=carry.pose(7596,tape[7596]),
                    e564_lock=carry.pose(7596,x770[7596]),start=carry.pose(FIRST,tape[FIRST]),
                    restored=carry.pose(7660,tape[7660]))


def screen(tape,tiles,release):
    support,target = DATES[release]
    control = {f:corner.pose(tape[f]) for f in range(FIRST+1,support+1)} if release==7632 else None
    args = {180:(PARENT,tape[FIRST])},tape,release,support,target,control
    starts,_,anchor,report = lock.ground_search(*args)
    active = {p:i.to_bytes(3,"big") for i,p in enumerate(starts)}
    counts,work = {},0
    for f in range(release+1,support+1):
        if not active:
            break
        active,moves = earlier.falling(active,f,support,target,tape,tiles)
        work+=moves
        counts[f]=len(active)
        if control:
            assert control[f] in active
        if work>12_000_000 or len(active)>350_000:
            report["cutoff"]=f
            break
    if report["cutoff"] is not None:
        return dict(report,air_moves=work,air_widths=counts,supports=None,best_x=None),None
    best = min((p[0] for p in active),default=None)
    closest = {p:index for p,index in active.items() if p[0]==best}
    report.update(air_moves=work,air_widths=counts,supports=len(active),best_x=best/16 if best is not None else None,
                  landing_forces=sorted({p[1][1] for p in closest}),
                  x_values=sorted({p[0]/16 for p in active}),matched_e605=bool(control))
    if best is None or (support==7660 and best>=target):
        return report,None
    return report,(release,support,args,anchor,starts,closest)


def donor(support):
    directory,name,archive = REFERENCES[support]
    movie = EXP / directory / "candidates" / name
    rows,digest = carry.pin_samples(movie,LOCAL / directory[:4] / archive)
    pose = stairs.pose(rows[support])
    assert (pose.y,pose.state,pose.motion[0])==(128,0,-24)
    _,lines,indices,_ = carry.fm2.read_movie(movie)
    p1 = {f:lines[indices[f-1]].split(b"|")[2].decode("ascii") for f in range(support+1,END+1)}
    return movie,pose,p1,digest


def history(candidate,tape):
    release,support,args,anchor,starts,ends = candidate
    borrowed,motion,after,ref = donor(support)
    expected = min(ends,key=lambda p: (p[1]!=motion.motion,abs(p[1][1]-motion.motion[1]),p[1],ends[p]))
    path = ends[expected]
    previous = starts[int.from_bytes(path[:3],"big")]
    _,ground,origin,report = lock.ground_search(*args,capture=True)
    assert report["cutoff"] is None and origin==anchor
    _,before,checks = lock.recover_from_layers(ground,anchor,release,previous,tape)
    full=before+bytes((tape[f][0x6fc]&~3)|raw for f,raw in enumerate(path[3:],release+1))
    assert len(full)==support-FIRST
    old,other=(carry.fm2.read_movie(movie)[3] for movie in (PARENT,borrowed))
    assert all(a[::2]==b[::2] for a,b in zip(old,other,strict=True))
    details=dict(first_support=support,release=release,expected_x=expected[0]/16,
                 expected_motion=expected[1],matched_return_motion=expected[1]==motion.motion,
                 neighboring_force=motion.motion[1],donor_trace_sha256=ref,
                 predecessor_checks=checks,favorable_7710=projection(expected[0],support)/16)
    return full,after,expected,details


def ready(raw,engine):
    return tuple(raw[a] for a in (0x75f,0x75c,0x770,0x772,0x0e,0x750,0x751))==(7,0,1,3,engine,48,0)


def options(candidates,tape,play):
    if not candidates:
        return None
    picked=sorted(candidates,key=lambda r:(projection(next(iter(r[-1]))[0],r[1]),r[1]))[:2]
    turns,plans={},{}
    for item in picked:
        full,after,expected,details=history(item,tape)
        support=item[1]
        if projection(expected[0],support)<=812*16+15:
            # Give the favorable arrival its own earlier actual Down.
            after[GATE]=after[GATE+1] if "D" in after[GATE+1] else "..D....."
        label=f"support-{support}"
        plans[label]=tuple(map(earlier.mask,full))+tuple(after[f] for f in range(support+1,END+1))
        turns[label]=expected,details
    job=carry.job_for(PARENT,FIRST,END,plans.items(),((FIRST,END),))
    assert job["limits"]["max_emulated_frames"]<=10_000
    rows,receipt=carry.batch("return",PARENT,job,play)
    restored=rows.pop("baseline")
    assert all(restored[f]==tape[f] for f in range(FIRST,7662))
    observations={}
    for label,t in rows.items():
        expect,meta=turns[label]
        first=meta["first_support"]
        assert corner.pose(t[first])==expect
        assert next(f for f in range(FIRST+1,first+1) if t[f][0x1d]!=0)==meta["release"]
        for f in range(FIRST+1,first+1):
            raw=t[f]
            assert carry.live(raw) and carry.camera(raw)==769 and raw[0x6d6]==6
            assert stairs.wall.step(stairs.pose(t[f-1]),raw[0x6fc])==stairs.pose(raw)
        enter=next((f for f,r in t.items() if ready(r,3)),None)
        playable=next((f for f,r in t.items() if ready(r,8)),None)
        observations[label]=dict(meta,observed_support=carry.pose(first,t[first]),world_eight=enter,
                                 playable_8_1=playable,gate=carry.pose(GATE,t[GATE]),
                                 transition=carry.pose(enter,t[enter]) if enter else None)
    label=min(observations,key=lambda name:(
        observations[name]["playable_8_1"] or 9999,observations[name]["world_eight"] or 9999,
        observations[name]["gate"]["x"],name))
    movie=OUT / "return/candidates" / f"{label}.fm2"
    assert carry.digest(movie)==receipt["candidates"][movie.name]
    old,pads=(carry.fm2.read_movie(p)[3] for p in (PARENT,movie))
    assert old[:FIRST]==pads[:FIRST] and old[END:]==pads[END:]
    assert all(a[::2]==b[::2] for a,b in zip(old,pads,strict=True))
    pinned,digest=earlier.original_start(movie,label,7161,END,play)
    assert all(pinned[f]==r for f,r in rows[label].items())
    assert pinned[7161][0x0e]==3 and pinned[7161][0x6ff]==0 and carry.live(pinned[7236])
    assert all(pinned[f][0x750:0x752]==bytes((47,0)) for f in range(7161,7237))
    saved=HERE / "candidates/x769-roof-return.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,saved)
    assert carry.digest(saved)==carry.digest(movie)
    return dict(native_advances=receipt["advances"],native_trace_sha256=receipt["trace_sha256"],observations=observations,
                pinned=dict(case=label,movie=saved.name,sha256=carry.digest(saved),trace_sha256=digest,
                            matches=len(rows[label]),result=observations[label]))


def run(play):
    tape,tiles,proof=authenticate()
    results,candidates={},[]
    for release in DATES:
        report,candidate=screen(tape,tiles,release)
        results[release]=report
        if candidate:
            candidates.append(candidate)
    return dict(control=proof,comparisons=results,physical=options(candidates,tape,play))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play",action="store_true")
    print(json.dumps(run(parser.parse_args().play),indent=2))
