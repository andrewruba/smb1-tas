#!/usr/bin/env python3
"""Compare additional stock NES source descents after early tall-pipe jumps."""

from collections import Counter, defaultdict
import importlib.util
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E460 = HERE.parent / "E460-four-two-early-tall-pipe-descent"
spec = importlib.util.spec_from_file_location("early_tall_pipe", E460 / "early.py")
early = importlib.util.module_from_spec(spec)
spec.loader.exec_module(early)
contact, carry, recovery = early.contact, early.carry, early.recovery
OUT = ROOT / "local/experiments/E478"
carry.OUT = OUT
BRANCH, FIRST, LAST, END = 7057, 7146, 7160, 7163
PARENT = early.MOVIE
ANCHOR = E460 / "candidates/early-tall-pipe-clearance.fm2"
SHORTS = (
    ("n7058-a30-t7098-p2", (7058, 30, 7098, 2)),
    ("n7058-a32-t7099-p2", (7058, 32, 7099, 2)),
)
WITNESS = "n7058-a30-t7098-p2-a6-h7113-a2"


def archival(evidence):
    proof = evidence["descent"]["receipt"]
    folder = early.OUT / proof["batch"]
    receipt = carry.load(folder / "run.json")
    trace = folder / "trace.csv"
    settings = carry.load(ROOT / "toolchain.json")
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert carry.digest(trace) == proof["trace_sha256"] == receipt["outputs_sha256"]["trace.csv"]
    assert receipt["hashes_sha256"]["movie"] == carry.digest(PARENT) == evidence["parent_movie_sha256"]
    assert receipt["hashes_sha256"]["rom"] == settings["baseline"]["rom_file_sha256"]
    runner = ROOT / settings["nesl"]["executable_path"]
    assert receipt["hashes_sha256"]["runner"] == carry.digest(runner)
    data = defaultdict(dict)
    for name, frame, ram in carry.observed(folder):
        if FIRST <= frame <= LAST and name != "baseline":
            data[name][frame] = ram
    assert len(data) == proof["trials"]
    for name, observed in data.items():
        assert list(observed) == list(range(FIRST, LAST + 1))
        movie = folder / "candidates" / f"{name}.fm2"
        assert receipt["candidate_sha256"][movie.name] == carry.digest(movie)
    return data, proof["trace_sha256"]


def native_batch(name, cases, capture, control, trials, budget):
    job = carry.job_for(PARENT, BRANCH, END, cases, capture)
    assert len(job["trials"]) == trials and job["limits"]["max_emulated_frames"] <= budget
    data, receipt = carry.batch(name, PARENT, job, True)
    assert data.pop("baseline") == {
        f: control[f] for start, end in capture for f in range(start, end + 1)
    }
    del receipt["candidates"]
    rows = []
    for name, observed in data.items():
        clear = observed[7112]
        surface = next((contact.point(f, ram) for f, ram in observed.items()
                        if f >= FIRST and early.descent.normal(ram) and ram[0xCE] == 128
                        and ram[0x1D] == 0), None)
        stop = next((contact.point(f, ram) for f, ram in observed.items()
                     if f >= FIRST and 1330 * 16 <= carry.x16(ram) <= 1373 * 16
                     and carry.live(ram) and ram[0x785] == 16), None)
        safe = [contact.point(f, ram) for f, ram in observed.items()
                if FIRST <= f <= LAST and early.descent.normal(ram) and carry.camera(ram) <= contact.CAMERA
                and ram[0xCE] == 128 and ram[0x1D] == 0]
        rows.append(dict(name=name, clearance=contact.point(7112, clear), first_stop=stop, first_support=surface,
                         safe_support=max(safe, key=lambda p: (p["x16"], -p["frame"]), default=None),
                         raw_40_7146=early.descent.normal(observed[FIRST]) and observed[FIRST][0x57] == 40,
                         first_sample_of_death=next((f for f, ram in observed.items() if ram[0x0E] == 11), None)))
    return data, dict(receipt=receipt, rows=rows)


def short_holds(control):
    cases = [(f"{name}-a{held}", early.schedule(*prefix, held, END))
             for name, prefix in SHORTS for held in range(1, 12)]
    capture = ((BRANCH, BRANCH), (7097, 7112), (FIRST, END))
    return native_batch("short-holds", cases, capture, control, 22, 11_000)


def fresh_jump(control, baseline):
    cases = []
    supporters = {}
    for name, (near, held, tall, prep) in SHORTS:
        observed = baseline[f"{name}-a6"]
        land = next(f for f in range(7109, 7113) if observed[f][0xCE] == 64 and observed[f][0x1D] == 0)
        expected_x = {7098: 19_844, 7099: 19_884}[tall]
        assert (carry.x16(observed[land]), observed[land][0x57]) == (expected_x, 40)
        supporters[name] = contact.point(land, observed[land])
        for launch, hold in product((land + 1, land + 2), (*range(1, 9), 12)):
            masks = carry.route(BRANCH, END, ((near, held), (tall, 6), (launch, hold)),
                                ((tall - 1, tall - 1, early.PADS[prep]),))
            cases.append((f"{name}-a6-h{launch}-a{hold}", masks))
    capture = ((BRANCH, BRANCH), (7109, 7121), (7140, END))
    data, report = native_batch("fresh-tall-jump", cases, capture, control, 36, 11_200)
    return data, dict(supporters=supporters, **report)


def pin_hop(data, report):
    folder = OUT / report["receipt"]["batch"]
    movie = folder / "candidates" / f"{WITNESS}.fm2"
    movie_sha = carry.digest(movie)
    assert carry.load(folder / "run.json")["candidate_sha256"][movie.name] == movie_sha
    matches = data[WITNESS]
    replay_movie = OUT / "relaunch.fm2"
    shutil.copyfile(movie, replay_movie)
    verifier = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
    for attempt, platform in (("retry", "minimal"), ("offscreen", "offscreen")):
        run = OUT / f"pin-fresh-hop-{attempt}"
        if not run.exists():
            subprocess.run([sys.executable, "-B", str(verifier), "--movie", str(replay_movie), "--out", str(run),
                            "--start", str(BRANCH), "--end", str(END)], cwd=ROOT,
                           stdout=sys.stderr, env=dict(os.environ, QT_QPA_PLATFORM=platform,
                                                       SDL_VIDEODRIVER="dummy"), check=False)
        receipt = run / "validation.json"
        if receipt.exists() and carry.load(receipt)["status"] == "complete":
            break
    else:
        raise RuntimeError("The tall-pipe hop has no completed original-start replay")
    observed, trace_sha = carry.pin_samples(movie, run)
    assert all(observed[f] == ram for f, ram in matches.items())
    assert (carry.x16(observed[7111]), observed[7111][0xCE], observed[7111][0x1D]) == (19_844, 64, 0)
    assert all(not early.source_plant(observed[f]) and observed[f][0x57] == 40 for f in range(7111, 7153))
    assert observed[7150][0x1D] == 1 and observed[7151][0xCE] == 128 and observed[7151][0x1D] == 0
    target = HERE / "candidates/short-tall-pipe-relaunch.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, target)
    return dict(movie=target.relative_to(HERE).as_posix(), movie_sha256=movie_sha, trace_sha256=trace_sha,
                samples=len(matches), checkpoints=[contact.point(f, observed[f])
                                                  for f in (7111, 7113, 7115, 7146, 7150, 7151, 7152, 7154)])


def origins(data, tiles, unbraked):
    resolve = recovery.collision_model(tiles)
    origins, frequency = {}, Counter()
    comparisons = 0
    for name, observed in data.items():
        origin = observed[FIRST]
        if not (early.descent.normal(origin) and origin[0x57] == 40 and origin[0x785] == 0
                and carry.signed(origin[0x9F]) >= 0
                and carry.x16(origin) >= carry.x16(unbraked[FIRST]) - 16):
            continue
        assert carry.x16(origin) // 16 - carry.camera(origin) == 131
        state = recovery.state(origin)
        assert all(recovery.terrain(ram) == tiles and not ram[0x3a1] and not ram[0x723]
                   for f, ram in observed.items() if FIRST <= f <= LAST)
        for f in range(FIRST + 1, LAST + 1):
            recovery.check_pair(observed[f - 1], observed[f], resolve)
            comparisons += 1
        frequency[(state[0], state[-1][0])] += 1
        origins.setdefault(state, name)
    return origins, dict(eligible_inputs=sum(frequency.values()), distinct_origins=len(origins),
                         compared_updates=comparisons, x_y_counts=[list(k) + [n] for k, n in sorted(frequency.items())])


def screen(data, previously_checked, tiles):
    remaining = {state: name for state, name in data.items() if state not in previously_checked}
    assert len(remaining) <= 100
    recovery.FIRST, recovery.LAST, recovery.MAX_ADVANCES = FIRST, LAST, 30_000_000
    recovery.future_reach = contact.foot_reach
    return recovery.screen(remaining, recovery.collision_model(tiles))


def run():
    evidence = carry.load(E460 / "evidence.json")
    control, unbraked, trace = contact.controls()
    pinned, pin_sha = carry.pin_samples(ANCHOR, early.OUT / "fceux-7098-clearance")
    assert trace == evidence["parent_trace_sha256"]
    assert pin_sha == evidence["pinned"]["trace_sha256"]
    assert carry.digest(ANCHOR) == evidence["pinned"]["movie_sha256"]
    assert carry.x16(pinned[7152]) == carry.x16(unbraked[7152]) == 21484
    for name, prefix in SHORTS:
        assert any(tuple(row["parameters"]) == prefix and row["label"] == name
                   for row in evidence["clearance"]["selected"])
    archive, archive_sha = archival(evidence)
    native, comparison = short_holds(control)
    third, third_comparison = fresh_jump(control, native)
    pinned_hop = pin_hop(third, third_comparison)
    native = {f"short-{name}": observed for name, observed in native.items()}
    third = {f"third-{name}": observed for name, observed in third.items()}
    tiles = recovery.terrain(unbraked[FIRST])
    archived, archive_stats = origins(archive, tiles, unbraked)
    short, short_stats = origins(native, tiles, unbraked)
    hop, hop_stats = origins(third, tiles, unbraked)
    past = {(*row["root"][:5], tuple(row["root"][5])) for row in evidence["ordered"]}
    combined = short | hop | archived
    assert past <= archived.keys()
    result = screen(combined, past, tiles)
    return dict(parent_trace_sha256=trace, early_anchor_sha256=carry.digest(ANCHOR),
                early_anchor_trace_sha256=pin_sha, archive_sha256=archive_sha,
                archive=archive_stats, short=short_stats, third=hop_stats, prior_origins=len(past),
                new_distinct_origins=len(combined.keys() - past), native=comparison, hop=third_comparison,
                pinned_hop=pinned_hop, model=result)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
