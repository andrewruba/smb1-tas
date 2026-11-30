#!/usr/bin/env python3
"""Compare pairs of B-only approach rows in stock NES SMB1 World 4-2."""

from collections import Counter, defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "local/experiments/E483"
E479 = HERE.parent / "E479-four-two-gap-133-restart"
SINGLE = OUT.parent / "E479/earlier-phase"
WINNER = E479 / "candidates/faster-gap-133-shore.fm2"

spec = spec_from_file_location("e479_restart", E479 / "restart.py")
prior = module_from_spec(spec)
spec.loader.exec_module(prior)
window, lift, stairs = prior.window, prior.lift, prior.stairs
lift.OUT = window.OUT = OUT
FIRST, CREST, LAST = prior.APPROACH, prior.CREST, prior.LAST
R, B, A = prior.R, prior.B, prior.A
DATES = tuple(range(FIRST + 1, 6900))
SOURCE = prior.SOURCE


def camera(ram):
    return 256 * ram[0x71A] + ram[0x71C]


def approach(initial, stock, edits):
    current = initial
    path = {FIRST: initial}
    for frame in range(FIRST + 1, CREST + 1):
        grounded = frame <= 6902
        current = prior.horizontal(*current, edits.get(frame, stock[frame]), grounded, frame == 6902)
        path[frame] = current
    return path


def authenticate(stock):
    reference, ref_sha = stairs.pinned(OUT.parent / "E479/fceux-gain", WINNER, FIRST, LAST)
    control, control_sha = stairs.pinned(OUT.parent / "E474/fceux-late-recover-shore", SOURCE, CREST, LAST)
    roots = control | {FIRST: reference[FIRST]}
    native_sets = defaultdict(dict)
    proof = lift.helper.load(SINGLE / "run.json")
    trace = SINGLE / "trace.csv"
    assert proof["status"] == "complete" and proof["counters"]["control_replays"] == 1
    assert proof["hashes_sha256"]["movie"] == lift.helper.digest(SOURCE)
    assert proof["outputs_sha256"][trace.name] == lift.helper.digest(trace)
    for row in stairs.rows(trace):
        frame = int(row["frame"])
        if FIRST <= frame <= CREST:
            native_sets[row["episode_id"]][frame] = bytes.fromhex(row["ram_hex"])
    edits_by_name = {"baseline": {}} | {f"b-only-{frame}": {frame: B} for frame in DATES}
    assert native_sets.keys() == edits_by_name.keys()
    initial = window.motion(reference[FIRST])
    assert native_sets["baseline"][CREST] == control[CREST]
    count = 0
    for name, observed in native_sets.items():
        assert observed[FIRST] == reference[FIRST]
        modeled = approach(initial, stock, edits_by_name[name])
        for frame, (x16, motion) in modeled.items():
            ram = observed[frame]
            assert (x16, motion) == window.motion(ram), (name, frame, modeled[frame], window.motion(ram))
            assert x16 // 16 - camera(ram) == 112 and not ram[0x785], (name, frame)
            assert ram[0x490] == 255 and ram[0xCE] == native_sets["baseline"][frame][0xCE]
            count += frame != FIRST
    return initial, roots, reference, dict(e474_trace_sha256=control_sha, e479_trace_sha256=ref_sha,
                                           singles_trace_sha256=proof["outputs_sha256"][trace.name],
                                           matched_updates=count)


def pairs(initial, stock, anchor):
    _, normal = window.motion(anchor)
    checked, viable, rejected = {}, {}, Counter()
    for first, second in combinations(DATES, 2):
        end = approach(initial, stock, {first: B, second: B})[CREST]
        x16, motion = end
        cam = x16 // 16 - 112
        checked[f"{first}-{second}"] = [x16, cam, motion]
        if cam != camera(anchor):
            rejected["camera"] += 1
        elif motion[0] != 24 or motion[2:5] != normal[2:5]:
            rejected["motion"] += 1
        else:
            viable.setdefault(end, (first, second))
    leaders = sorted(viable.items(), key=lambda row: (-row[0][0], row[1]))
    moves = len(checked) * (CREST - FIRST)
    assert len(checked) == 66 and moves <= 2_000
    return leaders, dict(pair_moves=moves, pairs=checked, rejection_counts=dict(rejected), viable_roots=len(viable),
                         selected=[dict(x16=x, camera=x // 16 - 112, motion=motions, early_buttons=dates)
                                   for (x, motions), dates in leaders])


def result(rows):
    measured = prior.brief(rows)
    return {key: measured[key] for key in ("early_samples", "fixed_frame", "minimum_live_gap", "bridge", "first_shore", "end")} | {
        "end_force": rows[LAST][0x705]}


def schedules(leaders, stock):
    plans, modeled = {}, {}
    for end, (first, second) in leaders:
        for count in range(8):
            name = f"pair-{first}-{second}-crest-{count}"
            coast = {frame: stock[frame] & ~R for frame in range(6919 - count, 6919)}
            assert set(coast.values()) <= {B | A}
            plans[name] = {first: B, second: B} | coast
            modeled[name] = end
    return plans, modeled


def replay(label, plans, original, control, budget):
    assert FIRST + (len(plans) + 2) * (LAST - FIRST) <= budget
    trials = [stairs.edited_trial(name, edits, original) for name, edits in plans.items()]
    native, receipt = lift.replay(label, SOURCE, FIRST, trials, control)
    baseline = result(native.pop("baseline"))
    return native, receipt, baseline


def playable(row):
    return (row["first_shore"] is not None and row["minimum_live_gap"] >= 133
            and row["end"][1:3] == (40, 133) and row["end"][-2:] == (True, True))


def rank(row):
    return row["end"][0], -row["first_shore"]


def translated(reference, tied, pair_edits, stock, original, control):
    winner_pads = stairs.movie_pads(WINNER)
    e479_edits = {f: lift.decode(winner_pads[f - 1]) for f in range(FIRST + 1, prior.FIRST + 1)
                  if winner_pads[f - 1] != original[f - 1]}
    cases = {"e479": (reference, e479_edits), "paired": (tied, pair_edits)}
    summary, leads = {}, []
    incumbent_x = window.motion(reference[prior.CAP])[0]
    for label, (trace, edits) in cases.items():
        origin = window.motion(trace[prior.FIRST])
        checked = origin
        for f in range(prior.FIRST + 1, prior.CAP + 1):
            checked = prior.horizontal(*checked, stock[f], trace[f - 1][0x1D] == 0, f == 6951)
            assert checked == window.motion(trace[f]), (label, f)
        assert camera(trace[prior.RELEASE]) == 680 and trace[prior.RELEASE][0x785] == 1
        projections, proof = prior.project(origin, stock)
        best, comparison = max(projections.items(), key=lambda row: (row[1][0], row[1][1]))
        summary[label] = dict(root=origin, best=best, projection=comparison, coverage=proof,
                              matched_updates=prior.CAP - prior.FIRST)
        for key, (x, raw, pads) in projections.items():
            if x > incumbent_x and raw == 40:
                leads.append((x, label, key, (x, raw, pads)))

    if not leads:
        return summary, {}, {}, None
    _, label, key, path = max(leads)
    _, earlier = cases[label]
    plans = {name: earlier | edits for name, edits in prior.schedules(stock, {f"{label}-{key}": path}).items()}
    assert len(plans) <= 3
    native, receipt, _ = replay("translate", plans, original, control, 8_000)
    summary["results"] = {name: result(trace) for name, trace in native.items()}
    return summary, native, plans, receipt


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    original = stairs.movie_pads(SOURCE)
    stock = {frame: lift.decode(original[frame - 1]) for frame in range(FIRST + 1, LAST + 1)}
    assert all(stock[frame] == R | B for frame in DATES)
    initial, control, reference, sources = authenticate(stock)
    leaders, coverage = pairs(initial, stock, control[CREST])
    plans, modeled = schedules(leaders[:3], stock)
    assert len(plans) <= 24
    if not plans:
        return dict(sources=sources, coverage=coverage, previous=result(reference), results={})
    native, receipt, baseline = replay("coasts", plans, original, control, 11_400)
    previous = result(reference)
    earlier = {name: result(trace) for name, trace in native.items()}
    replay_label = dict.fromkeys(native, "coasts")
    closing = None
    if len(leaders) == 5 and not any(playable(row) and rank(row) > rank(previous) for row in earlier.values()):
        followup, expected = schedules(leaders[3:], stock)
        assert len(followup) == 16
        rest, closing, matching = replay("coasts-remaining", followup, original, control, 10_000)
        assert matching == baseline
        native.update(rest)
        modeled.update(expected)
        plans.update(followup)
        replay_label.update(dict.fromkeys(rest, "coasts-remaining"))
    for name, rows in native.items():
        assert window.motion(rows[CREST]) == modeled[name], name
        assert camera(rows[CREST]) == 659 and rows[CREST][0xCE] == control[CREST][0xCE]
    rows = {name: result(trace) for name, trace in native.items()}
    kept = {name: row for name, row in rows.items() if playable(row)}
    fastest = max(kept, key=lambda name: (*rank(kept[name]), name), default=None)
    translation, translate_receipt = None, None
    if fastest and rank(kept[fastest]) == rank(previous) and kept[fastest]["end_force"] != previous["end_force"]:
        translation, extra, extra_plans, translate_receipt = translated(reference, native[fastest], plans[fastest],
                                                                       stock, original, control)
        native.update(extra)
        plans.update(extra_plans)
        replay_label.update(dict.fromkeys(extra, "translate"))
        kept.update({name: row for name, row in translation.get("results", {}).items() if playable(row)})
        fastest = max(kept, key=lambda name: (*rank(kept[name]), name))
    pin = None
    if fastest and rank(kept[fastest]) > rank(previous):
        movie = lift.movie_for(replay_label[fastest], fastest)
        short = OUT / "gain.fm2"
        shutil.copyfile(movie, short)
        window.FIRST = FIRST
        pinned, sha = window.pin(short, "gain")
        assert pinned == native[fastest]
        kept_movie = HERE / "candidates/paired-phase-shore.fm2"
        kept_movie.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, kept_movie)
        pin = dict(movie=kept_movie.relative_to(HERE).as_posix(), movie_sha256=lift.helper.digest(kept_movie),
                   trace_sha256=sha, matched_samples=len(pinned), inputs=plans[fastest])
    return dict(sources=sources, coverage=coverage, receipt=receipt, baseline=baseline, previous=previous,
                completion_receipt=closing, results=rows, full_speed_shores=len(kept), fastest=fastest,
                translation=translation, translation_receipt=translate_receipt, pin=pin)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
