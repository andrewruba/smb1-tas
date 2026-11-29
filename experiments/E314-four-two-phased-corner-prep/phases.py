#!/usr/bin/env python3
"""Prepare stock NES 4-2 running phases and compare the first brick corner."""

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E314"
PARENT = ROOT / "experiments/E311-four-two-native-remake-start/candidates/remake-from-r000.fm2"
PARENT_SHA = "192f82846d338f925eaf93a8cb81086429cdc2ed407f4140b370aa3c35be9b79"
sys.path.insert(0, str(ROOT / "experiments/E309-four-two-fast-corner-gate"))
import corner  # noqa: E402
from try_inputs_v2 import validate_config  # noqa: E402


ROOT_FRAME, PREPARED, LAUNCH, A_END, CONTACT = (corner.ROOT_FRAME, corner.PREPARED, corner.LAUNCH,
                                             corner.A_END, corner.CONTACT)
BRANCH = 6632
SPANS = ((6633, 6644, 2, 56), (6664, 6682, 1, 28), (6687, 6705, 1, 28), (6715, 6727, 1, 28))
OMISSIONS = tuple((f, facing, gain) for start, end, facing, gain in SPANS for f in range(start, end+1))
MAX_LAYER, MAX_ADVANCES = 500_000, 16_000_000
CHECKPOINT = 6843
H = corner.hold
GROUND = corner.GROUND_MASKS
ROOM = (0x0E, 0x75F, 0x75C, 0x770, 0x772, 0x74E, 0x750, 0x751)
VERTICAL = (0xB5, 0xCE, 0x9F, 0x416, 0x433, 0x708, 0x709, 0x70A)
ROOT_FIELDS = (*ROOM, *VERTICAL, 0x0D, 0x3A1, 0x704, 0x723, 0x755, 0x785)
PARSER_FIELDS = (0x6A0, 0x71F, 0x725, 0x726, 0x73D, 0x773)


def pad(mask):
    return H.contact.fm2_pad(mask)


def phase_label(n):
    return "baseline" if n == 0 else f"phase-{n:02d}"


def preparation(n):
    early, late = OMISSIONS[:12], OMISSIONS[12:]
    count = max(0, (n-len(late)+1)//2)
    return early[:count] + late[:n-2*count]


def buttons(lines, indices, frame):
    return lines[indices[frame-1]].split(b"|")[2].decode("ascii").replace(" ", ".")


def root_config(archive):
    _, lines, indices, _ = H.h.read_movie(PARENT)
    for frame, facing, gain in OMISSIONS:
        for f in (frame-1, frame):
            r = archive[f]
            assert (r[0x0E], r[0x57], r[0x700], r[0x33], r[0x45], r[0x490], r[0x785]) == (
                8, 40, 40, facing, 1, 255, 0) and r[0x1D] in (1, 2), f
        before, after = (archive[f] for f in (frame-1, frame))
        assert buttons(lines, indices, frame).startswith("R.")
        assert H.contact.physics.extract(after).x16-H.contact.physics.extract(before).x16 == 40
        assert (before[0x705]-after[0x705]) % 256 == gain

    trials = []
    for n in range(1, 64):
        edits = [dict(frame=f, length=1, buttons="."+buttons(lines, indices, f)[1:]) for f, _, _ in preparation(n)]
        trials.append(dict(id=phase_label(n), edits=edits))
    windows = ((BRANCH, OMISSIONS[-1][0]), (ROOT_FRAME, ROOT_FRAME))
    ceiling = BRANCH + (len(trials)+2)*(ROOT_FRAME-BRANCH)
    assert ceiling == 15602
    ground = dict(id="running-floor", kind="diagnostic", start_frame=ROOT_FRAME, end_frame=ROOT_FRAME,
                  when={"0x075f": 3, "0x075c": 1, "0x000e": 8, "0x001d": 0, "0x00ce": 176})
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=ROOT_FRAME, trials=trials,
                references={}, continuations=[], milestones=[ground],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
                limits=dict(max_episodes=len(trials)+1, max_emulated_frames=ceiling))


def archived_controls():
    assert H.digest(PARENT) == PARENT_SHA
    observed = corner.pinned(LOCAL / "E311/fceux-transfer-001", PARENT, BRANCH, CONTACT)
    phase3 = corner.pinned(corner.ARCHIVE / "fceux-phase3-approach-001", corner.SOURCE, ROOT_FRAME, CONTACT)
    wider = corner.pinned(corner.ARCHIVE / "fceux-ranked-approach-001", corner.WIDER, PREPARED, CONTACT)
    pose, camera = corner.state(observed[ROOT_FRAME])
    assert (pose.x16, pose.speed, pose.cache, pose.force, pose.facing, pose.moving, pose.timer, camera) == (
        6929, 40, 40, 220, 1, 1, 10, 321)
    assert corner.state(phase3[ROOT_FRAME]) == (replace(pose, force=4), camera)
    tiles = corner.collision_tiles((observed, phase3, wider))
    controls = {name: corner.validate_control(data, tiles) for name, data in
                (("E311", observed), ("E309-phase3", phase3), ("E309-wider", wider))}
    vertical = {f: (phase3[f][0xCE], phase3[f][0x9F]) for f in range(LAUNCH, CONTACT+1)}
    assert all((r[f][0xCE], r[f][0x9F]) == y for r in (observed, wider) for f, y in vertical.items())
    return observed, phase3, tiles, vertical, controls


def replay_roots(job):
    OUT.mkdir(parents=True, exist_ok=True)
    config = OUT / "roots.json"
    with config.open("x") as handle:
        handle.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"),
                    "--movie", str(PARENT), "--config", str(config), "--out", str(OUT / "roots-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


def observed_roots(archive, job):
    folder = OUT / "roots-001"
    run = corner.load(folder / "run.json")
    trace = folder / "trace.csv"
    assert run["status"] == "complete" and run["config"] == job
    assert run["hashes_sha256"]["movie"] == PARENT_SHA and run["counters"]["control_replays"] == 1
    assert run["outputs_sha256"][trace.name] == H.digest(trace)
    observations = defaultdict(dict)
    for row in H.rows(trace):
        observations[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    assert list(observations) == [phase_label(n) for n in range(64)]
    control = observations["baseline"]
    assert all(archive[f] == b for f, b in control.items())
    before = control[ROOT_FRAME]
    anchor, camera = corner.state(before)
    loaded_at_root = corner.terrain(before)
    roots, rejected = {}, {}
    for n, (label, rows) in enumerate(observations.items()):
        assert list(rows) == list(control) and rows[BRANCH] == control[BRANCH]
        omitted = {f: gain for f, _, gain in preparation(n)}
        force_gain = 0
        for f, b in rows.items():
            force_gain += omitted.get(f, 0)
            saved = control[f]
            model, c = corner.state(b)
            old, old_c = corner.state(saved)
            if replace(model, force=old.force) != old or c != old_c or model.force != (old.force+force_gain) % 256:
                rejected[label] = dict(frame=f, reason="motion, camera or force differs")
                break
        else:
            b = rows[ROOT_FRAME]
            pose, c = corner.state(b)
            if any(b[a] != before[a] for a in ROOT_FIELDS+PARSER_FIELDS) or corner.terrain(b) != loaded_at_root:
                rejected[label] = dict(frame=ROOT_FRAME, reason="room, terrain or vertical state differs")
                continue
            assert replace(pose, force=anchor.force) == anchor and c == camera
            assert pose.force == (220+28*n) % 256 and pose.force not in roots
            movie = PARENT if n == 0 else folder / "candidates" / f"{label}.fm2"
            expected = PARENT_SHA if n == 0 else run["candidate_sha256"][movie.name]
            assert H.digest(movie) == expected
            roots[pose.force] = (n, (pose, c), movie, expected)
    return roots, dict(control_samples=len(control), counters=run["counters"],
                       trace_sha256=run["outputs_sha256"][trace.name], rejected=rejected,
                       measured=[dict(phase=n, force=force, sha256=sha) for force, (n, _, _, sha) in sorted(roots.items())])


def check_ground_recurrence(phase3, tiles):
    receipt = corner.load(corner.NATIVE / "run.json")
    trace = corner.NATIVE / "trace.csv"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["outputs_sha256"][trace.name] == H.digest(trace)
    groups = defaultdict(dict)
    for row in H.rows(trace):
        groups[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    assert groups.pop("baseline") == {f: phase3[f] for f in range(ROOT_FRAME, LAUNCH+1)}
    assert len(groups) == 64
    for first, second in product(GROUND, repeat=2):
        saved = groups[f"prep-{first:02x}-{second:02x}"]
        state = corner.state(saved[ROOT_FRAME])
        for f, mask in ((ROOT_FRAME+1, first), (PREPARED, second)):
            assert (saved[f][0xCE], saved[f][0x1D], saved[f][0x6FC]) == (176, 0, mask)
            state = corner.move(state, mask, f)
            assert state == corner.state(saved[f]), (first, second, f, state, corner.state(saved[f]))
        assert corner.terrain(saved[PREPARED]) == tiles
    return {"matched_updates": 128, "trace_sha256": receipt["outputs_sha256"][trace.name]}


def preparations(phase_roots):
    unique = {}
    shaped = Counter()
    for force, (n, r, _, _) in sorted(phase_roots.items()):
        for first, second in product(GROUND, repeat=2):
            middle = corner.move(r, first, ROOT_FRAME+1)
            s = corner.move(middle, second, PREPARED)
            pose, _ = s
            if pose.state == 0 and min(pose.speed, pose.cache) >= 25 and pose.collision == 255:
                unique.setdefault(s, (force, n, first, second, b""))
                shaped[force] += 1
    return unique, dict(sorted(shaped.items()))


def description(state, path):
    pose, camera = state
    force, n, first, second, air = path
    return dict(initial_force=force, phase=n, prep=[first, second], air=list(air),
                x=pose.x16/16, speed=pose.speed, cache=pose.cache, force=pose.force, camera=camera, facing=pose.facing)


def rank(roots, tiles, vertical):
    active, hits, layers, advances = roots, {}, [], 0
    incomplete = None
    for f in range(LAUNCH, CONTACT+1):
        if advances+4*len(active) > MAX_ADVANCES:
            incomplete = dict(frame=f, limit="movement advances")
            break
        following, right_rejections = {}, Counter()
        y, raw_y = vertical[f]
        base = 64 | (128 if f <= A_END else 0)
        for before, (force, n, first, second, masks) in active.items():
            for direction in range(4):
                advances += 1
                new = corner.move(before, base | direction, f)
                pose, camera = new
                if pose.speed <= 0 or camera > corner.MAX_CAMERA:
                    if pose.facing == 1:
                        right_rejections["nonpositive_speed" if pose.speed <= 0 else "camera_east"] += 1
                    continue
                hit = corner.probes(tiles, pose.x16, y, raw_y)
                if f < CONTACT and hit in ("clear", "left"):
                    s = replace(pose, collision=253 if hit == "left" else 255), camera
                    following.setdefault(s, (force, n, first, second, masks+bytes((direction,))))
                elif f == CONTACT and hit == "foot" and y % 16 >= 5:
                    hits.setdefault(new, (force, n, first, second, masks+bytes((direction,))))
                elif pose.facing == 1:
                    right_rejections[hit] += 1
        if len(following) > MAX_LAYER or len(hits) > MAX_LAYER:
            incomplete = dict(frame=f, limit="retained states", states=max(len(following), len(hits)))
            hits = {}
            break
        layers.append(dict(frame=f, live=len(following), contacts=len(hits), advances=advances,
                           right_facing_live=sum(pose.facing == 1 for pose, _ in following),
                           right_facing_rejections=dict(sorted(right_rejections.items()))))
        active = following

    ordered = sorted(hits, key=lambda s: (-s[0].x16, s[1], -s[0].speed, s[0].force))
    qualifying = [s for s in ordered if s[0].x16 >= corner.MIN_DEEP]
    best = {}
    for s in ordered:
        best.setdefault(s[0].facing, description(s, hits[s]))
    ties = [s for s in ordered if s[0].x16 == corner.MIN_DEEP-1]
    selected, seen = [], set()
    for s in qualifying:
        pose, _ = s
        key = (pose.speed, pose.cache, pose.force)
        if key in seen:
            continue
        selected.append(description(s, hits[s]))
        seen.add(key)
        if len(selected) == 2:
            break
    return dict(complete=incomplete is None, stop=incomplete, advances=advances, contacts=len(hits),
                qualifying_contacts=len(qualifying), layers=layers, leading_by_facing=best,
                wider_position_ties=dict(states=len(ties), forces=sorted({s[0].force for s in ties})), selected=selected)


def screen(phases, tiles, vertical):
    old, _ = preparations({4: phases[4]})
    previous = rank(old, tiles, vertical)
    expected = corner.load(corner.HERE / "evidence.json")["screen"]
    keys = ("advances", "contacts", "qualifying_contacts", "layers", "wider_position_ties")
    assert all(previous[k] == expected[k] for k in keys)
    roots, counts = preparations(phases)
    return dict(preparation_count=64*len(phases), valid_by_force=counts, merged_roots=len(roots),
                phase_four_control={k: previous[k] for k in keys if k != "layers"},
                screen=rank(roots, tiles, vertical))


def carry_movies(leaders, phases):
    _, wider_lines, wider_indices, _ = H.h.read_movie(corner.WIDER)
    movies = []
    for index, candidate in enumerate(leaders, 1):
        source = phases[candidate["initial_force"]][2]
        _, lines, indices, inputs = H.h.read_movie(source)
        mask_by_frame = dict(zip((ROOT_FRAME+1, PREPARED), candidate["prep"], strict=True))
        mask_by_frame.update((f, d | 64 | (128 if f <= A_END else 0))
                             for f, d in enumerate(candidate["air"], LAUNCH))
        assert list(mask_by_frame) == list(range(ROOT_FRAME+1, CONTACT+1))
        for name, tail_lines, tail_indices in (("transfer", lines, indices), ("wider", wider_lines, wider_indices)):
            edits = [dict(frame=f, length=1, buttons=pad(raw)) for f, raw in mask_by_frame.items()]
            edits.extend(dict(frame=f, length=1, buttons=buttons(tail_lines, tail_indices, f))
                         for f in range(CONTACT+1, CHECKPOINT+1))
            movie = OUT / f"corner-{index}-{name}.fm2"
            content = H.h.edited_movie(lines, indices, {"edits": edits})
            if movie.exists():
                assert movie.read_bytes() == content
            else:
                movie.write_bytes(content)
            _, _, _, new_inputs = H.h.read_movie(movie)
            assert all(old[::2] == new[::2] for old, new in zip(inputs, new_inputs, strict=True))
            assert new_inputs[:ROOT_FRAME] == inputs[:ROOT_FRAME] and new_inputs[CHECKPOINT:] == inputs[CHECKPOINT:]
            movies.append((movie, candidate))
    return movies


def measurements(movies, play):
    evidence = []
    for movie, expected in movies:
        folder = OUT / f"fceux-{movie.stem}-001"
        if play and not (folder / "validation.json").exists():
            subprocess.run([sys.executable, "-B", str(ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"),
                            "--movie", str(movie), "--out", str(folder), "--start", str(ROOT_FRAME),
                            "--end", str(CHECKPOINT)], cwd=ROOT, check=True)
        data = corner.pinned(folder, movie, ROOT_FRAME, CHECKPOINT)
        pose, camera = corner.state(data[CONTACT])
        probe_x = (pose.x16+16)/16
        contact = data[CONTACT]
        match = (contact[0xCE], contact[0x785], contact[0x490], pose.speed, probe_x, camera) == (
            118, 16, 254, 0, expected["x"], expected["camera"])
        samples = {}
        for f in (ROOT_FRAME, PREPARED, LAUNCH, CONTACT, 6796, 6814, CHECKPOINT):
            ram = data[f]
            p, c = corner.state(ram)
            samples[f] = dict(x=p.x16/16, y=ram[0xCE], camera=c, separation=p.x16//16-c, speed=p.speed,
                              cache=p.cache, force=p.force, state=p.state, side_timer=ram[0x785])
        pace = samples[CHECKPOINT]
        evidence.append(dict(movie=movie.name, sha256=H.digest(movie), expected=expected, contact_matches=match,
                             pace_gate=match and pace["x"] >= 564.125 and pace["separation"] >= 132
                             and pace["speed"] == 40 and data[CHECKPOINT][0x0E] == 8, samples=samples,
                             trace_sha256=H.digest(folder / "trace.csv")))
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "roots", "screen", "verify", "report"))
    stage = parser.parse_args().stage
    saved, phase3, tiles, vertical, controls = archived_controls()
    config = root_config(saved)
    validate_config(config, H.h.read_movie(PARENT)[3])
    checked = check_ground_recurrence(phase3, tiles)
    if stage == "check":
        print(json.dumps(dict(controls=controls, ground_control=checked, bounds=config["limits"]), indent=2))
        return
    if stage == "roots":
        replay_roots(config)
    roots, observed = observed_roots(saved, config)
    if stage == "roots":
        print(json.dumps(observed, indent=2))
        return
    if stage == "screen":
        result = screen(roots, tiles, vertical)
        (OUT / "screen.json").write_text(json.dumps(result, indent=2) + "\n")
    else:
        result = corner.load(OUT / "screen.json")
    leaders = result["screen"]["selected"]
    carry = [] if stage == "screen" else measurements(carry_movies(leaders, roots), stage == "verify")
    print(json.dumps(dict(parent_sha256=PARENT_SHA, controls=controls, ground_control=checked,
                          native=observed, search=result, pinned=carry), indent=2))


if __name__ == "__main__":
    main()
