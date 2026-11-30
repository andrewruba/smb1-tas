#!/usr/bin/env python3
"""Compare the first far-shore foot in stock NES Super Mario Bros. 4-2."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPS = HERE.parent
OUT = ROOT/"local/experiments/E597"
E594 = EXPS/"E594-four-two-fast-stack-shelf-rehop"
spec = spec_from_file_location("previous_shore",E594/"rehop.py")
prior = module_from_spec(spec)
spec.loader.exec_module(prior)
older, carry, foot = prior.older, prior.carry, prior.foot
START, FIRST, LAST, GATE = 6974,7014,7023,7160
RB, A, LB = prior.RB, prior.A, ".L....B."
PIXEL, CAP, MOUTH = 16,40,1348*16


def archive(directory, report_key, pin_dir):
    report = carry.load(directory/"evidence.json")[report_key]
    path = directory/report["movie"]
    rows, sha = carry.pin_samples(path,OUT.parent/pin_dir)
    assert sha==report["trace_sha256"] and carry.digest(path)==report["movie_sha256"]
    return path, rows, dict(movie_sha256=carry.digest(path),trace_sha256=sha)


def authenticate():
    movie, control, e594 = archive(E594,"pin","E594/fceux-fast-stack-rehop")
    _, wide, e590 = archive(EXPS/"E590-four-two-late-wide-strip","pin","E590/fceux-late-wide-shore")
    folder = OUT.parent/"E594/second-brick"
    receipt = carry.load(folder/"run.json")
    sha = carry.digest(folder/"trace.csv")
    known = carry.load(E594/"evidence.json")
    assert receipt["status"]=="complete" and sha==known["receipt"]["trace_sha256"]==receipt["outputs_sha256"]["trace.csv"]
    alternative, selected = "a10-on-6966","a3-on-6976"
    rows = {}
    for case, f, row in carry.observed(folder):
        if case==selected:
            assert row==control[f]
        if case==alternative:
            rows[f] = row
    candidate = folder/"candidates"/f"{alternative}.fm2"
    assert carry.digest(candidate)==receipt["candidate_sha256"][candidate.name]
    assert carry.x16(control[7015])==carry.x16(rows[7015])==16001
    assert (control[7015][0xce],rows[7015][0xce],control[7015][0x1d],rows[7015][0x1d])==(176,176,0,0)
    terrain = {x:older.tile(control[FIRST],x,208) for x in (976,992,1008,1024)}
    assert list(terrain.values())==[0,0,84,84]
    e594=dict(e594,alternative_movie=carry.digest(candidate),native_trace=sha)
    views = {name:{f:point(tape[f],f) for f in range(FIRST,7021)}
             for name,tape in (("e594",control),("equal_shore",rows),("e590",wide))}
    return movie,control,dict(e594=e594,e590=e590,terrain=terrain,views=views)


def point(row, frame):
    fields = ("frame","x","y","camera","separation","state","speed","y_speed","force","timer","collision")
    d = carry.pose(frame,row)
    return {k:d[k] for k in fields}


def screen(route, control):
    cases = {}
    for date,length,brake in product(range(6975,6978),range(2,5),(0,4,5,6)):
        # In the variants with a later A press the old 6976 press is
        # removed, so use the actual playback to verify grounded launch.
        name = f"a{length}-on-{date}-brake{brake}"
        cases[name] = tuple(A if date<=f<date+length else LB if 7014-brake<=f<=7013 else RB
                            for f in range(START+1,LAST+1))
    assert len(cases)==36
    foot.OUT = OUT
    paths, receipt = foot.replay("shore-contact",route,control,START,LAST,cases,9_000)
    assert all(control[f]==r for f,r in paths["a3-on-6976-brake0"][1].items())
    return paths,receipt


def examine(tape, date):
    launch = tape[date]
    assert (tape[date-1][0x1d],tape[date-1][0xce],tape[date-1][0x57])==(0,112,40)
    assert launch[0x1d]==1 and carry.signed(launch[0x9f])<0
    first_lift = next((f for f in range(date+1,LAST+1) if prior.previous.supported_on_lift(tape[f],f)),None)
    first_foot = next((f for f in range(FIRST,LAST+1) if carry.live(tape[f]) and tape[f][0x1d]==0
                       and tape[f][0xce] in (176,192) and carry.x16(tape[f])>=996*16),None)
    crossing = next((f for f in range(date+1,LAST+1) if carry.x16(tape[f])>=996*16),None)
    gaps = sorted({carry.x16(tape[f])//16-carry.camera(tape[f]) for f in range(FIRST,LAST+1)})
    stops, deep = [],[]
    for f in range(date+1,LAST+1):
        sample = tape[f]
        if (sample[0x785],sample[0x57])!=(16,0):
            continue
        stops.append(f)
        if not (f>=FIRST and 181<=sample[0xce]<=191 and carry.signed(tape[f-1][0x9f])>=0):
            continue
        correction = -1 if sample[0x490]==254 else 1
        pre_x = carry.x16(sample)-PIXEL*correction
        if any(older.tile(sample,pre_x//16+offset,208)==84 for offset in (3,12)):
            deep.append(f)
    dates = sorted({FIRST-1,FIRST,FIRST+1,LAST,first_lift,first_foot,*stops}-{None})
    return dict(lift=first_lift,foot=first_foot,first_x996=crossing,gaps=gaps,stops=stops,deep=deep,
                alive=carry.live(tape[LAST]),
                points={f:point(tape[f],f) for f in dates})


def bounds(control, outcomes, paths):
    checks = 0

    @cache
    def remaining(raw, steps):
        nonlocal checks
        if not steps:
            return 0
        pace = min(CAP,raw+2)
        checks += 1
        if steps==1:
            return pace
        checks += 2
        return max(pace+remaining(pace,steps-1),
                   PIXEL+remaining(0,steps-1),
                   pace-PIXEL+remaining(0,steps-1))

    optimistic = {}
    for date in range(FIRST,LAST+1):
        assert carry.x16(control[date])-carry.x16(control[date-1])==CAP
        optimistic[date] = carry.x16(control[date])+PIXEL+remaining(0,GATE-date)
    at_contacts = {}
    for label, p in outcomes.items():
        tape = paths[label][1]
        for date in p["stops"]:
            x = carry.x16(tape[date])
            at_contacts[f"{label}/{date}"] = dict(x16=x,immediate_cap=x+CAP*(GATE-date),
                                                  relaxed_x16=x+remaining(0,GATE-date))
    assert checks<=100_000
    viable = [n for n,r in at_contacts.items() if r["relaxed_x16"]>=MOUTH]
    return dict(checks=checks,favorable_first_reset=optimistic,actual=at_contacts,viable=viable,
                ordinary_cap=carry.x16(control[LAST])+CAP*(GATE-LAST))


def run():
    movie,control,auth = authenticate()
    paths, proof = screen(movie,control)
    outcomes = {n:examine(tape,int(n.split("-")[2])) for n,(_,tape) in paths.items()}
    return dict(authenticated=auth,receipt=proof,outcomes=outcomes,source_bound=bounds(control,outcomes,paths))


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
