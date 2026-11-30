#!/usr/bin/env python3
"""Use the second high pipe for a direct catwalk jump in stock NES 4-2."""

import argparse
from collections import Counter
import importlib.util
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E598"
E518 = EXP / "E518-four-two-early-high-pipe-chain"
E564 = EXP / "E564-four-two-early-low-pipe-launch"
PARENT = E518 / "candidates/third-high-pipe-repaired-suffix.fm2"
DONOR = E564 / "candidates/early-low-pipe.fm2"
FIRST, CATWALK, HANDOFF, END = 7380, 7431, 7465, 7940
A, B, RIGHT, CAP = 128, 64, 1, 40


spec = importlib.util.spec_from_file_location(
    "direct_catwalk_control", EXP / "E534-four-two-earlier-e278-lip-brake/brake.py")
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
carry, stairs = earlier.carry, earlier.stairs
earlier.OUT = carry.OUT = OUT


def pose(frame, state):
    return dict(frame=frame, x=state.x/16, y=state.y, motion=state.motion,
                state=state.state, fraction=state.fraction, previous_a=state.previous_a)


def ready(ram, world):
    return (ram[0x75f],ram[0x75c],ram[0x770],ram[0x772],ram[0x0e],ram[0x750],ram[0x751]) == (
        7,0,1,3,world,48,0)


def outcome(tape):
    events = {}
    for label, condition in (
        ("warp_room_lock", lambda raw: carry.live(raw) and raw[0x6d6] == 6),
        ("world_eight", lambda raw: ready(raw, 3)),
        ("playable_8_1", lambda raw: ready(raw, 8)),
    ):
        matched = next((f for f,r in tape.items() if condition(r)),None)
        events[label] = matched
    support = next((f for f,r in tape.items() if 7650<=f<=7665
                    and r[0x1d]==0 and r[0xce]==128 and 916*16<=carry.x16(r)<957*16),None)
    return dict(events, checkpoint_7710=carry.pose(7710,tape[7710]),
                right_pipe=carry.pose(support,tape[support]) if support is not None else None)


def authenticate():
    terrain = stairs.setup_terrain()
    old, old_trace = carry.pin_samples(PARENT, LOCAL / "E518/fceux-repaired-minimal")
    new, new_trace = carry.pin_samples(DONOR, LOCAL / "E564/fceux-early-low-pipe-offscreen")
    e518_receipt = carry.load(E518 / "evidence.json")["force_matched_suffix"]
    e564_receipt = carry.load(E564 / "evidence.json")["pinned"]
    assert (carry.digest(PARENT),old_trace) == (e518_receipt["movie_sha256"],e518_receipt["trace_sha256"])
    assert (carry.digest(DONOR),new_trace) == (e564_receipt["movie_sha256"],e564_receipt["trace_sha256"])
    p1, p2 = (carry.fm2.read_movie(path)[3] for path in (PARENT,DONOR))
    assert p1[:7410] == p2[:7410] and all(a[::2]==b[::2] for a,b in zip(p1,p2,strict=True))
    assert new[7161][0x0e] == 3 and new[7161][0x6ff] == 0
    assert all(new[f][0x750:0x752] == bytes((47,0)) for f in range(7161,7237))
    assert (carry.x16(new[7236]),new[7236][0xce],new[7236][0x0e]) == (384,176,8)
    assert not carry.live(new[7235])
    assert (carry.x16(old[FIRST]),old[FIRST][0xce],old[FIRST][0x1d],old[FIRST][0x57]) == (5473,48,0,40)
    assert (carry.x16(old[7410]),old[7410][0xce],old[7410][0x1d]) == (6673,80,0)
    assert (carry.x16(new[CATWALK]),new[CATWALK][0xce],new[CATWALK][0x1d]) == (7513,32,0)
    assert (carry.x16(old[CATWALK-1]),468*16-carry.x16(old[CATWALK-1])) == (7473,15)
    for x,y in ((352,80),(399,80),(416,112),(463,112),(480,64)):
        assert stairs.wall.solid(x,y), (x,y)
    assert not stairs.wall.solid(464,64)
    for f in range(FIRST+1,HANDOFF+1):
        for rows in (old,new):
            assert stairs.wall.step(stairs.pose(rows[f-1]),rows[f][0x6fc]) == stairs.pose(rows[f]), f
    reference = {name: outcome(rows) for name,rows in (("E518",old),("E564",new))}
    assert all(r["world_eight"]==7711 and r["playable_8_1"]==7933 for r in reference.values())
    return old,new,dict(terrain_sha256=terrain,e518_trace_sha256=old_trace,e564_trace_sha256=new_trace,
                         second_pipe=pose(FIRST,stairs.pose(old[FIRST])),
                         cap_x_before_catwalk=carry.x16(old[CATWALK-1])/16,
                         missing_sixteenths_on_7430=15,references=reference)


def plans(old):
    found, skips, evaluated = {},{},0
    date_counts, causes = Counter(),Counter()
    for takeoff,hold in product(range(7394,7403),range(8,33)):
        pads = tuple((B|RIGHT|A) if takeoff<=f<takeoff+hold else (B|RIGHT)
                     for f in range(FIRST+1,HANDOFF+1))
        trace = {FIRST:stairs.pose(old[FIRST])}
        launched, cap, first = True, True, None
        for f,pad in enumerate(pads,FIRST+1):
            prev = trace[f-1]
            if f==takeoff and (prev.state or prev.y!=48 or prev.previous_a):
                launched = False
                break
            state = stairs.wall.step(prev,pad)
            evaluated += 1
            trace[f] = state
            cap &= (state.motion[0]==CAP and state.x==carry.x16(old[f]))
            if f>takeoff and not state.state and first is None:
                first = f
        name = f"j{takeoff}-a{hold}"
        if not launched:
            causes["no_grounded_launch"]+=1
        elif first is None:
            causes["no_contact"]+=1
        elif trace[first].y!=32 or trace[first].x<468*16:
            causes[f"first_Y{trace[first].y}"]+=1
        else:
            causes["catwalk_cap" if cap else "catwalk_slow"]+=1
            if cap:
                phase = trace[first].fraction
                date_counts[first]+=1
                skips.setdefault((first,phase),name)
                found[name] = pads,trace,first
    assert sum(causes.values())==225 and evaluated<=22_000
    leaders = [label for _,label in sorted(skips.items())][:2]
    return found,leaders,dict(checks=evaluated,schedules=225,screen=causes,
                              different_catwalk_phases=len(skips),cap_direct_support_dates=date_counts,
                              selected={name:pose(found[name][2],found[name][1][found[name][2]]) for name in leaders})


def coast_match(plans, leaders, donor):
    chosen, comparisons, moves = {},{},0
    target = stairs.pose(donor[HANDOFF])
    for name in leaders:
        pads, expected, first = plans[name]
        current = {expected[FIRST]:()}
        for f,pad in enumerate(pads,FIRST+1):
            following = {}
            for old,history in current.items():
                for variant in (pad, pad & ~RIGHT):
                    moves += 1
                    assert moves<=150_000
                    after = stairs.wall.step(old,variant)
                    if (after.x,after.motion[0],after[3:]) != (expected[f].x,CAP,expected[f][3:]):
                        continue
                    replacement = history+((f,) if variant!=pad else ())
                    if after not in following or (len(replacement),replacement)<(len(following[after]),following[after]):
                        following[after] = replacement
            current = following
            assert expected[f] in current
        matches = [edits for state,edits in current.items() if (state.x,state.motion,state.previous_a)==(
            target.x,target.motion,target.previous_a)]
        edits = min(matches,key=lambda seq:(len(seq),seq)) if matches else None
        if edits is not None:
            sequence = tuple((pad & ~RIGHT if f in edits else pad) for f,pad in enumerate(pads,FIRST+1))
            tuned = {FIRST:expected[FIRST]}
            for f,pad in enumerate(sequence,FIRST+1):
                tuned[f] = stairs.wall.step(tuned[f-1],pad)
            chosen[name] = sequence,tuned,first
        comparisons[name] = dict(states=len(current),edits=edits,matched=bool(matches),
                                 original=pose(HANDOFF,expected[HANDOFF]))
    return chosen,dict(checks=moves,target=pose(HANDOFF,target),results=comparisons)


def donor_suffix():
    _, lines, indexes, _ = carry.fm2.read_movie(DONOR)
    return tuple(lines[indexes[f-1]].split(b"|")[2].decode("ascii") for f in range(HANDOFF+1,END+1))


def verify(old,donor,candidates,models,play):
    if not candidates:
        return None
    native_cases = {}
    for name,(sequence,states,first) in candidates.items():
        native_cases[name] = sequence,states,first
        model = models[name]
        if sequence != model[0]:
            native_cases[f"{name}-raw"] = model
    post = donor_suffix()
    schedules = [(name, tuple(map(earlier.mask,sequence))+post) for name,(sequence,_,_) in native_cases.items()]
    job = carry.job_for(PARENT,FIRST,END,schedules,((FIRST,END),))
    assert job["limits"]["max_emulated_frames"]<=11_000 and len(schedules)<=4
    rows, receipt = carry.batch("chain",PARENT,job,play)
    assert rows.pop("baseline")=={f:old[f] for f in range(FIRST,END+1)}
    observations = {}
    for name,tape in rows.items():
        _,modeled,first = native_cases[name]
        assert all(stairs.pose(tape[f])==modeled[f] for f in range(FIRST,HANDOFF+1))
        assert all((tape[f][0x75f],tape[f][0x75c],tape[f][0x0e],tape[f][0x57])==(3,1,8,CAP)
                   for f in range(FIRST,HANDOFF+1))
        assert all(not (tape[f][0xce]==80 and tape[f][0x1d]==0) for f in range(FIRST,HANDOFF+1))
        observations[name] = dict(outcome(tape),catwalk=pose(first,stairs.pose(tape[first])),
                                  low_pipe_checkpoint=pose(7410,stairs.pose(tape[7410])),
                                  phase=pose(HANDOFF,stairs.pose(tape[HANDOFF])))
    name = min(candidates,key=lambda label: (
        observations[label]["playable_8_1"] or 9999,observations[label]["world_eight"] or 9999,
        observations[label]["checkpoint_7710"]["x"],observations[label]["catwalk"]["frame"],label))
    tape = rows[name]
    assert all(stairs.pose(tape[f])==stairs.pose(donor[f]) for f in range(HANDOFF+1,7712))
    movie = OUT / "chain/candidates" / f"{name}.fm2"
    assert carry.digest(movie)==receipt["candidates"][movie.name]
    base, edits = (carry.fm2.read_movie(path)[3] for path in (PARENT,movie))
    assert edits[:FIRST]==base[:FIRST] and edits[END:]==base[END:]
    assert all(a[::2]==b[::2] for a,b in zip(base,edits,strict=True))
    pinned, sha = earlier.original_start(movie,"direct-catwalk",7161,END,play)
    assert all(pinned[f]==ram for f,ram in tape.items())
    assert pinned[7161][0x0e]==3 and pinned[7161][0x6ff]==0
    assert all(pinned[f][0x750:0x752]==bytes((47,0)) for f in range(7161,7237))
    assert (pinned[7236][0x0e],pinned[7236][0xce])==(8,176)
    saved = HERE / "candidates/high-pipe-direct-catwalk.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie,saved)
    assert carry.digest(saved)==carry.digest(movie)
    return dict(native_advances=receipt["advances"],native_trace_sha256=receipt["trace_sha256"],tapes=observations,
                pinned=dict(label=name,movie=saved.name,sha256=carry.digest(saved),trace_sha256=sha,
                            matching_native_samples=len(tape),final=observations[name]))


def run(play):
    old,donor,controls = authenticate()
    grid,leaders,screen = plans(old)
    matched,matching = coast_match(grid,leaders,donor)
    physical = verify(old,donor,matched,grid,play)
    return dict(controls=controls,screen=screen,friction_matching=matching,physical=physical)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play",action="store_true")
    print(json.dumps(run(parser.parse_args().play),indent=2))
