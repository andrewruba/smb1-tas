#!/usr/bin/env python3
"""Play stock NES 4-2 lift rehop inputs and observe the vine and actors."""

from collections import Counter
from itertools import product
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E522"
E512 = HERE.parent / "E512-four-two-faster-head-bump-takeoff"
E520 = HERE.parent / "E520-four-two-later-running-floor-hop"
MOVIE = E520 / "candidates/late-hop.fm2"
START, SHORE, VINE_END = 7001, 7055, 7066
LATCH, END = 7160, 7163

sys.path.insert(0, str(E512))
from source import carry, old, window
from takeoff import floor


def load_pinned(movie, archive, proof):
    rows, sha = carry.pin_samples(movie, archive)
    assert (carry.digest(movie), sha) == (proof["movie_sha256"], proof["trace_sha256"])
    return rows, dict(movie_sha256=carry.digest(movie), trace_sha256=sha)


def actor_x(row, slot):
    return 256*row[0x6e+slot] + row[0x87+slot]


def occupied(row):
    return tuple((i, row[0x16+i], actor_x(row, i)) for i in range(6) if row[0x0f+i])


def vine_present(row):
    return any(obj == 0x2f and x == 1024 and slot == 5 for slot, obj, x in occupied(row))


def grounded(row):
    return carry.live(row) and (row[0xce], row[0x1d], row[0x57]) == (176, 0, 40)


def separation(row):
    return carry.x16(row)//16 - carry.camera(row)


def point(f, row):
    return carry.pose(f, row) | {"actors": list(occupied(row)),
                                 "parser_task": row[0x71f], "enemy_offset": row[0x739]}


def controls():
    recorded = carry.load(E520 / "evidence.json")["pinned"]
    setup, proof = load_pinned(MOVIE, OUT.parent / "E520/fceux-late-hop", recorded)
    e512 = carry.load(E512 / "source-evidence.json")
    vine, vine_proof = load_pinned(E512 / "candidates/faster-gap123-vine.fm2",
                                  OUT.parent / "E512/fceux-faster-gap123-vine", e512["vine"]["pinned"])
    source, source_proof = load_pinned(E512 / "candidates/faster-gap123-source.fm2",
                                      OUT.parent / "E512/fceux-faster-gap123-source",
                                      e512["source"]["pinned"]["safe_source"])
    pose = setup[START]
    assert (carry.x16(pose), pose[0xce], pose[0x57], carry.camera(pose)) == (15585, 150, 40, 851)
    for date in range(START, 7006):
        row = setup[date]
        assert not row[0x0d] & 128 and not row[0x3a1]
        assert (row[0x12], row[0x19], row[0x3a5]) == (1, 0x27, 3)
        assert (row[0x1d], row[0x57], row[0xce]) == (0, 40, row[0xd2]-32)
        assert actor_x(row, 3) == 940
    assert (floor.tile(setup[7015], 1008, 128), floor.tile(setup[7015], 1024, 80)) == (0x5f, 0x5b)
    assert grounded(setup[SHORE]) and grounded(vine[SHORE]) and grounded(source[SHORE-3])
    assert carry.x16(setup[SHORE]) == carry.x16(vine[SHORE]) == 17745 and separation(setup[SHORE]) == 123
    return setup, vine, source, dict(lift=proof, vine=vine_proof, source=source_proof)


def batch(name, end, cases, control, limit, windows=None):
    carry.OUT = OUT
    job = carry.job_for(MOVIE, START, end, cases.items(), windows or ((START, end),))
    assert job["limits"]["max_emulated_frames"] <= limit
    traces, receipt = carry.batch(name, MOVIE, job, True)
    baseline = traces.pop("baseline")
    assert all(row == control[f] for f, row in baseline.items() if f in control)
    return traces, receipt


def receipt_summary(receipt):
    return {key: value for key, value in receipt.items() if key != "candidates"}


def initial_plans():
    cases = {}
    for f, count in product(range(7002, 7007), range(1, 33)):
        cases[f"j{f}-a{count:02}"] = carry.route(START, VINE_END, [(f, count)])
    for f, count in product(range(7002, 7004), range(12, 29, 2)):
        pads = list(carry.route(START, VINE_END, [(f, count)]))
        pads[f-START-1] = ".L....BA"
        cases[f"j{f}-a{count:02}-left"] = tuple(pads)
    return cases


def summarize_opening(traces, reference):
    floor_hist = Counter()
    counts = Counter()
    by_trial, leads = {}, []
    parent_vine = next(f for f, row in reference.items() if vine_present(row))
    anchors = carry.x16(reference[SHORE])
    for name, rows in traces.items():
        hit = next((f for f, r in rows.items() if vine_present(r)), None)
        coin = next((f for f, r in rows.items() if 7010 <= f <= 7030 and floor.tile(r, 1008, 128) == 0x23), None)
        plant = next((f for f, r in rows.items() if old.source_plant(r)), None)
        first_cap_floor = next((f for f, r in rows.items() if f >= 7025 and grounded(r)), None)
        if hit is not None:
            counts["vine"] += 1
        if coin is not None:
            counts["coin_brick"] += 1
        if first_cap_floor is not None:
            floor_hist[first_cap_floor] += 1
        shore = rows[SHORE]
        if not grounded(shore):
            continue
        counts["capped_shore"] += 1
        x16, gap = carry.x16(shore), separation(shore)
        by_trial[name] = dict(first_vine=hit, first_coin=coin, first_source_plant=plant,
                              first_cap_floor=first_cap_floor, x16=x16, gap=gap,
                              allocation_ordinary_slots=sum(map(bool, rows[7058][0x0f:0x14])))
        if plant is None:
            counts["plant_free_capped_shore"] += 1
        if (x16 >= anchors and gap > 123) or (x16 > anchors and gap >= 123):
            counts["new_shore_pace_or_gap"] += 1
        state_changed = tuple(occupied(rows[f]) for f in (7055, 7058, 7059)) != tuple(
            occupied(reference[f]) for f in (7055, 7058, 7059)
        )
        if plant is None and x16 >= anchors and gap >= 123 and (state_changed or (hit and hit != parent_vine)):
            leads.append((name, by_trial[name]))
    parent_floor = next(f for f, row in reference.items() if f >= 7025 and grounded(row))
    return dict(counts=dict(counts), cap_floor_dates=dict(sorted(floor_hist.items())),
                parent_first_vine=parent_vine, parent_first_cap_floor=parent_floor,
                trials=by_trial), leads


def choose_openings(leads):
    if not leads:
        return []
    by_early_floor = min(leads, key=lambda item: (item[1]["first_cap_floor"], item[0]))
    by_late_vine = max(leads, key=lambda item: (
        item[1]["first_vine"] or 0, -item[1]["first_cap_floor"], -int(item[0].split("-")[1][1:]), item[0]
    ))
    return list(dict.fromkeys((by_early_floor[0], by_late_vine[0])))


def combine(opening_pads, until, jumps, last):
    suffix = list(carry.route(START, last, jumps))
    suffix[:until-START] = opening_pads[:until-START]
    return tuple(suffix)


def choose_tall(traces, parents):
    by_opening = {}
    for name, samples in traces.items():
        opening, _ = parents[name]
        candidates = by_opening.setdefault(opening, {})
        for f in range(7093, 7099):
            row = samples[f]
            if (carry.live(row) and (row[0xce], row[0x1d], row[0x57]) == (112, 0, 40)
                    and separation(row) >= 123 and not row[0x6fc] & 128):
                prior = candidates.get(f)
                if prior is None or carry.x16(row) > carry.x16(prior[1]):
                    candidates[f] = name, row
    best = []
    for choices in by_opening.values():
        if choices:
            for f in dict.fromkeys((min(choices), max(choices))):
                name, row = choices[f]
                best.append((f, name, row))
    return best


def inventory(samples):
    buzzy = [row for f, row in samples.items()
             if f > 7080 and carry.live(row) and 1105 <= carry.camera(row) <= 1153]
    late = [(f, row) for f, row in samples.items() if f > 7080 and carry.live(row) and carry.camera(row) >= 1217]
    last = next((point(f, row) for f, row in late if row[0x750:0x752] == bytes((66, 8))), None)
    return dict(buzzy_window_count=len(buzzy), buzzy_window_vacancies=sum(not all(r[0x0f:0x14]) for r in buzzy),
                late_samples=len(late), late_max_ordinary=max(
                    (sum(map(bool, row[0x0f:0x14])) for _, row in late), default=None),
                late_full=sum(all(row[0x0f:0x15]) for _, row in late),
                additional_buzzy=sum(any(obj == 2 and x >= 1380 for _, obj, x in occupied(row))
                                     for f, row in samples.items() if f > 7080),
                first_rewrite=last)


def pin(trial, rows, receipt):
    cut = OUT / receipt["batch"] / "candidates" / f"{trial}.fm2"
    assert carry.digest(cut) == receipt["candidates"][cut.name]
    window.OUT, window.FIRST, window.LAST = OUT, min(rows), max(rows)
    matched, sha = window.pin(cut, "late-lift-vine")
    assert all(matched[f] == row for f, row in rows.items())
    movie = HERE / "candidates/late-lift-vine.fm2"
    movie.parent.mkdir(exist_ok=True)
    shutil.copyfile(cut, movie)
    return dict(movie=movie.relative_to(HERE).as_posix(), movie_sha256=carry.digest(movie),
                trace_sha256=sha, native_samples=len(rows),
                points=[point(f, matched[f]) for f in (7001, 7022, 7024, 7050, 7055, 7058, 7104, 7147, 7149)])


def tested_source(roots, by_trial, opening_plans, opening_rows, control, source):
    if not roots:
        return None
    near, parents = {}, {}
    for index, root in enumerate(roots):
        for f, hold in product(range(7053, 7056), (29, 31, 33)):
            if not grounded(opening_rows[root][f-1]):
                continue
            name = f"root{index}-n{f}-a{hold}"
            near[name] = combine(opening_plans[root], 7052, [(f, hold)], 7100)
            parents[name] = root, (f, hold)
    first, near_receipt = batch("near", 7100, near, control, 10_000, ((7052, 7100),))
    supports = choose_tall(first, parents)
    tall, expected = {}, {}
    for f, name, row in supports:
        root, near_jump = parents[name]
        for duration in (17, 20, 23):
            label = f"{name}-t{f+1}-a{duration}"
            tall[label] = combine(opening_plans[root], 7052, [near_jump, (f+1, duration)], END)
            expected[label] = f, row, root
    plan = dict(near=receipt_summary(near_receipt), selected=roots, tall=None, pinned=None)
    if not tall:
        return plan
    windows = ((START, 7030), (7046, 7066), (7092, END))
    traces, tall_receipt = batch("tall", END, tall, control, 20_000, windows)
    assert near_receipt["trials"] + tall_receipt["trials"] <= 30
    assert near_receipt["advances"] + tall_receipt["advances"] <= 30_000
    best, candidates = {}, []
    marches = {}
    for name, samples in traces.items():
        f, row, root = expected[name]
        assert samples[f] == row and samples[7052] == opening_rows[root][7052]
        safe = [(g, r) for g, r in samples.items()
                if 7142 <= g <= LATCH and old.safe(r) and (r[0xce], r[0x1d]) == (128, 0)]
        foot = max(safe, key=lambda item: carry.x16(item[1]), default=None)
        if foot:
            g, row = foot
            assert carry.x16(row) < carry.PIPE_TARGET, "Real 47/0 mouth merits an independent Down replay"
            candidates.append((carry.x16(row), -g, -by_trial[root]["first_cap_floor"], name))
        near_actor = inventory(samples)
        best[name] = dict(first_tall_support=f, opening=root, inventory=near_actor,
                          foot=point(*foot) if foot else None)
        marches[name] = any(old.source_plant(r) for r in samples.values())
    best_choice = max(candidates, default=None)
    if best_choice:
        name = best_choice[-1]
        plan["pinned"] = pin(name, traces[name], tall_receipt) | {"trial": name}
    plan["tall"] = dict(receipt=receipt_summary(tall_receipt), stages=best,
                        no_source_plant=sum(not alive for alive in marches.values()),
                        reference_inventory=inventory(source))
    return plan


def run():
    control, reference, source, proofs = controls()
    plans = initial_plans()
    traces, receipt = batch("lift-vine", VINE_END, plans, control, 19_000)
    summary, leads = summarize_opening(traces, reference)
    selection = choose_openings(leads)
    by_trial = summary.pop("trials")
    opening = summary | dict(
        receipt=receipt_summary(receipt), plant_free_unequal_phases=len(leads),
        selected={name: by_trial[name] for name in selection},
    )
    return dict(controls=proofs, opening=opening,
                continuation=tested_source(selection, by_trial, plans, traces, control, source))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
