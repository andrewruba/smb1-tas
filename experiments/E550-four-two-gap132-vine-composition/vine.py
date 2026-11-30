#!/usr/bin/env python3
"""Check the real gap-132 lift, vine, and pipe continuation in NES 4-2."""

from itertools import product
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "local/experiments/E550"
FIRST, ALLOCATION, LAST = 7006, 7086, 7174
RB, A = 65, 128

sys.path.insert(0, str(HERE.parent / "E549-four-two-gap132-earlier-running-hop"))
from hop import carry, controls as gap_controls, PARENTS, window


def plants(ram):
    return [ram[0x6e+i]*256 + ram[0x87+i] for i in range(6) if ram[0x0f+i] and ram[0x16+i] == 13]


def vine_active(ram):
    return ram[0x398] and ram[0x14] and ram[0x1b] == 47


def pace(f, ram, root):
    x = carry.x16(ram)
    return (carry.live(ram) and ram[0x57] == 40 and x == root+40*(f-FIRST)
            and x//16 - carry.camera(ram) == 132)


def stock_controls():
    references, e466, proof = gap_controls()
    movie, lift = references[PARENTS[-1]]
    e468_folder = HERE.parent / "E468-four-two-gap-132-shore-source"
    e468 = e468_folder / "candidates/shallow-source-top.fm2"
    archived, sha = carry.pin_samples(e468, OUT.parent / "E468/fceux-near-7067-a30-tall-7108")
    proof_e468 = carry.load(e468_folder / "evidence.json")["cases"]["near-7067-a30-tall-7108"]
    assert (carry.digest(e468), sha) == (proof_e468["movie_sha256"], proof_e468["trace_sha256"])
    assert all(archived[f] == row for f, row in e466.items() if f in archived and f <= 7063)
    assert all(1352 in plants(archived[f]) for f in (7158, 7160))
    root = carry.x16(lift[FIRST])
    assert (root, lift[FIRST][0x1d], lift[FIRST][0x57]) == (15271, 0, 40)
    assert all(pace(f, row, root) for f, row in lift.items() if f >= FIRST)
    return movie, lift, root, dict(e436=proof[PARENTS[-1]], e466=proof["dry_shore"],
                                   e468_movie_sha256=carry.digest(e468), e468_trace_sha256=sha)


def batch(name, movie, original, end, plans, budget):
    carry.OUT = OUT
    named = ((label, carry.route(FIRST, end, jumps)) for label, jumps in plans.items())
    job = carry.job_for(movie, FIRST, end, named, ((FIRST, end),))
    assert job["limits"]["max_emulated_frames"] <= budget
    rows, proof = carry.batch(name, movie, job, True)
    baseline = rows.pop("baseline")
    assert all(baseline[f] == original[f] for f in range(FIRST, max(original)+1))
    return rows, proof


def item(f, row):
    return dict(carry.pose(f, row), plants=plants(row), vine=bool(vine_active(row)))


def scan_vine(movie, stock, root):
    plans = {}
    for frame, hold in product(range(7007, 7013), (12, 16, 20, 22, 24, 28, 32, 37)):
        prior = stock[frame-1]
        assert prior[0x1d] == 0 and prior[0xce] < 176 and not prior[0x0d] & A
        plans[f"j{frame}-a{hold}"] = ((frame, hold),)
    rows, receipt = batch("lift", movie, stock, ALLOCATION, plans, 12_000)
    qualified, grew = [], 0
    for name, tape in rows.items():
        formed = next((f for f, ram in tape.items() if vine_active(ram)), None)
        if formed is None:
            continue
        grew += 1
        shore = next((f for f in range(7034, 7067) if tape[f][0x1d] == 0 and tape[f][0xce] == 176
                      and carry.live(tape[f])), None)
        if (shore and all(pace(f, tape[f], root) for f in range(FIRST, shore+1))
                and all(1352 not in plants(ram) for ram in tape.values())):
            qualified.append((shore, formed, name))
    qualified.sort()
    seen, selected = set(), []
    for shore, formed, name in qualified:
        if formed not in seen:
            selected.append((name, plans[name]))
            seen.add(formed)
        if len(selected) == 2:
            break
    summary = dict(receipt={k:v for k,v in receipt.items() if k != "candidates"}, vine_contacts=grew,
                   plant_free_at_pace=len(qualified),
                   leaders=[dict(case=name, vine=item(formed, rows[name][formed]), shore=item(f, rows[name][f]))
                            for f, formed, name in qualified[:8]])
    return rows, selected, summary


def scan_pipes(movie, stock, prefixes, vine_rows, root):
    plans, origin = {}, {}
    alternatives = (((7067, 30), (7108, 20)), ((7068, 29), (7108, 20)), ((7067, 30), (7109, 20)))
    for name, vine in prefixes:
        for near, tall in alternatives:
            f = near[0]
            if vine_rows[name][f-1][0x1d] or vine_rows[name][f-1][0x0d] & A:
                continue
            label = f"{name}-near{near[0]}-tall{tall[0]}"
            plans[label] = vine + (near, tall)
            origin[label] = name
    rows, receipt = batch("pipes", movie, stock, LAST, plans, 9_000)
    ranking, outcomes = [], {}
    for name, tape in rows.items():
        near, tall = plans[name][-2:]
        assert all(tape[f] == vine_rows[origin[name]][f] for f in range(FIRST, near[0]))
        first_top = next((f for f in range(7130, LAST+1) if carry.live(tape[f]) and tape[f][0x1d] == 0
                          and tape[f][0xce] == 128 and carry.x16(tape[f]) >= 1332*16), None)
        candidates = [f for f in range(7150, LAST+1) if carry.live(tape[f]) and tape[f][0x1d] == 0
                      and tape[f][0xce] == 128 and carry.camera(tape[f]) <= 1216
                      and tape[f][0x750:0x752] == bytes((47, 0))]
        best = max(candidates, key=lambda f: (carry.x16(tape[f]), -f), default=None)
        still_plant_free = all(1352 not in plants(row) for row in tape.values())
        stem = dict(plans=plans[name], first_top=first_top, plant_free=still_plant_free,
                    full_pace_7160=pace(7160, tape[7160], root), tall_supported=tape[tall[0]-1][0x1d] == 0,
                    best_safe=item(best, tape[best]) if best else None)
        outcomes[name] = stem
        if still_plant_free and best:
            ranking.append((-carry.x16(tape[best]), best, name))
    best_case = min(ranking)[2] if ranking else None
    report = dict(receipt={k:v for k,v in receipt.items() if k != "candidates"}, outcomes=outcomes, best=best_case)
    return rows, receipt, report


def pin(movie, name, from_rows, limit):
    window.OUT, window.FIRST, window.LAST = OUT, FIRST, limit
    pinned, sha = window.pin(movie, name)
    assert all(pinned[f] == ram for f, ram in from_rows.items())
    target = HERE / "candidates/gap132-vine-source.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, target)
    return pinned, dict(movie=target.relative_to(HERE).as_posix(), movie_sha256=carry.digest(movie),
                        trace_sha256=sha, matches=len(from_rows))


def run():
    movie, stock, root, proof = stock_controls()
    vine_rows, leaders, vines = scan_vine(movie, stock, root)
    report = dict(controls=proof, vine=vines)
    if leaders:
        rows, receipt, pipes = scan_pipes(movie, stock, leaders, vine_rows, root)
        report["pipes"] = pipes
        if name := pipes["best"]:
            selected = OUT / "pipes/candidates" / f"{name}.fm2"
            assert carry.digest(selected) == receipt["candidates"][selected.name]
            _, saved = pin(selected, "gap132-vine-source", rows[name], LAST)
            report["pinned"] = saved
    return report


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
