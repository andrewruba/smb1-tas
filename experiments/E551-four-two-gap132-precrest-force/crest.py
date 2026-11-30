#!/usr/bin/env python3
"""Compare measured pre-crest forces with the earlier NES 4-2 restart."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
OUT = EXP.parent/"local/experiments/E551"
E479 = EXP/"E479-four-two-gap-133-restart"
E483 = EXP/"E483-four-two-paired-crest-prep"
E549 = EXP/"E549-four-two-gap132-earlier-running-hop"
E550 = EXP/"E550-four-two-gap132-vine-composition"
START, HANDOFF, FLOOR, HELD, CAP_DATE, END = 6887, 6932, 6944, 6947, 6964, 7054

spec = spec_from_file_location("e549", E549/"hop.py")
hop = module_from_spec(spec)
spec.loader.exec_module(hop)
carry, window = hop.carry, hop.window


def source_inputs(movie):
    _,lines,indices,pads = carry.fm2.read_movie(movie)
    text = [line.split(b"|")[2].decode("ascii").replace(" ",".") for line in (lines[i] for i in indices)]
    return text,pads


def measured_openings(base):
    earlier = carry.load(E479/"evidence.json")["earlier"]["paired_receipt"]
    pairs = carry.load(E483/"evidence.json")
    batches = (("E479","earlier-phase-with-crest",earlier),
               ("E483","coasts",pairs["receipt"]),
               ("E483","coasts-remaining",pairs["completion_receipt"]))
    source_text,source_pads = source_inputs(base)
    known, record, selected = {}, {}, set()
    for experiment,stage,expected in batches:
        archive = OUT.parent/experiment/stage
        receipt = carry.load(archive/"run.json")
        sha = carry.digest(archive/"trace.csv")
        assert receipt["status"] == "complete" and receipt["counters"] == expected["counters"]
        assert sha == expected["trace_sha256"] == receipt["outputs_sha256"]["trace.csv"]
        states = {}
        for label,f,row in carry.observed(archive):
            if f in (6924,6925,HANDOFF):
                states.setdefault(label,{})[f] = row
        admitted = 0
        for label,tape in states.items():
            row = tape[HANDOFF]
            if label == "baseline" or not (carry.live(row) and 799*16 <= carry.x16(row) < 800*16
                    and 65 <= row[0xce] <= 69 and (carry.camera(row),row[0x57],row[0x785]) == (680,0,16)):
                continue
            admitted += 1
            if row in selected:
                continue
            candidate = archive/"candidates"/f"{label}.fm2"
            assert carry.digest(candidate) == receipt["candidate_sha256"][candidate.name]
            text,pads = source_inputs(candidate)
            assert pads[:START] == source_pads[:START]
            assert all((a[0],a[2]) == (b[0],b[2]) for a,b in zip(pads[START:HANDOFF],source_pads[START:HANDOFF]))
            name = f"p{len(known):02}-{label}"
            known[name] = tuple(text[START:HANDOFF]+source_text[HANDOFF:FLOOR]),tape
            selected.add(row)
        record[f"{experiment}/{stage}"] = dict(trace_sha256=sha,admitted=admitted)
    assert len(known) <= 47
    return known,record


def original():
    proof = carry.load(E549/"evidence.json")["native"]["pinned"]
    movie = E549/proof["movie"]
    rows,sha = carry.pin_samples(movie,OUT.parent/"E549/fceux-earlier-wide-running")
    assert (carry.digest(movie),sha) == (proof["movie_sha256"],proof["trace_sha256"])
    assert (carry.x16(rows[CAP_DATE]),carry.x16(rows[END])) == (13596,17196)
    assert rows[FLOOR][0xce] == 112 and rows[FLOOR][0x785] == 4
    return movie,rows,dict(movie_sha256=carry.digest(movie),trace_sha256=sha,cap=carry.pose(CAP_DATE,rows[CAP_DATE]),
                           shore=carry.pose(END,rows[END]))


def floors(base, reference, openings):
    carry.OUT = OUT
    job = carry.job_for(base,START,FLOOR,((n,r[0]) for n,r in openings.items()),((6924,6925),(HANDOFF,HANDOFF),(FLOOR-1,FLOOR)))
    assert job["limits"]["max_emulated_frames"] <= 10_000
    rows,proof = carry.batch("floors",base,job,True)
    assert rows.pop("baseline")[FLOOR] == reference[FLOOR]
    poses, matched, admitted = {}, 0, 0
    for n,tape in rows.items():
        for f,measured in openings[n][1].items():
            assert tape[f] == measured
            matched += 1
        r = tape[FLOOR]
        if carry.live(r) and tape[FLOOR-1][0x1d] != 0 and (r[0xce],r[0x1d],r[0x490],r[0x785],carry.camera(r)) == (112,0,255,4,680):
            assert r[0x723] == 0
            admitted += 1
            poses.setdefault(window.motion(r),(n,tape))
    return poses,proof,dict(receipt=trimmed(proof),matched=matched,admitted=admitted,distinct=len(poses))


def trimmed(proof):
    return {k:v for k,v in proof.items() if k != "candidates"}


def candidate(name,proof):
    movie = OUT/proof["batch"]/"candidates"/f"{name}.fm2"
    assert carry.digest(movie) == proof["candidates"][movie.name]
    return movie


def choose(poses,reference):
    test = hop.Compare()
    all_options, qualifying = {}, []
    for name,tape in poses.values():
        trial = {FLOOR:tape[FLOOR]}|{f:reference[f] for f in range(FLOOR+1,6952)}
        options,_ = test.prepare(trial)
        floor_x,motion = window.motion(tape[FLOOR])
        all_options[name] = dict(floor_x16=floor_x,floor_force=motion[1],
                                 best_x16=max((-v[0] for v in options.values() if v[1] == -40),default=None))
        for (launch,arc),row in options.items():
            if -row[0] > carry.x16(reference[CAP_DATE]) and row[1] == -40:
                qualifying.append((row,launch,arc,name,tape))
    ranked = sorted(qualifying,key=lambda r:r[:4])
    leaders = [dict(source=label,launch=launch,arc=arc,x16=-rank[0],inputs=list(rank[-1]))
               for rank,launch,arc,label,_ in ranked[:6]]
    return ranked[:6],dict(moves=test.checks,qualifying=len(qualifying),options=all_options,leaders=leaders)


def replay(proposals, proof, reference):
    groups, total, outcomes, best = {},0,{},None
    for i,(rank,launch,arc,label,tape) in enumerate(proposals):
        for hold,edge in product((1,3),(6987,6988)):
            n = f"p{i}-a{hold}-edge{edge}"
            path = list(rank[-1])+[hop.RB]*(END-launch)
            for f in range(launch+1,launch+hold):
                path[f-FLOOR-1] |= hop.A
            path[edge-FLOOR-1] |= hop.A
            groups.setdefault(label,(tape,{}))[1][n] = tuple(map(window.controller_text,path)), -rank[0]
    for i,(label,(prefix,schedules)) in enumerate(groups.items()):
        source = candidate(label,proof)
        job = carry.job_for(source,FLOOR,END,((n,r[0]) for n,r in schedules.items()),((FLOOR,END),))
        total += job["limits"]["max_emulated_frames"]
        assert total <= 49_000
        rows,receipt = carry.batch(f"shore-{i}",source,job,True)
        assert rows.pop("baseline")[FLOOR] == prefix[FLOOR]
        trials = {}
        for n,tape in rows.items():
            assert carry.x16(tape[CAP_DATE]) == schedules[n][1]
            evidence = hop.shore_info(tape)
            trials[n] = evidence
            x = carry.x16(tape[END])
            if (evidence["shore"] and evidence["min_integer_gap"] >= 132 and carry.live(tape[END])
                    and (tape[END][0x57],tape[END][0xce],tape[END][0x1d]) == (40,176,0)
                    and x > carry.x16(reference[END])):
                score = x,-evidence["shore"]["frame"],n
                if best is None or score > best[0]:
                    best = score,candidate(n,receipt),prefix,tape
        outcomes[label] = dict(receipt=trimmed(receipt),paths=trials)
    return outcomes,best


def pin(best, reference):
    _,movie,prefix,native = best
    window.OUT,window.FIRST,window.LAST = OUT,START,END
    rows,sha = window.pin(movie,"precrest-lead")
    assert all(rows[f]==r for f,r in (prefix|native).items())
    target = HERE/"candidates/precrest-lead.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie,target)
    first_ahead = next(f for f in range(FLOOR,END+1) if carry.x16(rows[f]) > carry.x16(reference[f]))
    return target,dict(movie=target.relative_to(HERE).as_posix(),movie_sha256=carry.digest(target),trace_sha256=sha,
                        matches=len(prefix|native),first_ahead=first_ahead,
                        points={f:carry.pose(f,rows[f]) for f in (HANDOFF,FLOOR,HELD,first_ahead,CAP_DATE)},
                        **hop.shore_info({f:r for f,r in rows.items() if FLOOR<=f<=END}))


def vine(movie):
    spec = spec_from_file_location("e550", E550/"latch.py")
    branch = module_from_spec(spec)
    spec.loader.exec_module(branch)
    branch.OUT = OUT
    stock_movie = OUT.parent/"E550/gap132-combined-vine-source.fm2"
    stock,sha = carry.pin_samples(stock_movie,OUT.parent/"E550/fceux-combined-vine-source-offscreen")
    reference = carry.load(E550/"entry-evidence.json")["composition"]
    assert (carry.digest(stock_movie),sha) == (reference["movie_sha256"],reference["trace_sha256"])
    text,pads = source_inputs(stock_movie)
    donor = source_inputs(movie)[1]
    assert all((a[0],a[2]) == (b[0],b[2]) for a,b in zip(pads[CAP_DATE:7163],donor[CAP_DATE:7163]))
    changed = branch.write(movie,{f:text[f-1] for f in range(CAP_DATE+1,7164)},OUT/"precrest-vine.fm2")
    rows,trace_sha = branch.original_start(changed,"precrest-vine",CAP_DATE,7163)
    plant_free = not any(branch.source_plant(r) for f,r in rows.items() if f >= 7031)
    vine_date = next((f for f,r in rows.items() if r[0x398] and r[0x1b] == 47),None)
    delta = carry.x16(rows[7160])-carry.x16(stock[7160])
    retained = plant_free and vine_date and delta>0 and all(
        carry.live(r) and r[0x57]==40 and carry.x16(r)//16-carry.camera(r)>=132
        and carry.x16(r)-carry.x16(stock[f])==delta for f,r in rows.items())
    points = {f:carry.pose(f,rows[f]) for f in (7002,7031,7059,7157,7160,7163)}
    assert rows[7002][0x19] == 0x27 and rows[7002][0x3a5] == 3 and rows[7002][0x1d] == 0
    entry = None
    if retained:
        ready = HERE/"candidates/precrest-vine.fm2"
        shutil.copyfile(changed,ready)
        entry = source_entry(branch,ready,rows)
    return dict(plant_free=plant_free,vine=vine_date,delta_x16=delta,retained=bool(retained),trace_sha256=trace_sha,
                movie_sha256=carry.digest(changed),points=points,entry=entry)


def adjusted_input(brake, root, inherited, alternate, checks):
    alternatives = {(f,alternate[f-1]) for f in inherited if alternate[f-1] != inherited[f]}
    for check in checks.values():
        for leader in check["leaders"]:
            alternatives.update((f,pad) for f,pad in enumerate(leader["pads"],check["start"]["frame"]+1)
                                if f in inherited and inherited[f] != pad)
    assert len(alternatives) <= 7
    checked, eligible = [], []
    for frame,update in sorted(alternatives):
        recipe = inherited | {frame:update}
        state, x = brake.movement(root), carry.x16(root)
        for date,pad in recipe.items():
            raw = sum(1<<i for i,p in enumerate(pad) if p != ".")
            state = brake.step(state,*brake.input_class(raw,True,True))
            eligible_now = date == 7168 and brake.extra_pace(x,state[0],132)==0
            x += state[0]
            if state[0] < 0 or x//16-132 > 1216:
                break
        checked.append(dict(frame=frame,pad=update,checked_through=date,x16=x,raw=state[0],safe=eligible_now))
        if eligible_now:
            eligible.append((frame,recipe))
    return checked,eligible[0] if eligible else (None,None)


def source_entry(branch, movie, approach):
    reference = carry.load(E550/"entry-evidence.json")
    stock = E550/reference["retained"]["movie"]
    assert carry.digest(stock) == reference["retained"]["movie_sha256"]
    inputs,stock_pads = source_inputs(stock)
    _,actual_pads = source_inputs(movie)
    assert all((a[0],a[2]) == (b[0],b[2]) for a,b in zip(stock_pads[7157:7168],actual_pads[7157:7168]))
    inherited = {f:inputs[f-1] for f in range(7158,7169)}

    def replay_entry(label, plan):
        candidate = branch.write(movie,plan,OUT/f"precrest-{label}.fm2")
        rows,sha = branch.original_start(candidate,f"precrest-{label}",7157,7248)
        assert rows[7157] == approach[7157]
        latch = next((f for f in range(7158,7174) if rows[f][0x0e] == 3),None)
        room = next((f for f in range(7174,7249) if carry.live(rows[f]) and carry.camera(rows[f])==0
                     and rows[f][0x750:0x752]==bytes((47,0))),None)
        expected = bytes((47,0))
        descent = latch and all(carry.camera(rows[f]) == carry.camera(rows[latch])
                                and rows[f][0x6ff] == 0 and rows[f][0x750:0x752] == expected
                                for f in range(latch,latch+49))
        same_destination = bool(latch and room and all(rows[f][0x750:0x752] == expected for f in range(latch,room+1)))
        safe = bool(same_destination and descent and carry.camera(rows[latch])<=1216)
        report = dict(inputs=plan,latch=carry.pose(latch,rows[latch]) if latch else None,intended_room=room,
                      safe=safe,same_destination=same_destination,trace_sha256=sha,movie_sha256=carry.digest(candidate))
        if latch:
            report["first_descent"] = carry.pose(latch+1,rows[latch+1])
        return candidate,report

    lead, inherited_result = replay_entry("inherited-entry",inherited)
    result = dict(inherited=inherited_result)
    winner = inherited_result
    if not winner["safe"]:
        other_movie = OUT.parent/"E550/vine-source-7168.fm2"
        assert carry.digest(other_movie) == reference["attempts"]["vine"]["movie_sha256"]
        modeled,(frame,adapted) = adjusted_input(branch.brake,approach[7157],inherited,
                                               source_inputs(other_movie)[0],reference["checks"])
        result["single_row_predictions"] = modeled
        if adapted is not None:
            lead,winner = replay_entry("one-row-entry",adapted)
            result["adjusted"] = dict(frame=frame,**winner)
    if not winner["safe"]:
        exact = branch.scan(approach)
        assert exact and exact["evaluations"] <= 1_500_000
        result["exact"] = exact
        if exact["leaders"]:
            predicted = exact["leaders"][0]
            plan = dict(enumerate(predicted["pads"],exact["start"]["frame"]+1))
            lead,winner = replay_entry("exact-entry",plan)
            result["exact_replay"] = winner
            if winner["safe"]:
                assert (winner["latch"]["frame"],winner["latch"]["x"],winner["latch"]["camera"]) == (
                    predicted["frame"],predicted["x"],predicted["camera"])
    if winner["safe"]:
        target = HERE/"candidates/precrest-intended-source.fm2"
        shutil.copyfile(lead,target)
        result["retained"] = dict(movie=target.relative_to(HERE).as_posix(),**winner)
    return result


def run():
    base,reference,control = original()
    openings,notes = measured_openings(base)
    poses,proof,support = floors(base,reference,openings)
    proposals,model = choose(poses,reference)
    trials,best = replay(proposals,proof,reference)
    pinned,composition = None,None
    if best:
        movie,pinned = pin(best,reference)
        composition = vine(movie)
    return dict(control=control,opening=notes,support=support,model=model,native=trials,pinned=pinned,vine=composition)


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
