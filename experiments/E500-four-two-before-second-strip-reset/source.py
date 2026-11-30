#!/usr/bin/env python3
"""Check the pinned gap-123 vine movie at the stock 4-2 source pipe."""

from collections import Counter
from itertools import product
import json
import shutil

from approach import HERE, OUT, carry, window


MOVIE = HERE / "candidates/second-strip-gap123.fm2"
PIN = OUT / "fceux-gap123"
BRANCH, NEAR, END, GATE = 7052, 7100, 7163, 7160


def source_plant(ram):
    return any(ram[0x0F+i] and ram[0x16+i] == 0x0D and 256*ram[0x6E+i] + ram[0x87+i] == 1352
               for i in range(5))


def run_batch(name, end, recipes, control):
    carry.OUT = OUT
    job = carry.job_for(MOVIE, BRANCH, end, recipes.items(), ((BRANCH, end),))
    rows, receipt = carry.batch(name, MOVIE, job, True)
    baseline = rows.pop("baseline")
    assert all(baseline[f] == control[f] for f in range(BRANCH, 7060))
    return rows, receipt


def support(tapes, plans):
    chosen = {}
    for name, rows in tapes.items():
        if any(source_plant(row) for row in rows.values()):
            continue
        for f in range(7093, 7099):
            row = rows[f]
            if not (carry.live(row) and (row[0xCE], row[0x1D], row[0x57]) == (112, 0, 40)
                    and not row[0x6FC] & 128 and carry.x16(row)//16 - carry.camera(row) == 123):
                continue
            candidate = carry.x16(row), name, plans[name], row
            if f not in chosen or candidate[:2] > chosen[f][:2]:
                chosen[f] = candidate
    return dict(sorted(chosen.items())[:5])


def safe(row):
    return carry.live(row) and list(row[0x750:0x752]) == [47, 0] and carry.camera(row) <= 1216


def score(rows):
    stop = next((carry.pose(f, row) for f, row in rows.items() if 7140 <= f <= GATE and carry.live(row)
                 and row[0x57] == 0 and row[0x785] == 16 and 1300*16 <= carry.x16(row)), None)
    safe_rows = [(f, row) for f, row in rows.items() if 7140 <= f <= GATE and safe(row)]
    safe_shallow = [(f, row) for f, row in safe_rows if row[0x1D] == 0 and row[0xCE] == 128]
    farthest = max(safe_shallow, key=lambda item: (carry.x16(item[1]), -item[0]), default=None)
    mouths = [f for f, row in safe_shallow if carry.x16(row) >= 1348*16]
    crossings = [f for f in range(7140, END+1) if carry.camera(rows[f]) > 1216]
    plants = [f for f, row in rows.items() if source_plant(row)]
    return dict(first_stop=stop, farthest_shallow=carry.pose(*farthest) if farthest else None,
                at_mouth=mouths, first_camera_cross=min(crossings, default=None), plant=min(plants, default=None))


def run():
    control, sha = carry.pin_samples(MOVIE, PIN)
    assert (carry.x16(control[7055]), carry.camera(control[7055])) == (17742, 985)
    assert all(not source_plant(control[f]) for f in range(BRANCH, 7060))
    near_groups = {f"n{f}-a{held}": (f, held) for f, held in product(range(7053,7056), (29,31,33))}
    near, base_receipt = run_batch("wide-near", NEAR,
                                  {n:carry.route(BRANCH, NEAR, (a,)) for n,a in near_groups.items()}, control)
    chosen = support(near, near_groups)
    controls, recipes = {}, {}
    for f, (_, name, prefix, initial) in chosen.items():
        for held in range(16,21):
            label = f"{name}-t{f+1}-a{held}"
            recipes[label] = carry.route(BRANCH, END, (prefix, (f+1, held)))
            controls[label] = f, initial
    assert len(recipes) <= 25
    assert recipes
    actual, receipt = run_batch("wide-tall", END, recipes, control)
    assert base_receipt["advances"] + receipt["advances"] <= 17_700
    for name, (f, row) in controls.items():
        assert actual[name][f] == row
    scores = {name:score(samples) for name, samples in actual.items()}
    first_stops = Counter(x["first_stop"]["frame"] for x in scores.values() if x["first_stop"])
    movers = {n:v for n,v in scores.items() if v["farthest_shallow"] and v["plant"] is None}
    closest = max(movers, key=lambda n: (scores[n]["farthest_shallow"]["x"], n), default=None)
    for name, s in scores.items():
        if s["at_mouth"] or s["first_stop"] and s["first_stop"]["frame"] in (7146,7147):
            raise RuntimeError(f"New tape {name} needs the conditional actual source follow-up: {s}")
    selected = None
    if closest:
        movie = OUT / "wide-tall/candidates" / f"{closest}.fm2"
        assert carry.digest(movie) == receipt["candidates"][movie.name]
        window.OUT, window.FIRST, window.LAST = OUT, BRANCH, END
        rows, trace_sha = window.pin(movie, "wide-source")
        assert rows == actual[closest]
        assert not any(source_plant(row) for row in rows.values())
        destination = HERE / "candidates/second-strip-gap123-source.fm2"
        shutil.copyfile(movie, destination)
        selected = dict(movie=destination.relative_to(HERE).as_posix(), movie_sha256=carry.digest(destination),
                        trace_sha256=trace_sha, matches=len(rows), plan=closest,
                        checks=[carry.pose(f,rows[f]) for f in (7052,7055,7096,7145,7147,7148,7151,7160)])
    for r in (base_receipt, receipt):
        r.pop("candidates")
    return dict(movie_sha256=carry.digest(MOVIE), parent_trace_sha256=sha, near=base_receipt, tall=receipt,
                supports={f: dict(near=name, pose=carry.pose(f,row)) for f, (_,name,_,row) in chosen.items()},
                first_stops=dict(sorted(first_stops.items())), scored=scores, closest=closest, pinned=selected)


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
