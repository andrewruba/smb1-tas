#!/usr/bin/env python3
"""Compare real controller remainders at the shifted 4-2 brick stops."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/"local/experiments/E582"
E578 = HERE.parent/"E578-four-two-later-walking-foot"
spec = spec_from_file_location("e578_foot",E578/"foot.py")
foot = module_from_spec(spec)
spec.loader.exec_module(foot)
older, carry, window = foot.older, foot.carry, foot.window
COMMON, PHASE, LAST, SHORE = 6887, 6918, 6965, 7055
B, LB, RB = foot.B, foot.LB, foot.RB


def authenticate():
    origins, proof = foot.authenticate()
    report = carry.load(E578/"evidence.json")
    native = foot.OUT/"offset"
    ref = carry.load(native/"run.json")
    sha = carry.digest(native/"trace.csv")
    assert ref["status"] == "complete" and sha == ref["outputs_sha256"]["trace.csv"] == report["offsets"]["receipt"]["trace_sha256"]
    assert ref["hashes_sha256"]["movie"] == carry.digest(older.MOVIE)
    witness = ROOT/report["pin"]["path"]
    original, pinned_sha = carry.pin_samples(witness,foot.OUT/"fceux-later-walking-foot")
    assert pinned_sha == report["pin"]["trace_sha256"] and carry.digest(witness) == report["pin"]["movie_sha256"]
    branches = ("dx24-0-a16","dx24-0-a17")
    paths = {name:{} for name in branches}
    for name, frame, row in carry.observed(native):
        if name in paths:
            paths[name][frame] = row
    seeds = {}
    for offset, name in enumerate(branches):
        movie = native/"candidates"/f"{name}.fm2"
        assert carry.digest(movie) == ref["candidate_sha256"][movie.name]
        first, tape = 6924+offset, paths[name]
        assert (carry.x16(tape[first]),carry.camera(tape[first]),tape[first][0xce],tape[first][0x785]) == (
            12647+24*offset,679+offset,54-offset,16)
        assert (tape[PHASE][0x57],tape[PHASE][0x33]) == (24,3)
        seeds[offset] = movie,tape
    assert paths[branches[1]][6925] == original[6925]
    return origins["e479"], seeds, original, dict(parent=proof,offset_trace=sha,original_trace=pinned_sha,
                 witness_sha256=carry.digest(witness),seed_movies={str(d):carry.digest(m) for d,(m,_) in seeds.items()})


def plans_for(ref,seeds):
    plans, classes = {}, {}
    shared = carry.fm2.read_movie(ref)[3]
    stock = older.p1(ref)
    for delay, (movie, known) in seeds.items():
        movie_rows = carry.fm2.read_movie(movie)[3]
        assert movie_rows[:COMMON] == shared[:COMMON]
        assert all((a[0],a[2])==(b[0],b[2]) for a,b in zip(movie_rows[COMMON:LAST],shared[COMMON:LAST]))
        stop = 6924+delay
        clear = next(f for f in range(6930,6941) if known[f][0xce]>=72)
        assert clear == 6934+delay
        seed = older.p1(movie)
        for charged, release in product(range(stop-PHASE+1),(clear-1,clear)):
            seq = list(seed[COMMON:stop])
            for f in range(stop-charged+1,stop+1):
                i = f-COMMON-1
                assert seq[i].startswith(".")
                seq[i] = "R"+seq[i][1:]
            seq.extend([LB]+[B]*(release-stop-2))
            seq.extend(RB if f<6942+delay else stock[f-delay-1] for f in range(release,LAST+1))
            assert len(seq)==LAST-COMMON
            label = f"a{16+delay}-r{release}-c{charged}"
            plans[label] = tuple(seq)
            classes[label] = (delay,charged,release)
    assert len(plans)==30
    return plans,classes


def moments(tape,delay):
    stop, lower = 6924+delay, 6944+delay
    last_east = next((f for f in range(6934+delay,stop,-1)
                      if (tape[f][0x785],tape[f][0x57],tape[f][0x490])==(16,0,253)
                      and carry.x16(tape[f])>carry.x16(tape[f-1])),None)
    held = next((f for f in range(LAST,stop,-1) if tape[f][0x785]==1),None)
    floor = next((f for f in range(lower,LAST+1) if (tape[f][0xce],tape[f][0x1d])==(112,0)),None)
    points = [f for f in (stop,stop+1,last_east,floor,held,6964,LAST) if f is not None]
    fields = ("frame","x","y","camera","separation","speed","state","force","timer","collision")
    observations = {}
    for f in sorted(set(points)):
        pose = carry.pose(f,tape[f])
        observations[f] = {name:pose[name] for name in fields}
    return dict(last_east=last_east,held=held,lower=floor,points=observations)


def compare(ref, control, origins, original):
    global_plan, classes = plans_for(ref,origins)
    foot.OUT = OUT
    data, receipt = foot.replay("force-phases",ref,control,COMMON,LAST,global_plan,10_000)
    summaries = {}
    for label, (_, tape) in data.items():
        delay,charged,release = classes[label]
        _,known = origins[delay]
        stop = 6924+delay
        assert all((carry.x16(tape[f]),carry.camera(tape[f]),tape[f][0xce]) ==
                   (carry.x16(known[f]),carry.camera(known[f]),known[f][0xce]) for f in range(PHASE,stop+1))
        assert (tape[stop][0x57],tape[stop][0x785],tape[stop][0x705]) == (0,16,(204+160*charged)%256)
        if not charged and delay==1 and release==6935:
            assert all(tape[f] == original[f] for f in range(COMMON,6942))
        summaries[label] = moments(tape,delay)
    return data, summaries, receipt


def pick(summaries):
    qualified = []
    for name,result in summaries.items():
        if not result["held"]:
            continue
        held, cap = result["points"][result["held"]],result["points"][LAST]
        if held["separation"]>=133 and cap["speed"]==40:
            qualified.append((cap["x"],held["separation"],held["x"],name))
    return max(qualified)[-1] if qualified else None


def shore(ref, control, seeds, selected):
    if not selected:
        return None, None, {}
    movie,tape = seeds[selected]
    delay = int(selected[1:3])-16
    inherited = older.p1(movie)
    stock = older.p1(ref)
    recipes = {}
    for tap in range(6987+delay,6990+delay):
        suffix = []
        for f in range(LAST+1,SHORE+1):
            if 6987+delay<=f<6990+delay:
                suffix.append(RB[:-1]+("A" if tap==f else "."))
            else:
                suffix.append(stock[f-delay-1])
        recipes[f"edge-{tap}"] = inherited[COMMON:LAST]+tuple(suffix)
    carry.OUT = OUT
    job = carry.job_for(ref,COMMON,SHORE,recipes.items(),((COMMON,SHORE),))
    assert len(job["trials"])==3 and job["limits"]["max_emulated_frames"] <= 9_000
    rows, receipt = carry.batch("shore",ref,job,True)
    baseline = rows.pop("baseline")
    assert all(baseline[f]==control[f] for f in range(COMMON,7055))
    results = {}
    for label, state in rows.items():
        candidate = OUT/"shore/candidates"/f"{label}.fm2"
        assert carry.digest(candidate)==receipt["candidates"][candidate.name]
        results[label] = candidate,state
    proof = {}
    for label, (_, state) in results.items():
        assert all(state[f]==tape[f] for f in range(COMMON,LAST+1))
        final = carry.pose(SHORE,state[SHORE])
        floor = next((f for f in range(7018,SHORE+1) if (state[f][0xce],state[f][0x1d])==(176,0)),None)
        proof[label] = dict(first_shore=floor,final=final,dry=carry.live(state[SHORE]) and
                            (final["state"],final["y"],final["speed"],final["separation"]) == (0,176,40,133))
    admitted = [n for n, v in proof.items() if v["dry"]]
    best = max(admitted, key=lambda n:(proof[n]["final"]["x"],-proof[n]["first_shore"],n)) if admitted else None
    receipt.pop("candidates")
    return best, dict(receipt=receipt,observed=proof), results


def pin(name, movie, tape, late):
    window.OUT, window.FIRST, window.LAST = OUT, COMMON, max(tape)
    observed, sha = window.pin(movie,"shifted-gap")
    assert observed == tape
    target = HERE/"candidates"/("shifted-gap133-shore.fm2" if late else "shifted-gap133-cap.fm2")
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie,target)
    points = list(range(6924,6927))+list(range(6933,6936))+list(range(6944,6950))+[6964,6965,max(tape)]
    if late:
        first_floor = next(f for f in range(7018,SHORE+1) if (tape[f][0xce],tape[f][0x1d])==(176,0))
        points.append(first_floor)
    return dict(name=name,path=str(target.relative_to(HERE)),movie_sha256=carry.digest(target),trace_sha256=sha,
                matches=len(tape),observed={f:carry.pose(f,tape[f]) for f in sorted(set(points))})


def run():
    (ref,control), seeds, original, auth = authenticate()
    routes, summaries, receipt = compare(ref,control,seeds,original)
    selected = pick(summaries)
    shore_name, carry_evidence, through_shore = shore(ref,control,routes,selected)
    if shore_name:
        replay = pin(f"{selected}/{shore_name}",*through_shore[shore_name],True)
    else:
        replay = pin(selected,*routes[selected],False) if selected else None
    return dict(authenticated=auth,sweep=receipt,phases=summaries,selected=selected,shore=carry_evidence,pin=replay,
                incumbent={f:carry.pose(f,control[f]) for f in (6948,6949,6964,6965,7054)})


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
