#!/usr/bin/env python3
"""Check the stock 4-2 wall nudge on a fresh jump from low floor force."""

import argparse
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E318"
E316 = ROOT / "experiments/E316-four-two-low-corner-recovery"
sys.path.insert(0, str(E316))
import recover as shelf

E317 = ROOT / "experiments/E317-four-two-variable-corner-jump"
sys.path.insert(0, str(E317))
import jump


PHASE = shelf.earlier
CORNER = shelf.CORNER
H = shelf.H
RB, LB, B, A = shelf.RB, shelf.LB, shelf.B, shelf.A
BRANCH, END = shelf.BRANCH, shelf.END
PILOT_END = 6818
LIMITS = {"launches": 9600, "carries": 9400}
WINDOWS = ((BRANCH, BRANCH), (6770, 6770), (6789, 6800), (6810, PILOT_END))
LATE_AIR = [2, 2, 2, 2, 0, 2, 2, 2, 0, 0, 1, 1, 1, 1, 1, 1, 1]


def load(path):
    return json.loads(path.read_text())


def recover_early(roots, tiles, vertical):
    """Reproduce the E314 movement layers and retain new low-floor phases."""
    active, _ = PHASE.preparations(roots)
    count, layers, hits = 0, [], {}
    for frame in range(CORNER.LAUNCH, CORNER.CONTACT + 1):
        later = {}
        y, raw_y = vertical[frame]
        base = B | (A if frame <= CORNER.A_END else 0)
        for old, (force, n, first, second, moves) in active.items():
            for direction in range(4):
                count += 1
                new = CORNER.move(old, base | direction, frame)
                pose, camera = new
                if pose.speed <= 0 or camera > 361:
                    continue
                hit = CORNER.probes(tiles, pose.x16, y, raw_y)
                steps = (force, n, first, second, moves + bytes((direction,)))
                if frame < CORNER.CONTACT and hit in ("clear", "left"):
                    motion = replace(pose, collision=253 if hit == "left" else 255)
                    later.setdefault((motion, camera), steps)
                elif frame == CORNER.CONTACT and hit == "foot" and y % 16 >= 5:
                    hits.setdefault(new, steps)
        layers.append((frame, len(later), len(hits), count))
        active = later
    checked = load(PHASE.HERE / "evidence.json")["search"]["screen"]
    assert layers == [(r["frame"], r["live"], r["contacts"], r["advances"]) for r in checked["layers"]]
    options = []
    for state, path in hits.items():
        pose, camera = state
        if pose.x16 >= 7575 and 200 <= pose.force <= 247:
            assert pose.facing == 2 and pose.moving == 1 and pose.cache >= 25 and camera == 361
            options.append(PHASE.description(state, path))
    assert len(options) == 60
    farthest = max(options, key=lambda r: (r["x"], r["force"], r["cache"]))
    charged = max(options, key=lambda r: (r["force"], r["x"], r["cache"]))
    assert (farthest["initial_force"], farthest["force"], farthest["x"]) == (84, 228, 473.625)
    return dict(advances=count, contacts=len(hits), qualifying=len(options),
                selected={"early-far": farthest, "early-force": charged})


def recover_late(archive, roots, tiles):
    """Recheck the two exact E317 controller recipes in the original model."""
    results = {}
    terrain = jump.checked_terrain(archive, tiles)
    vertical = jump.vertical_path(6774, 11)
    for initial, expected in ((176, 244), (180, 248)):
        n, state, _, _ = roots[initial]
        prep = [1, 0, 2]
        for frame, mask in enumerate(prep, 6771):
            state = CORNER.move(state, mask, 0)
            p, _ = state
            assert p.state == 0 and p.collision == 255 and p.speed >= 25
            assert CORNER.probes(terrain[frame], p.x16, 176, 0) == "foot"
        pose, cam = state
        state = replace(pose, state=1), cam
        for frame, direction in enumerate(LATE_AIR, 6774):
            pose, camera = CORNER.move(state, direction | B | (A if frame <= 6784 else 0), 0)
            hit = jump.contact_class(tiles, pose.x16, vertical[frame])
            if frame != 6790:
                assert hit in ("clear", "left")
                state = replace(pose, collision=253 if hit == "left" else 255), camera
        assert hit == "deep" and vertical[6790][0] == 118
        assert (pose.x16, camera, pose.speed, pose.cache, pose.force, pose.facing) == (
            7581, 361, 38, 38, expected, 2)
        results[f"late-{expected-200}"] = dict(initial_force=initial, phase=n, prep=prep, air=LATE_AIR,
                                               x=pose.x16/16, speed=pose.speed, cache=pose.cache,
                                               force=pose.force, camera=camera, facing=pose.facing)
    return results


def build_paths(play):
    path = OUT / "paths.json"
    if not play:
        return load(path)
    archive, phase3, tiles, vertical, _ = PHASE.archived_controls()
    PHASE.check_ground_recurrence(phase3, tiles)
    roots, checked = PHASE.observed_roots(archive, PHASE.root_config(archive))
    assert checked == load(PHASE.HERE / "evidence.json")["native"]
    late_comparison, = [r for r in load(E317 / "evidence.json")["screen"]["exact"]
                        if r["launch"] == 6774 and r["holds"] == [11]]
    assert (late_comparison["advances"], late_comparison["contacts"], late_comparison["qualifiers"]) == (
        7875152, 264, 130)
    result = dict(early=recover_early(roots, tiles, vertical), late=recover_late(archive, roots, tiles))
    OUT.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + "\n")
    return result


def schedules(paths):
    _, lines, indices, _ = H.h.read_movie(shelf.PARENT)
    edits, specs = {}, {}
    for name, candidate in {**paths["early"]["selected"], **paths["late"]}.items():
        early = name.startswith("early")
        contact, first_a = (6789, 6773) if early else (6790, 6774)
        floor = contact + 7
        landing = floor + 1
        prefix = {f: "." + PHASE.buttons(lines, indices, f)[1:]
                  for f, _, _ in PHASE.preparation(candidate["phase"])}
        prefix.update((f, PHASE.pad(mask)) for f, mask in enumerate(candidate["prep"], 6771))
        prefix.update((f, PHASE.pad(d | B | (A if f < first_a + 11 else 0)))
                      for f, d in enumerate(candidate["air"], first_a))
        prefix.update((f, PHASE.buttons(lines, indices, f - (contact - 6789)))
                      for f in range(contact + 1, floor + 1))
        for launch, second in product((B | A, RB | A), (B, RB) if early else (RB,)):
            suffix = {f: PHASE.pad(RB) for f in range(landing, PILOT_END + 1)}
            suffix[landing], suffix[landing + 1] = PHASE.pad(launch), PHASE.pad(second)
            trial = f"{name}-{'right' if launch == RB | A else 'neutral'}-{'coast' if second == B else 'right'}"
            edits[trial] = {**prefix, **suffix}
            specs[trial] = candidate, contact, floor, landing
    assert len(edits) <= 12
    return edits, specs


def check_contacts(candidate, frame, floor, saved):
    x = candidate["x"]
    force = candidate["force"]
    for f, expected in (
        (frame, (x - 1, 118, 361, 0, candidate["cache"], force, 254, 16, 1)),
        (frame + 1, (x - 1/16, 118, 361, 0, 1, force-200, 253, 16, 1)),
        (floor, (x + 95/16, 128, 361, 0, 1, force-200, 253, 16, 0)),
    ):
        p = shelf.point(f, saved[f])
        actual = tuple(p[k] for k in ("x", "y", "camera", "speed", "cache", "force", "mask", "side_timer", "state"))
        assert actual == expected, (f, actual, expected)


def run_batch(name, edits, end, windows, saved, play):
    shelf.OUT, shelf.LIMITS = OUT, LIMITS
    return shelf.batch(name, edits, end, windows, saved, play)


def observed_points(samples, frames):
    return {frame: shelf.point(frame, samples[frame]) for frame in sorted(set(frames))}


def pilot(paths, saved, play):
    edits, specs = schedules(paths)
    native, receipt, _ = run_batch("launches", edits, PILOT_END, WINDOWS, saved, play)
    starts, summary = [], {}
    for trial, frames in native.items():
        candidate, contact, floor, landing = specs[trial]
        check_contacts(candidate, contact, floor, frames)
        f_shelf = next((f for f in range(6811, PILOT_END + 1)
                       if (frames[f][0xCE], frames[f][0x1D], frames[f][0x490], frames[f][0x0E], frames[f][0x704])
                       == (112, 0, 255, 8, 0)), None)
        relevant = [contact, contact+1, floor, landing, landing+1, 6812, 6813, 6814]
        observations = observed_points(frames, relevant if f_shelf is None else [*relevant, f_shelf])
        summary[trial] = dict(open_shelf=f_shelf, sample=observations)
        if f_shelf is None:
            continue
        p = observations[f_shelf]
        possible_x = p["x"] + shelf.relaxed(p["speed"], END - f_shelf)
        possible_width = int(p["x"] + shelf.relaxed(p["speed"], max(0, p["side_timer"]-1))) - p["camera"]
        starts.append(dict(trial=trial, support=p, projected_x=possible_x, projected_width=possible_width))
    starts.sort(key=lambda r: (-r["projected_x"], -r["projected_width"],
                              not r["trial"].endswith("-right-coast"), r["trial"]))
    distinct = {}
    for row in starts:
        trial, p = row["trial"], row["support"]
        ram = native[trial][p["frame"]]
        key = (p["frame"], CORNER.state(ram), p["side_timer"], p["running_flag"], ram[0x0D])
        distinct.setdefault(key, row)
    qualifies = [r for r in distinct.values()
                 if r["projected_x"] >= shelf.TIMING_X and r["projected_width"] >= 132]
    if qualifies:
        selected = sorted(qualifies, key=lambda r: (
            r["support"]["frame"] != 6813, -r["projected_x"], -r["projected_width"], r["trial"]))[:2]
    else:
        by_name = {r["trial"]: r for r in starts}
        diagnostic = [by_name[name] for name in ("early-far-right-coast", "early-far-right-right")
                      if name in by_name]
        selected = diagnostic[:2] if diagnostic else starts[:1]
    requests = [dict(id=r["trial"], frame=r["support"]["frame"], x16=round(r["support"]["x"]*16),
                     motion=[r["support"][k] for k in ("speed", "force", "cache", "facing", "moving",
                                                      "running_flag", "running_timer")]) for r in qualifies[:4]]
    for r in requests:
        r["motion"][5] = bool(r["motion"][5])
    pace = subprocess.run([sys.executable, "-B", str(E316 / "pace.py")], cwd=ROOT, check=True,
                          input=json.dumps(requests), capture_output=True, text=True)
    return edits, native, selected, dict(native=receipt, observations=summary, starts=starts,
                                         distinct_shelves=len(distinct), distinct_qualifiers=len(qualifies),
                                         selected=selected, bound=json.loads(pace.stdout))


def carry(pilot_edits, anchors, selected, saved, play):
    jobs, plans = {}, {}
    for row in selected:
        trial, support = row["trial"], row["support"]["frame"]
        before = shelf.point(support-1, anchors[trial][support-1])
        can_coast = (before["speed"], before["cache"], before["state"]) in ((24, 24, 1), (24, 24, 2))
        dates = sorted({6815, support+1}) if support <= 6814 else [support+1]
        for release, coast in product(dates, (False, True) if can_coast else (False,)):
            edits = dict(pilot_edits[trial])
            if coast:
                edits[support] = PHASE.pad(B)
            edits.update((f, PHASE.pad(mask)) for f, mask in enumerate((RB, LB, RB | A), release))
            name = f"{trial}-r{release}-coast{int(coast)}"
            jobs[name], plans[name] = edits, (trial, support, coast)
    assert len(jobs) <= 8
    windows = (*WINDOWS[:-1], (6810, END))
    native, receipt, hashes = run_batch("carries", jobs, END, windows, saved, play)
    outcomes, witnesses = {}, {}
    for name, frames in native.items():
        trial, support, coast = plans[name]
        assert all(frames[f] == before for f, before in anchors[trial].items()
                   if f < support or (not coast and f == support))
        p = shelf.point(END, frames[END])
        gate = p["speed"] == 40 and p["separation"] >= 132 and p["engine"] == 8
        outcomes[name] = dict(trial=trial, support=shelf.point(support, frames[support]), endpoint=p,
                              stock_approach_gain=gate and p["x"] > shelf.STOCK_X,
                              source_screen=gate and p["x"] >= shelf.TIMING_X)
        movie = OUT / "carries/candidates" / f"{name}.fm2"
        assert H.digest(movie) == hashes[movie.name]
        witnesses[name] = movie, frames
    return witnesses, dict(native=receipt, outcomes=outcomes)


def pin(name, movie, rows, play):
    destination = HERE / "candidates" / f"{name}.fm2"
    folder = OUT / f"pinned-{name}"
    if play and not (folder / "validation.json").exists():
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(movie, destination)
        subprocess.run([sys.executable, "-B", str(ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"),
                        "--movie", str(destination), "--out", str(folder), "--start", "6789", "--end", str(END)],
                       cwd=ROOT, check=True)
    observed = CORNER.pinned(folder, destination, 6789, END)
    matched = {f: raw for f, raw in rows.items() if 6789 <= f <= END}
    assert H.digest(destination) == H.digest(movie) and all(observed[f] == raw for f, raw in matched.items())
    samples = observed_points(observed, (6789, 6790, 6796, 6797, 6798, *range(6809, 6815), END))
    for frame, p in samples.items():
        raw = observed[frame]
        p["vertical_speed"] = int.from_bytes(raw[0x9F:0xA0], signed=True)
        p["vertical_remainder"] = raw[0x433]
    return dict(movie=str(destination.relative_to(HERE)), sha256=H.digest(destination),
                trace_sha256=H.digest(folder / "trace.csv"), matched=len(matched), samples=samples)


def compact_pilot(report):
    columns = ["x", "y", "speed", "cache", "force", "camera", "side_timer"]
    observations = {name: {f: [p[k] for k in columns] for f, p in trial["sample"].items()}
                    for name, trial in report["observations"].items()}
    supports = {row["trial"]: [row["support"]["frame"], row["projected_x"], row["projected_width"]]
                for row in report["starts"]}
    return dict(native=report["native"], sample_columns=columns, samples=observations,
                support_columns=["frame", "relaxed_x6843", "relaxed_separation"],
                supports=supports, distinct_shelves=report["distinct_shelves"],
                distinct_qualifiers=report["distinct_qualifiers"], selected=report["selected"],
                bound=report["bound"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("paths", "pilot", "carry", "pin", "report"))
    stage = parser.parse_args().stage
    paths = build_paths(stage == "paths")
    if stage == "paths":
        print(json.dumps(paths, indent=2))
        return
    saved = CORNER.pinned(PHASE.LOCAL / "E311/fceux-transfer-001", shelf.PARENT, BRANCH, END)
    edits, anchors, selected, initial = pilot(paths, saved, stage == "pilot")
    if stage == "pilot":
        print(json.dumps(initial, indent=2))
        return
    witnesses, final = carry(edits, anchors, selected, saved, stage == "carry")
    if stage == "carry":
        print(json.dumps(final, indent=2))
        return
    winners = sorted(final["outcomes"], key=lambda name: (
        not final["outcomes"][name]["source_screen"], not final["outcomes"][name]["stock_approach_gain"],
        final["outcomes"][name]["endpoint"]["separation"] < 132, -final["outcomes"][name]["endpoint"]["x"], name))
    pins = {}
    if winners:
        name = winners[0]
        pins[name] = pin("early-wall-jump", *witnesses[name], stage == "pin")
    print(json.dumps(dict(paths=paths, pilot=compact_pilot(initial), carry=final, pinned=pins), indent=2))


if __name__ == "__main__":
    main()
