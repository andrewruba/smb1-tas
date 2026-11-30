#!/usr/bin/env python3
"""Carry the faster 4-2 shore over the vine and to the actual source feet."""

from collections import Counter
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
import shutil
import sys

from takeoff import HERE, OUT, E500, carry, window


SHORE = HERE / "candidates/faster-head-bump-shore.fm2"
LIFT, END, GATE = 6971, 7163, 7160
VINE_END, START, NEAR = 7059, 7052, 7100

sys.path.insert(0, str(E500))
spec = spec_from_file_location("e500_source", E500 / "source.py")
old = module_from_spec(spec)
spec.loader.exec_module(old)


def replay(stage, movie, first, last, recipes, control, budget):
    carry.OUT = OUT
    job = carry.job_for(movie,first,last,recipes.items(),((first,last),))
    assert job["limits"]["max_emulated_frames"] <= budget
    data, receipt = carry.batch(stage,movie,job,True)
    baseline = data.pop("baseline")
    assert all(baseline[f] == control[f] for f in baseline.keys() & control.keys())
    return data,receipt


def keep(trial, receipt, samples, name, frames):
    movie = OUT/receipt["batch"]/"candidates"/f"{trial}.fm2"
    assert receipt["candidates"][movie.name] == carry.digest(movie)
    window.OUT,window.FIRST,window.LAST = OUT,min(samples),max(samples)
    observed, dig = window.pin(movie,name)
    assert observed == samples
    target = HERE/"candidates"/f"{name}.fm2"
    shutil.copyfile(movie,target)
    return target, dict(trial=trial,movie=target.relative_to(HERE).as_posix(),matches=len(observed),
                        trace_sha256=dig,movie_sha256=carry.digest(target),
                        points={f:carry.pose(f,observed[f]) for f in frames})


def cleaned(receipt):
    return {k:v for k,v in receipt.items() if k != "candidates"}


def vine(control):
    cases = {}
    for launch, release, jump in product(range(6972,6975), range(6980,6984), range(6998,7001)):
        pads = list(carry.route(LIFT,VINE_END,[(launch,17),(jump,18)]))
        pads[release-LIFT-1] = carry.RIGHT
        cases[f"j{launch}-release{release}-vine{jump}"] = tuple(pads)
    assert len(cases) == 36
    traces, receipt = replay("vine",SHORE,LIFT,VINE_END,cases,control,10_500)
    promising = {}
    for n, rows in traces.items():
        active = [f for f,r in rows.items() if r[0x14] and r[0x1b] == 0x2f and r[0x73] == 4 and r[0x8c] == 0]
        if not active or any(old.source_plant(r) for r in rows.values()):
            continue
        support = rows[START]
        allocation = rows[VINE_END]
        if not carry.live(support) or (support[0xCE],support[0x1D],support[0x57]) != (176,0,40):
            continue
        if sum(map(bool,allocation[0x0f:0x14])) != 5:
            continue
        if all(carry.x16(rows[f]) == carry.x16(control[f]) for f in range(LIFT,7056)):
            promising[n] = min(active)
    if not promising:
        return None, None, dict(receipt=cleaned(receipt), qualifies={})
    chosen = min(promising,key=lambda n:(promising[n],n))
    movie,pin = keep(chosen,receipt,traces[chosen],"faster-gap123-vine",(LIFT,6998,7018,START,7055,VINE_END))
    return movie, traces[chosen], dict(receipt=cleaned(receipt),qualified=promising,pinned=pin)


@cache
def correction_grant(speed, updates):
    if not updates:
        return 0
    following = min(40,speed+2)
    normal = following + correction_grant(following,updates-1)
    if updates == 1:
        return normal
    return max(normal,16+correction_grant(0,updates-1))


def terminal_result(samples):
    safe = [(f,row) for f,row in samples.items() if 7144 <= f <= GATE and old.safe(row)]
    feet = [(f,row) for f,row in safe if (row[0xCE],row[0x1D]) == (128,0)]
    best = max(feet,key=lambda item:carry.x16(item[1]),default=None)
    stop = next(((f,row) for f,row in safe if row[0x785] == 16 and row[0x57] == 0),None)
    target = [f for f,row in feet if carry.x16(row) >= 1348*16]
    bound = carry.x16(stop[1]) + correction_grant(0,GATE-stop[0]) if stop else None
    return dict(stop=carry.pose(*stop) if stop else None, granted_x16=bound,
                foot=carry.pose(*best) if best else None,mouth=target)


def east_corrections(samples, first):
    return [carry.pose(f,row) for f,row in samples.items()
            if f > first and old.safe(row) and row[0x785] == 16 and row[0x490] == 253 and row[0x57] == 0
            and carry.x16(row) > carry.x16(samples[f-1])]


def after_stop(name, receipt, tape, stage="stop-restart", rehop=False):
    first = terminal_result(tape)["stop"]["frame"]
    movie = OUT/receipt["batch"]/"candidates"/f"{name}.fm2"
    assert receipt["candidates"][movie.name] == carry.digest(movie)
    pads = (carry.RIGHT,carry.BRAKE,carry.BOTH,carry.NEUTRAL)
    cases = {f"steer{n}": seq+(carry.RIGHT,)*(END-first-3) for n,seq in enumerate(product(pads,repeat=3))}
    data, proof = replay(stage,movie,first,END,cases,tape,8_600)
    result = {n: terminal_result(r) for n,r in data.items()}
    east = {n: east_corrections(samples,first) for n,samples in data.items()}
    last_east = [row for corrections in east.values() for row in corrections]
    mouths = [(n,f,proof) for n,r in result.items() for f in r["mouth"]]
    report = dict(receipt=cleaned(proof),eligible_mouths=len(mouths),east_samples=len(last_east),
                  repeated_east=sum(len(rows) >= 2 for rows in east.values()),
                  farthest_east=max(last_east,key=lambda row:(row["x"],-row["frame"]),default=None),
                  safe_shallow_count=sum(r["foot"] is not None for r in result.values()))
    if not rehop:
        return report,mouths

    if report["repeated_east"]:
        winner = max((n for n,r in east.items() if len(r) >= 2),key=lambda n:east[n][-1]["x"])
        _, report["pinned_east"] = keep(winner,proof,data[winner],"faster-gap123-two-east",
                                       (first,first+1,first+2,first+3,GATE))
    feet = [(f,n,r) for n, samples in data.items() for f,r in samples.items()
            if first < f <= 7150 and old.safe(r) and (r[0xCE],r[0x1D]) == (144,0)]
    best = max(feet,key=lambda item:(carry.x16(item[2]),-item[0]),default=None)
    if not best:
        return report,mouths
    f,n,pose = best
    launches = {}
    for when, duration, (direction, pad) in product((f+1,f+2),(1,2,3),(("r",carry.RIGHT),("l",carry.BRAKE))):
        movie_pads = list(cases[n][:f-first]) + [carry.RIGHT]*(END-f)
        movie_pads[when-first-1:when-first-1+duration] = ["R.....BA"]*duration
        movie_pads[when-first-1] = pad[:-1]+"A"
        launches[f"jump{when}-a{duration}-{direction}"] = tuple(movie_pads)
    tested, second = replay("earlier-interior-rehop",movie,first,END,launches,tape,7_500)
    assert proof["advances"]+second["advances"] <= 16_000
    assert all(samples[f] == pose for samples in tested.values())
    tested_results = {n:terminal_result(samples) for n,samples in tested.items()}
    mouths.extend((n,g,second) for n,r in tested_results.items() for g in r["mouth"])
    report["rehop"] = dict(receipt=cleaned(second),support=carry.pose(f,pose),
                           safe_shallow=sum(r["foot"] is not None for r in tested_results.values()),
                           deadline=max((carry.pose(GATE,r[GATE]) for r in tested.values() if old.safe(r[GATE])),
                                        key=lambda p:p["x"],default=None))
    return report,mouths


def source(movie, control):
    recipes = {f"n{f}-a{hold}":(f,hold) for f,hold in product(range(7053,7056),(29,31,33))}
    data, proof = replay("near",movie,START,NEAR,
                         {n:carry.route(START,NEAR,[jump]) for n,jump in recipes.items()},control,7_600)
    supports = old.support(data,recipes)
    recipes, roots = {}, {}
    for f, (_,n,near,row) in supports.items():
        for hold in range(16,22):
            label = f"{n}-t{f+1}-a{hold}"
            recipes[label] = carry.route(START,END,[near,(f+1,hold)])
            roots[label] = f,row
    assert len(recipes) <= 30 and recipes
    traces, receipt = replay("tall",movie,START,END,recipes,control,11_000)
    assert proof["advances"]+receipt["advances"] <= 19_000
    for name, (f,row) in roots.items():
        assert traces[name][f] == row
    result = {n:terminal_result(tape) for n,tape in traces.items()}
    mouths = [(n,f,receipt) for n,r in result.items() for f in r["mouth"]]
    stops = {n:r for n,r in result.items() if r["stop"] and not any(old.source_plant(row) for row in traces[n].values())}
    passing = {n:r for n,r in stops.items() if r["stop"]["frame"] >= 7145 and r["granted_x16"] >= 1348*16}
    capped = {n:r for n,r in result.items() if r["foot"] and not any(old.source_plant(row) for row in traces[n].values())}
    best = max(capped,key=lambda n:(capped[n]["foot"]["x"],n),default=None)
    notes = dict(near=cleaned(proof),tall=cleaned(receipt),stops=dict(Counter(r["stop"]["frame"] for r in stops.values())),
                 tested=result,pinned={},stop_restarts=None,support_dates=list(supports))
    if best:
        _, notes["pinned"]["safe_source"] = keep(best,receipt,traces[best],"faster-gap123-source",
                                                (START,7055,7096,7144,7145,7146,7147,7148,7151,GATE))
    if passing:
        name = max(passing,key=lambda n:(passing[n]["stop"]["frame"],passing[n]["stop"]["x"],n))
        _, notes["pinned"]["stop"] = keep(name,receipt,traces[name],"faster-gap123-source-stop",
                                         (7144,7145,7146,7147,7148,GATE))
        notes["stop_restarts"], extra = after_stop(name,receipt,traces[name])
        mouths.extend(extra)
    high = next((n for n,r in passing.items() if r["stop"]["y"] == 133),None)
    if high:
        notes["earlier_deep_foot"], extra = after_stop(high,receipt,traces[high],"earlier-deep-foot",rehop=True)
        mouths.extend(extra)
    if mouths:
        pending = [(str(OUT/r["batch"]/"candidates"/f"{n}.fm2"),f) for n,f,r in mouths]
        (OUT/"actual-mouths.json").write_text(json.dumps(pending,indent=2)+"\n")
        raise RuntimeError("Actual source mouth available for effective Down and destination replay")
    return notes


def run():
    control, sha = carry.pin_samples(SHORE,OUT/"fceux-faster-shore")
    assert carry.x16(control[7055]) == 17745
    movie, vine_rows, graft = vine(control)
    late = source(movie,vine_rows) if movie else None
    return dict(shore_movie=carry.digest(SHORE),shore_trace=sha,vine=graft,source=late)


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
