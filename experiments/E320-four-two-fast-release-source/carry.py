#!/usr/bin/env python3
"""Carry a faster stock NES 4-2 release to the final source pipe."""

import argparse
import csv
from hashlib import file_digest
from itertools import groupby, product
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E320"
sys.path.insert(0, str(ROOT / "scripts"))
import try_inputs as fm2
from try_inputs_v2 import validate_config


EARLY = ROOT / "experiments/E195-four-two-last-held-pixel/candidates/earlier-release.fm2"
EARLY_ARCHIVE = LOCAL / "E195/fceux-earlier-release-002"
DONOR = ROOT / "experiments/E128-four-two-clip-steering/candidates/plant-free-approach.fm2"
DONOR_ARCHIVE = LOCAL / "E128/fceux-plant-free-approach-001"
GAP, FAR_FLOOR, LIP, LATCH, ROOM = 6974, 7059, 7148, 7160, 7245
RIGHT, BRAKE, BOTH, NEUTRAL, DOWN = "R.....B.", ".L....B.", "RL....B.", "......B.", "..D....."
PIPE_TARGET = 1348*16


def load(path):
    return json.loads(path.read_text())


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def observed(folder):
    with (folder / "trace.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            yield row.get("episode_id", "baseline"), int(row["frame"]), bytes.fromhex(row["ram_hex"])


def pin_samples(movie, folder):
    receipt = load(folder / "validation.json")
    toolchain = load(ROOT / "toolchain.json")
    assert receipt["status"] == "complete"
    assert receipt["hashes"]["movie"] == digest(movie)
    assert receipt["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert receipt["trace_sha256"] == digest(folder / "trace.csv")
    samples = {frame: ram for _, frame, ram in observed(folder)}
    assert list(samples) == list(range(receipt["start_frame"], receipt["end_frame"]+1))
    return samples, receipt["trace_sha256"]


def x16(ram):
    assert ram[0x400] % 16 == 0
    return 16*(256*ram[0x6D]+ram[0x86])+ram[0x400]//16


def camera(ram):
    return 256*ram[0x71A] + ram[0x71C]


def signed(raw):
    return raw if raw < 128 else raw-256


def pose(frame, ram):
    x, cam = x16(ram), camera(ram)
    return dict(frame=frame, x=x/16, y=ram[0xCE], camera=cam, separation=x//16-cam,
                speed=signed(ram[0x57]), y_speed=signed(ram[0x9F]), force=ram[0x705],
                facing=ram[0x33], moving=ram[0x45], state=ram[0x1D], engine=ram[0x0E],
                timer=ram[0x785], collision=ram[0x490], scroll=signed(ram[0x6FF]),
                destination=list(ram[0x750:0x752]), slots=list(ram[0x0F:0x15]), ids=list(ram[0x16:0x1C]))


def controls():
    early, early_trace = pin_samples(EARLY, EARLY_ARCHIVE)
    donor, donor_trace = pin_samples(DONOR, DONOR_ARCHIVE)
    assert (x16(early[GAP]), camera(early[GAP]), early[GAP][0xCE], early[GAP][0x57]) == (14380, 769, 176, 35)
    assert (x16(early[6982]), camera(early[6982]), early[6982][0x57]) == (14689, 789, 40)
    assert (x16(donor[7152]), camera(donor[7152]), donor[7152][0xCE], donor[7152][0x57]) == (21435, 1208, 128, 40)
    return early, dict(earlier_release_sha256=digest(EARLY), earlier_release_trace=early_trace,
                       plant_free_sha256=digest(DONOR), plant_free_trace=donor_trace,
                       old_release=pose(6982, early[6982]), donor_far_floor=pose(FAR_FLOOR, donor[FAR_FLOOR]),
                       donor_approach=pose(7152, donor[7152]))


def route(start, end, jumps=(), changes=()):
    buttons = {frame: RIGHT for frame in range(start+1, end+1)}
    for begin, finish, mask in changes:
        for frame in range(begin, finish+1):
            buttons[frame] = mask
    for frame, hold in jumps:
        for f in range(frame, frame+hold):
            buttons[f] = buttons[f][:-1] + "A"
    return tuple(buttons[f] for f in range(start+1, end+1))


def job_for(movie, start, end, named, windows):
    trials, unique = [], set()
    for name, masks in named:
        assert len(masks) <= end-start
        if masks in unique:
            continue
        unique.add(masks)
        edits = []
        for mask, same in groupby(enumerate(masks, start+1), lambda entry: entry[1]):
            run = list(same)
            edits.append(dict(frame=run[0][0], length=len(run), buttons=mask))
        trials.append(dict(id=name, edits=edits))
    ceiling = start+(len(trials)+2)*(end-start)
    milestone = dict(id="normal-four-two", kind="diagnostic", start_frame=end, end_frame=end,
                     when={"0x075f": 3, "0x075c": 1, "0x000e": 8})
    job = dict(schema_version=2, branch_frame=start, end_frame=end, trials=trials,
               references={}, continuations=[], milestones=[milestone],
               trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
               limits=dict(max_episodes=len(trials)+1, max_emulated_frames=ceiling))
    validate_config(job, fm2.read_movie(movie)[3])
    return job


def batch(name, movie, job, play):
    folder, config = OUT / name, OUT / f"{name}.json"
    if play:
        OUT.mkdir(parents=True, exist_ok=True)
        if config.exists():
            assert load(config) == job
        else:
            config.write_text(json.dumps(job, indent=2) + "\n")
        if not folder.exists():
            subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"),
                            "--movie", str(movie), "--config", str(config), "--out", str(folder),
                            "--timeout", "150"], cwd=ROOT, check=True, stdout=sys.stderr)
    receipt = load(folder / "run.json")
    assert receipt["status"] == "complete" and receipt["config"] == job
    assert receipt["hashes_sha256"]["movie"] == digest(movie) and receipt["counters"]["control_replays"] == 1
    trace = folder / "trace.csv"
    assert digest(trace) == receipt["outputs_sha256"][trace.name]
    data = {name: {} for name in ("baseline", *(trial["id"] for trial in job["trials"]))}
    for episode, frame, ram in observed(folder):
        assert len(ram) == 2048 and frame not in data[episode]
        data[episode][frame] = ram
    assert all(list(samples) == list(data["baseline"]) for samples in data.values())
    return data, dict(batch=name, trials=len(data)-1, advances=receipt["counters"]["emulated_frames"],
                      trace_sha256=digest(trace), candidates=receipt["candidate_sha256"])


def live(ram):
    return (ram[0x75F], ram[0x75C], ram[0x0E], ram[0xB5]) == (3, 1, 8, 1)


def keep_movie(report, name, observation):
    basename = f"{name}.fm2"
    movie = OUT / report["batch"] / "candidates" / basename
    sha = report["candidates"][basename]
    assert digest(movie) == sha
    return dict(path=str(movie.relative_to(ROOT)), sha256=sha, **observation)


def gap_trial(early, play):
    schedules = [(f"gap-{first}-{second}", route(GAP, FAR_FLOOR, [(first, 8), (second, 20)]))
                 for first, second in product(range(6975, 6980), range(7000, 7005))]
    job = job_for(EARLY, GAP, FAR_FLOOR, schedules, ((GAP, 6982), (FAR_FLOOR, FAR_FLOOR)))
    assert job["limits"]["max_emulated_frames"] <= 10000
    data, report = batch("gap-001", EARLY, job, play)
    assert all(data["baseline"][frame] == early[frame] for frame in range(GAP, 6983))
    eligible, roots = [], {}
    for name, samples in data.items():
        if name == "baseline":
            continue
        ram = samples[FAR_FLOOR]
        if live(ram) and ram[0x57] == 40 and ram[0xCE] <= 176 and x16(ram) >= 1107*16:
            eligible.append((name, ram))
    eligible.sort(key=lambda entry: (-x16(entry[1]), camera(entry[1]), entry[1][0xCE], entry[0]))
    for name, ram in eligible:
        pos = pose(FAR_FLOOR, ram)
        key = (pos["x"], pos["camera"], pos["y"], pos["state"], tuple(pos["slots"]), tuple(pos["ids"]))
        roots.setdefault(key, (name, pos))
    selected = [keep_movie(report, name, pos) for name, pos in list(roots.values())[:6]]
    return dict(trials=report["trials"], advances=report["advances"], trace_sha256=report["trace_sha256"],
                inherited_samples=9, eligible=len(eligible), distinct=len(roots), selected=selected)


def source_bounds(ram):
    x, cam = x16(ram), camera(ram)
    if cam > 1216 or x+40*(LATCH-LIP) < PIPE_TARGET:
        return None
    # Grant arbitrary forward motion up to cap and optimistically allow a
    # one-pixel correction or accelerating movement after the west stop.
    ordinary_camera = cam+max(0, 1348-x//16) if ram[0x785] == 0 else cam
    stops = []
    for frame in range(LIP+1, LATCH):
        cap_x = min(x+40*(frame-LIP), 1342*16-1)
        if ram[0x785] == 0:
            cap_x = min(cap_x, (x//16+1216-cam+1)*16-1)
        if cap_x < max(x, 1331*16):
            continue
        future = sum(max(16, min(40, 2*n)) for n in range(1, LATCH-frame+1))
        reach = cap_x-16+future
        if reach >= PIPE_TARGET:
            stops.append((frame, cap_x/16, reach/16))
    if ordinary_camera > 1216 and not stops:
        return None
    return dict(ordinary_camera=ordinary_camera, optimistic_west_stops=stops)


def pipe_batch(parent, index, play):
    movie = ROOT / parent["path"]
    assert digest(movie) == parent["sha256"]
    schedules = []
    for near, near_hold, tall, tall_hold in product(range(7060, 7064), (25, 27), range(7097, 7103), (12, 16, 20, 23)):
        masks = route(FAR_FLOOR, LIP, [(near, near_hold), (tall, tall_hold)], [(tall-1, tall-1, BRAKE)])
        schedules.append((f"pipes-{near}-{near_hold}-{tall}-{tall_hold}", masks))
    job = job_for(movie, FAR_FLOOR, LIP, schedules, ((FAR_FLOOR, FAR_FLOOR), (LIP, LIP)))
    data, report = batch(f"pipes-{index:02d}", movie, job, play)
    control = pose(FAR_FLOOR, data["baseline"][FAR_FLOOR])
    assert all(parent[key] == value for key, value in control.items())
    novel, live_outcomes = {}, []
    for name, samples in data.items():
        if name == "baseline":
            continue
        ram = samples[LIP]
        if not live(ram) or x16(ram) < 1316*16 or ram[0x750:0x752] != bytes((47, 0)):
            continue
        pos = pose(LIP, ram)
        live_outcomes.append(pos)
        bounds = source_bounds(ram)
        if bounds is not None:
            novel.setdefault(ram, (name, pos | bounds))
    leading = max(live_outcomes, key=lambda r: (r["x"], -r["camera"]), default=None)
    summary = dict(parent=parent["path"], trials=report["trials"], advances=report["advances"],
                   trace_sha256=report["trace_sha256"], near_lip=len(live_outcomes),
                   qualifies=len(novel), leading=leading)
    return summary, [(report, name, pos) for name, pos in novel.values()]


def pipe_trial(gap, play):
    summaries, candidates = [], []
    for index, parent in enumerate(gap["selected"], 1):
        summary, found = pipe_batch(parent, index, play)
        summaries.append(summary)
        candidates.extend(found)
    assert sum(report["advances"] for report in summaries) <= 155000
    candidates.sort(key=lambda c: (-c[2]["x"], c[2]["camera"], -c[2]["speed"], c[2]["y"], c[1]))
    leads = {}
    predicates = (lambda p: p["ordinary_camera"] <= 1216,
                  lambda p: p["y"] >= 128 and bool(p["optimistic_west_stops"]),
                  lambda p: bool(p["optimistic_west_stops"]))
    for predicate in predicates:
        for report, name, pos in candidates:
            key = (report["batch"], name)
            if key in leads or not predicate(pos):
                continue
            leads[key] = keep_movie(report, name, pos)
            break
    return dict(batches=summaries, selected=list(leads.values()))


def source_schedules():
    for down, jump in product(range(7158, 7161), (False, True)):
        jump_input = [(7149, 1)] if jump else []
        yield f"straight-{down}-{int(jump)}", route(LIP, LATCH, jump_input, [(down, down, DOWN)])
        for begin, duration, direction, exit_mask in product(range(7149, 7156), (1, 2, 3), (BRAKE, BOTH), (RIGHT, NEUTRAL)):
            last = begin+duration-1
            changes = [(begin, last, direction), (last+1, LATCH, exit_mask), (down, down, DOWN)]
            name = f"brake-{begin}-{duration}-{int(direction == BOTH)}-{int(exit_mask == NEUTRAL)}-{down}-{int(jump)}"
            yield name, route(LIP, LATCH, jump_input, changes)


def desired_room(ram):
    return live(ram) and (ram[0x74E], ram[0x750], ram[0x751], ram[0x772]) == (1, 47, 0, 3)


def source_outcome(samples):
    latch = next((f for f, ram in samples.items() if LIP < f <= LATCH and ram[0x0E] == 3), None)
    room = next((f for f, ram in samples.items() if f >= 7232 and desired_room(ram)), None)
    entrance = next((pose(f, ram) | {"area_type": ram[0x74E]} for f, ram in samples.items()
                     if latch is not None and f >= 7232 and ram[0x0E] in (7, 8) and ram[0x772] == 3), None)
    stops = []
    for f in range(LIP+1, LATCH+1):
        a, b = samples[f-1], samples[f]
        if live(b) and a[0x57] != 0 and b[0x57] == 0 and b[0x785] == 16:
            stops.append(pose(f, b))
    before_wrong = [pose(f, ram) for f, ram in samples.items()
                    if LIP < f <= LATCH and live(ram) and ram[0x750:0x752] == bytes((47, 0)) and camera(ram) <= 1216]
    best = max(before_wrong, key=lambda p: (p["x"], -abs(p["y"]-128), p["frame"]), default=None)
    during = [pose(f, ram) for f, ram in samples.items() if latch is not None and latch <= f and ram[0x0E] == 3]
    return dict(latch=pose(latch, samples[latch]) if latch else None, room=room, entrance=entrance, stops=stops,
                best_correct_camera=best, descent_end=during[-1] if during else None)


def source_batch(parent, index, play):
    movie = ROOT / parent["path"]
    assert digest(movie) == parent["sha256"]
    job = job_for(movie, LIP, ROOM, source_schedules(), ((LIP, 7164), (7207, 7208), (7232, ROOM)))
    data, report = batch(f"entry-{index:02d}", movie, job, play)
    control = pose(LIP, data["baseline"][LIP])
    assert all(parent[key] == value for key, value in control.items())
    outcomes = [(name, source_outcome(samples)) for name, samples in data.items() if name != "baseline"]
    leading = sorted(outcomes, key=lambda r: (r[1]["room"] is None, r[1]["room"] or 9999,
                     -(r[1]["best_correct_camera"] or {}).get("x", 0),
                     (r[1]["latch"] or {}).get("frame", 9999), r[0]))
    summaries = dict(parent=parent["path"], trials=report["trials"], advances=report["advances"],
                     trace_sha256=report["trace_sha256"],
                     early_latches=sum(r["latch"] is not None for _, r in outcomes),
                     correct_rooms=sum(r["room"] is not None for _, r in outcomes),
                     wall_stops=sum(bool(r["stops"]) for _, r in outcomes))
    leading_latch = min((r for r in outcomes if r[1]["latch"] is not None),
                        key=lambda r: (r[1]["latch"]["frame"], r[1]["latch"]["camera"], r[0]), default=None)
    selected = leading[:1]
    if leading_latch and leading_latch not in selected:
        selected.append(leading_latch)
    return summaries | {"selected": [keep_movie(report, name, entry) for name, entry in selected]}


def source_trial(pipes, play):
    arms = [source_batch(parent, index, play) for index, parent in enumerate(pipes["selected"], 1)]
    assert sum(arm["trials"] for arm in arms) <= 1530
    assert sum(arm["advances"] for arm in arms) <= 200000
    return arms


def pin_entries(arms, play):
    candidates = [candidate for arm in arms for candidate in arm["selected"]]
    best = sorted(candidates, key=lambda r: (r["room"] is None, r["room"] or 9999,
                  -(r["best_correct_camera"] or {}).get("x", 0), r["path"]))
    if not best:
        return []
    selected = {"closest-camera": best[0]}
    entries = [r for r in candidates if r["latch"] and r["sha256"] != best[0]["sha256"]]
    if entries:
        selected["earliest-distinct-entry"] = min(entries, key=lambda r: (r["latch"]["frame"],
                                                                          r["latch"]["camera"], r["path"]))
    summaries = []
    for name, entry in selected.items():
        parent = ROOT / entry["path"]
        assert digest(parent) == entry["sha256"]
        movie = HERE / "candidates" / f"{name}.fm2"
        folder = OUT / f"fceux-{name}-001"
        end = 7940 if entry["room"] else ROOM
        if play:
            movie.parent.mkdir(exist_ok=True)
            if not movie.exists():
                movie.write_bytes(parent.read_bytes())
            if not folder.exists():
                worker = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
                env = os.environ | {"QT_QPA_PLATFORM": "offscreen", "SDL_VIDEODRIVER": "dummy"}
                subprocess.run([sys.executable, "-B", str(worker), "--movie", str(movie), "--out", str(folder),
                                "--start", str(LIP), "--end", str(end)], cwd=ROOT, env=env,
                               stdout=sys.stderr, check=True)
        assert digest(movie) == entry["sha256"]
        pinned, hash_ = pin_samples(movie, folder)
        matches = 0
        for episode, frame, ram in observed(parent.parents[1]):
            if episode == parent.stem:
                assert pinned[frame] == ram, (name, frame)
                matches += 1
        assert matches == 33
        result = source_outcome(pinned)
        assert all(result[k] == entry[k] for k in ("latch", "room", "entrance", "best_correct_camera"))
        summaries.append(dict(movie=movie.name, matches=matches, trace_sha256=hash_, **result))
    return summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "gap", "pipes", "entry", "pin", "report"))
    stage = parser.parse_args().stage
    trace, control = controls()
    result = dict(control=control)
    if stage != "check":
        result["gap"] = gap_trial(trace, stage == "gap")
    if stage in ("pipes", "entry", "pin", "report"):
        result["pipes"] = pipe_trial(result["gap"], stage == "pipes")
    if stage in ("entry", "pin", "report"):
        result["entry"] = source_trial(result["pipes"], stage == "entry")
    if stage in ("pin", "report"):
        result["pinned"] = pin_entries(result["entry"], stage == "pin")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
