#!/usr/bin/env python3
"""Scout real A11 stops and replay their exact held-camera recovery."""

import argparse
from collections import Counter, defaultdict
from itertools import groupby, product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import approach

geometry = approach.geometry
ROOT, OUT = approach.ROOT, approach.OUT
FIRST, BRIDGE = approach.FIRST, approach.BRIDGE
MOVIE = geometry.MOVIE
B, LB, RB, LRB = "......B.", ".L....B.", "R.....B.", "RL....B."
SCOUT_NAME = "scout"
ASCENT = "ascent-stop"


def read(path):
    return json.loads(path.read_text())


def execute(name, movie, config):
    output = OUT / f"{name}-001"
    config_path = OUT / f"{name}.json"
    config_path.write_text(json.dumps(config, indent=2) + "\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(config_path), "--out", str(output), "--timeout", "180"],
                   cwd=ROOT, check=True)
    return output


def edits(masks, start):
    result = []
    for mask, group in groupby(masks):
        length = sum(1 for _ in group)
        result.append(dict(frame=start, length=length, buttons=mask))
        start += length
    return result


def qualify():
    return read(OUT / "screen.json")["screen"]["qualifying"][:4]


def config():
    trials, seen = [], set()
    for target in qualify():
        launch = target["launch"]
        stop = target["stop_frame"]
        held = target["holds"][0]
        path = dict(enumerate(approach.arcade(target["speed_class"], held), launch))
        deep = next(frame for frame, (y, speed, *_) in path.items() if speed >= 0 and 117 <= y <= 127)
        last = max(frame for frame, (y, speed, *_) in path.items() if speed >= 0 and y <= 135)
        preps = [None] + list(product(range(max(FIRST + 1, launch - 2), launch), (LB, LRB)))
        brakes = [None] + list(product(range(stop - 9, stop, 2), (B, LB), (1, 2, 4)))
        for prep, brake, turn in product(preps, brakes, (deep - 1, deep)):
            masks = dict.fromkeys(range(FIRST + 1, BRIDGE + 1), RB)
            if prep:
                masks[prep[0]] = prep[1]
            if brake:
                start, pad, length = brake
                for frame in range(start, min(stop + 1, start + length)):
                    masks[frame] = pad
            for frame in range(stop + 1, last + 1):
                masks[frame] = LB if frame == turn else B
            for frame in range(launch, launch + held):
                masks[frame] = masks[frame][:-1] + "A"
            signature = tuple(masks.values())
            if signature in seen:
                continue
            seen.add(signature)
            trials.append(dict(id=f"ascent-{len(trials):03d}", edits=edits(signature, FIRST+1)))
    assert 0 < len(trials) <= 1000
    stop = geometry.event(ASCENT, 6936, 6944, {
        "0x006d": 3, "0x0086": {"min": 84, "max": 99},
        "0x00ce": {"min": 120, "max": 135},
        "0x009f": {"min": 128, "max": 255},
        "0x0057": 0, "0x0785": 16, "0x0490": 254
    })
    bridge = geometry.event("bridge", BRIDGE, BRIDGE, {})
    job = geometry.job(FIRST, BRIDGE, trials, [stop, bridge], FIRST)
    assert job["limits"]["max_emulated_frames"] <= 75_000
    return job


def run_scout():
    assert geometry.digest(MOVIE) == geometry.MOVIE_SHA
    execute(SCOUT_NAME, MOVIE, config())


def load_checks(output):
    readout = read(output / "run.json")
    trace = output / "trace.csv"
    assert readout["status"] == "complete" and readout["counters"]["control_replays"] == 1
    assert readout["outputs_sha256"][trace.name] == geometry.digest(trace)
    return readout, trace


def ascent_contacts(output, readout, trace):
    contacts = {}
    for row in geometry.rows(trace):
        episode = row["episode_id"]
        frame = int(row["frame"])
        if episode in contacts or episode == "baseline" or not 6936 <= frame <= 6944:
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if (ram[0x9F] < 128 or ram[0x490] != 254 or not 120 <= ram[0xCE] <= 135
                or not geometry.relevant(ram)):
            continue
        movie = output / f"candidates/{episode}.fm2"
        contacts[episode] = geometry.Contact(frame, ram, movie,
                                            readout["candidate_sha256"][movie.name], "E346/scout-001")
    return list(contacts.values())


def native_bridge(trace):
    counts = Counter()
    best = None
    for row in geometry.rows(trace):
        if int(row["frame"]) != BRIDGE or row["episode_id"] == "baseline":
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if any(ram[int(address, 16)] != expected for address, expected in geometry.ROOM.items()):
            continue
        sample = geometry.observed(ram)
        counts["live"] += 1
        offset, x = sample["offset"], sample["x"]
        meets_offset, meets_pace = offset >= 132, x >= 911.625
        counts["offset"] += meets_offset
        counts["pace"] += meets_pace
        counts["joint"] += meets_offset and meets_pace
        score = offset, x
        if best is None or score > best[0]:
            best = score, dict(trial=row["episode_id"], **sample)
    return dict(counts=counts, best=best[1] if best else None)


def exact():
    _, pinned = geometry.pinned_controls()
    output = OUT / f"{SCOUT_NAME}-001"
    readout, trace = load_checks(output)
    archived = approach.ROOT / "local/experiments/E130/fceux-fast-descent-001/trace.csv"
    parent = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in geometry.rows(archived)}
    checked = 0
    for row in geometry.rows(trace):
        if row["episode_id"] != "baseline":
            break
        frame = int(row["frame"])
        if frame in parent:
            assert bytes.fromhex(row["ram_hex"]) == parent[frame], frame
            checked += 1
    assert checked == 3
    groups = defaultdict(dict)
    projected = {(row["stop_frame"], row["camera"], row["stop_y"]) for row in qualify()}
    contacts = ascent_contacts(output, readout, trace)
    for row in contacts:
        _, camera, _ = row.motion
        key = row.frame, camera, row.ram[0xce]
        if key in projected:
            groups[key].setdefault(geometry.root_key(row), row)
    seeds = []
    for rank in range(12):
        for key, members in sorted(groups.items()):
            ordered = sorted(members.values(), key=lambda r: (-r.motion[0].x16, r.motion[0].force))
            if len(ordered) > rank:
                seeds.append(ordered[rank])
            if len(seeds) == 12:
                break
        if len(seeds) == 12:
            break

    moves, best, qualifiers, root_reports = 0, [], [], []
    for root in seeds:
        assert geometry.digest(root.movie) == root.checksum
        leader, winners, counts = geometry.recover(root, 4_000_000 - moves)
        moves += counts["advances"]
        root_reports.append(dict(frame=root.frame, movie=root.movie.name, stop=geometry.observed(root.ram), **counts))
        if leader:
            best.append(geometry.result_row(root, leader))
        qualifiers.extend(geometry.result_row(root, result) for result in winners[:4])
        if moves >= 4_000_000:
            break
    order = lambda row: (min(16 * (row["offset"] - 132), 16 * (row["bridge_projection"] - 911.625)),
                         row["offset"], row["bridge_projection"])
    result = dict(counters=readout["counters"], native_trace_sha256=readout["outputs_sha256"][trace.name],
                  checked_native_ram=checked, pinned_recovery_controls=pinned,
                  matched_stops=len(contacts), admitted_groups=len(groups),
                  admitted_distinct=sum(map(len, groups.values())), moves=moves, roots=root_reports,
                  native_bridge=native_bridge(trace),
                  best=sorted(best, key=order, reverse=True)[:12],
                  qualifying=sorted(qualifiers, key=order, reverse=True)[:12])
    (OUT / "exact.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def replay():
    results = read(OUT / "exact.json")
    finalists = results["qualifying"][:6] or results["best"][:1]
    verified = []
    for index, row in enumerate(finalists, 1):
        movie = ROOT / row["parent"]
        assert geometry.digest(movie) == row["parent_sha256"]
        motion = [geometry.hold_model.contact.fm2_pad(mask) for mask in row["masks"]]
        motion += [RB] * (BRIDGE - row["frame"])
        bridge = geometry.event("bridge", BRIDGE, BRIDGE, {})
        replay_job = geometry.job(row["start"], BRIDGE,
                                  [dict(id="witness", edits=edits(motion, row["start"] + 1))],
                                  [bridge], row["start"])
        label = f"replay-{index:02d}"
        output = execute(label, movie, replay_job)
        native, trace = load_checks(output)
        native_rows = {int(sample["frame"]): bytes.fromhex(sample["ram_hex"]) for sample in geometry.rows(trace)
                       if sample["episode_id"] == "witness"}
        held, bridged = (geometry.observed(native_rows[frame]) for frame in (row["frame"], BRIDGE))
        actual = held["x"], held["camera"], held["speed"], held["timer"]
        assert actual == (row["x"], row["camera"], row["speed"], 1), (row, actual)
        path = output / "candidates/witness.fm2"
        assert geometry.digest(path) == native["candidate_sha256"][path.name]
        if bridged["offset"] >= 132 and bridged["x"] >= 911.625 or index == 1:
            candidate = Path(__file__).resolve().parent / "candidates" / f"{label}.fm2"
            candidate.parent.mkdir(exist_ok=True)
            shutil.copyfile(path, candidate)
            pinned_output = OUT / f"fceux-{label}-001"
            environment = {**os.environ, "QT_QPA_PLATFORM": "minimal", "SDL_VIDEODRIVER": "dummy"}
            subprocess.run([sys.executable, "-B", str(geometry.EXPERIMENTS / "E105-eight-four-nearer-fish/verify.py"),
                            "--movie", str(candidate), "--out", str(pinned_output),
                            "--start", str(row["start"]), "--end", str(BRIDGE)],
                           cwd=ROOT, env=environment, check=True)
            saved_trace = pinned_output / "trace.csv"
            pinned = {int(s["frame"]): bytes.fromhex(s["ram_hex"]) for s in geometry.rows(saved_trace)}
            assert pinned == native_rows
            verified.append(dict(movie=str(candidate.relative_to(ROOT)), movie_sha256=geometry.digest(candidate),
                                 match_frames=len(pinned), held=held, bridge=bridged,
                                 trace_sha256=geometry.digest(saved_trace)))
    (OUT / "replay.json").write_text(json.dumps(verified, indent=2) + "\n")
    return verified


def west_witness():
    output = OUT / f"{SCOUT_NAME}-001"
    native, trace = load_checks(output)
    stops = ascent_contacts(output, native, trace)
    roots = [stop for stop in stops if stop.frame == 6938 and stop.motion[1] == 740
             and stop.ram[0xCE] == 121]
    stop = max(roots, key=lambda item: item.motion[0].x16)
    source = stop.movie
    assert geometry.digest(source) == stop.checksum
    candidate = Path(__file__).resolve().parent / "candidates/west-stop.fm2"
    candidate.parent.mkdir(exist_ok=True)
    shutil.copyfile(source, candidate)
    target = OUT / "fceux-west-stop-001"
    first = stop.frame - 2
    environment = {**os.environ, "QT_QPA_PLATFORM": "minimal", "SDL_VIDEODRIVER": "dummy"}
    subprocess.run([sys.executable, "-B", str(geometry.EXPERIMENTS / "E105-eight-four-nearer-fish/verify.py"),
                    "--movie", str(candidate), "--out", str(target), "--start", str(first),
                    "--end", str(BRIDGE)], cwd=ROOT, env=environment, check=True)
    pinned_trace = target / "trace.csv"
    receipt = read(target / "validation.json")
    toolchain = read(ROOT / "toolchain.json")
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == geometry.digest(pinned_trace)
    assert receipt["hashes"]["movie"] == stop.checksum
    assert receipt["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert receipt["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    pinned = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in geometry.rows(pinned_trace)}
    native_rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
                   for row in geometry.rows(trace)
                   if row["episode_id"] == source.stem and first <= int(row["frame"]) <= BRIDGE}
    assert pinned == native_rows and list(pinned) == list(range(first, BRIDGE + 1))
    result = dict(movie=str(candidate.relative_to(ROOT)), movie_sha256=stop.checksum, native_trial=source.stem,
                  trace_sha256=receipt["trace_sha256"], matching_ram_updates=len(pinned),
                  stop=dict(frame=stop.frame, **geometry.observed(pinned[stop.frame])),
                  inward_resets=sum(row[0x785] == 16 and row[0x490] == 253 for row in pinned.values()),
                  bridge=dict(frame=BRIDGE, **geometry.observed(pinned[BRIDGE])))
    (OUT / "witness.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def report():
    return dict(relaxed=read(OUT / "screen.json"), exact=read(OUT / "exact.json"),
                verified_west_stop=read(OUT / "witness.json"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("scout", "exact", "replay", "west-witness", "report"))
    stage = parser.parse_args().stage
    if stage == "scout":
        run_scout()
    else:
        result = {"exact": exact, "replay": replay, "west-witness": west_witness, "report": report}[stage]()
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
