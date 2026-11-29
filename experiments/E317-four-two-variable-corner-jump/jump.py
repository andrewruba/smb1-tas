#!/usr/bin/env python3
"""Compare dry jumps into the first stock NES 4-2 brick corner."""

import argparse
from dataclasses import replace
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E317"
sys.path.insert(0, str(ROOT / "experiments/E314-four-two-phased-corner-prep"))
import phases


def load_gravity():
    path = ROOT / "experiments/E146-four-two-warp-opening-jumps/opening.py"
    spec = importlib.util.spec_from_file_location("warp_room_gravity", path)
    module = importlib.util.module_from_spec(spec)
    # E146 and the older corner code import different files named model.
    previous_path = sys.path[:]
    corner_model = sys.modules.pop("model", None)
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path[:] = previous_path
        sys.modules.pop("model", None)
        if corner_model is not None:
            sys.modules["model"] = corner_model
    return module


corner = phases.corner
hold = corner.hold
gravity = load_gravity()
MIN_CONTACT = corner.MIN_DEEP
LAST_FRAME = 6790
ADVANCE_LIMIT = 34_000_000
LAYER_LIMIT = 500_000


def vertical_path(launch, held):
    vertical = gravity.leap(25)
    result = {}
    for frame in range(launch, LAST_FRAME + 1):
        vertical = gravity.fall(vertical, frame < launch + held)
        result[frame] = vertical
    return result


def checked_terrain(archive, tiles):
    per_frame = {frame: corner.terrain(archive[frame - 1]) for frame in range(6771, 6774)}
    assert per_frame[6773] == tiles
    for frame, terrain in per_frame.items():
        assert {key for key in tiles if terrain[key] != tiles[key]} <= {(448, 192)}, frame
        # The only stale tile is a coin. Its side contact awards the coin
        # without impeding movement, and the pinned terrain then makes it air.
        assert terrain[448, 192] in (0, 0xC2) and tiles[448, 192] == 0
        terrain[448, 192] = 0
    return per_frame


def prepare(phase_roots, terrain):
    active = {state: (force, ()) for force, (_, state, _, _) in phase_roots.items()}
    by_launch = {}
    for frame in range(6771, 6775):
        by_launch[frame] = {state: path for state, path in active.items()
                            if min(state[0].speed, state[0].cache) >= 25}
        if frame == 6774:
            break
        following = {}
        for before, (force, prep) in active.items():
            for mask in corner.GROUND_MASKS:
                after = corner.move(before, mask, 0)
                pose, camera = after
                assert pose.state == 0 and pose.collision == 255
                assert corner.probes(terrain[frame], pose.x16, 176, 0) == "foot"
                following.setdefault((pose, camera), (force, (*prep, mask)))
        active = following
    return by_launch


def contact_class(tiles, x16, vertical):
    y, speed, *_ = vertical
    hit = corner.probes(tiles, x16, y, speed % 256)
    if hit == "foot" and 117 <= y <= 127:
        return "deep"
    return hit


def can_qualify(frame, x16):
    return frame < corner.CONTACT or x16 >= MIN_CONTACT


def relaxed(positions, path, terrain, tiles):
    maxima, open_positions, targets = {}, {}, {}
    for frame, vertical in path.items():
        following, contacts = set(), set()
        frame_tiles = terrain.get(frame, tiles)
        for x16 in {old + step for old in positions for step in range(41)}:
            hit = contact_class(frame_tiles, x16, vertical)
            if hit == "deep":
                maxima[frame] = max(x16, maxima.get(frame, 0))
                if can_qualify(frame, x16):
                    contacts.add(x16)
            elif hit in ("clear", "left"):
                following.add(x16)
        positions = following
        open_positions[frame], targets[frame] = following, contacts
    allowed, later = {}, set()
    for frame in reversed(path):
        on_target_path = targets[frame] | (open_positions[frame] & later)
        allowed[frame] = on_target_path
        later = {x16 - step for x16 in on_target_path for step in range(41)}
    return maxima, allowed


def exact(roots, launch, held, path, terrain, tiles, limits, allowed):
    active = {state: (force, prep, b"") for state, (force, prep) in roots.items()}
    layers, contacts, best, selected = [], 0, {}, {}
    for frame, vertical in path.items():
        step_count = 4 * len(active)
        if limits["advances"] + step_count > ADVANCE_LIMIT:
            return layers, contacts, best, selected, ("advances", frame)
        limits["advances"] += step_count
        later = {}
        frame_tiles = terrain.get(frame, tiles)
        pad = 64 | (128 if frame < launch + held else 0)
        hits = {}
        for (pose, camera), (force, prep, air) in active.items():
            before = (replace(pose, state=1), camera) if frame == launch else (pose, camera)
            for direction in range(4):
                after, new_camera = corner.move(before, pad | direction, 0)
                if after.speed <= 0 or new_camera > corner.MAX_CAMERA:
                    continue
                if allowed is not None and after.x16 not in allowed[frame]:
                    continue
                hit = contact_class(frame_tiles, after.x16, vertical)
                if hit == "deep":
                    hits.setdefault((after, new_camera), (force, prep, air + bytes((direction,))))
                elif hit in ("clear", "left"):
                    after = replace(after, collision=253 if hit == "left" else 255)
                    later.setdefault((after, new_camera), (force, prep, air + bytes((direction,))))
        contacts += len(hits)
        for (pose, camera), (force, prep, air) in hits.items():
            key = (pose.x16, -camera, pose.speed, pose.cache, pose.force)
            evidence = dict(frame=frame, launch=launch, held=held, x=pose.x16/16,
                            camera=camera, speed=pose.speed, cache=pose.cache, force=pose.force,
                            starting_force=force, prep=prep, air=list(air), y=vertical[0])
            if frame not in best or key > best[frame][0]:
                best[frame] = (key, evidence)
            if can_qualify(frame, pose.x16):
                shape = (frame, pose.x16, camera, pose.speed, pose.force)
                selected.setdefault(shape, evidence)
        layers.append({"frame": frame, "live": len(later), "deep_states": len(hits)})
        width = len(later) + len(hits)
        limits["peak_layer"] = max(limits["peak_layer"], width)
        if width > LAYER_LIMIT:
            return layers, contacts, best, selected, ("retained states", frame)
        active = later
        if not active:
            break
    return layers, contacts, best, selected, None


def screen(roots, tiles, terrain):
    comparison = corner.load(phases.HERE / "evidence.json")["search"]["screen"]
    limits = {"advances": 0, "peak_layer": 0}
    relaxed_results, exact_results, qualifiers = [], [], []
    incomplete = None
    comparisons = []
    for launch, states in roots.items():
        positions = {p.x16 for p, _ in states}
        profiles = {}
        for held in range(1, 21):
            path = vertical_path(launch, held)
            profile = tuple((v[0], v[1]) for v in path.values())
            profiles.setdefault(profile, []).append(held)
        for holds in profiles.values():
            stock = launch == 6773 and 11 in holds
            held = 11 if stock else holds[0]
            path = vertical_path(launch, held)
            bounds, allowed = relaxed(positions, path, terrain, tiles)
            relaxed_results.append({"launch": launch, "holds": holds,
                                    "pre_contact_bound": {f: x/16 for f, x in bounds.items()}})
            if stock or any(allowed.values()):
                if stock:
                    path = {f: v for f, v in path.items() if f <= corner.CONTACT}
                    allowed = None
                comparisons.append((stock, launch, held, holds, path, allowed))
    comparisons.sort(key=lambda choice: (not choice[0], choice[2] != 11, choice[1], choice[2]))
    for stock, launch, held, holds, path, allowed in comparisons:
        start = limits["advances"]
        steps = exact(roots[launch], launch, held, path, terrain, tiles, limits, allowed)
        layers, hits, maxima, passing, stop = steps
        maxima = {f: v for f, (_, v) in maxima.items()}
        advances = limits["advances"] - start
        if stock and stop is None:
            assert hits == comparison["contacts"] and advances == comparison["advances"]
            assert maxima[corner.CONTACT]["x"] == 473.6875
        exact_results.append(dict(launch=launch, holds=holds, advances=advances, layers=layers,
                                  contacts=hits, best=maxima, qualifiers=len(passing)))
        qualifiers.extend(passing.values())
        if stop:
            incomplete = dict(launch=launch, held=held, limit=stop[0], frame=stop[1])
            break
    qualifiers.sort(key=lambda r: (r["frame"], -r["x"], r["camera"], -r["cache"], -r["force"]))
    lead_by_frame = {}
    for candidate in qualifiers:
        lead_by_frame.setdefault(candidate["frame"], candidate)
    selected = list(lead_by_frame.values())[:3]
    selected.extend(r for r in qualifiers[:3] if r not in selected)
    return dict(launch_states={f: len(v) for f, v in roots.items()}, relaxation=relaxed_results,
                exact=exact_results, advances=limits["advances"], peak_layer=limits["peak_layer"], incomplete=incomplete,
                qualified=len(qualifiers), selected=selected[:3])


def replay_job(result):
    parent_inputs = hold.h.read_movie(phases.PARENT)
    _, lines, indices, _ = parent_inputs
    trials = []
    expected = {}
    for index, candidate in enumerate(result["selected"], 1):
        start = candidate["launch"]
        contact = candidate["frame"]
        last_a = start + candidate["held"] - 1
        shift = contact - corner.CONTACT
        n = next(n for n in range(64) if (220 + 28*n) % 256 == candidate["starting_force"])
        prefix = {f: "." + phases.buttons(lines, indices, f)[1:]
                  for f, _, _ in phases.preparation(n)}
        prefix.update((f, phases.pad(mask)) for f, mask in enumerate(candidate["prep"], 6771))
        prefix.update((f, phases.pad(64 | (128 if f <= last_a else 0) | direction))
                      for f, direction in enumerate(candidate["air"], start))
        assert max(prefix) == contact
        variants = ("relative", "compressed") if shift == 1 else ("relative", "fixed")
        for kind in variants:
            edits = dict(prefix)
            for f in range(contact + 1, phases.CHECKPOINT + 1):
                row = f
                if kind == "relative" or (kind == "compressed" and f <= 6797):
                    row = f - shift
                edits[f] = phases.buttons(lines, indices, row)
            name = f"corner-{index}-{kind}"
            trials.append({"id": name, "edits": [dict(frame=f, length=1, buttons=buttons)
                                                  for f, buttons in sorted(edits.items())]})
            expected[name] = candidate
    assert len(trials) <= 6
    if not trials:
        return None, expected
    job = dict(schema_version=2, branch_frame=phases.BRANCH, end_frame=phases.CHECKPOINT, trials=trials,
               references={}, continuations=[],
               milestones=[dict(id="clip-floor", kind="diagnostic", start_frame=6789, end_frame=6818,
                                when={"0x000e": 8, "0x001d": 0, "0x00ce": 128})],
               trace_windows=[dict(start_frame=6769, end_frame=phases.CHECKPOINT)],
               limits=dict(max_episodes=len(trials)+1, max_emulated_frames=8400))
    phases.validate_config(job, parent_inputs[3])
    return job, expected


def checked_replays(screen_result, play):
    job, expected = replay_job(screen_result)
    if not expected:
        return []
    config = OUT / "native.json"
    folder = OUT / "native-001"
    if play:
        config.write_text(json.dumps(job, indent=2) + "\n")
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"),
                        "--movie", str(phases.PARENT), "--config", str(config), "--out", str(folder),
                        "--timeout", "120"], cwd=ROOT, check=True)
    receipt = corner.load(folder / "run.json")
    trace = folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["config"] == job
    assert receipt["outputs_sha256"][trace.name] == hold.digest(trace)
    assert receipt["hashes_sha256"]["movie"] == phases.PARENT_SHA and receipt["counters"]["control_replays"] == 1
    rows = {name: {} for name in ("baseline", *expected)}
    for row in hold.rows(trace):
        rows[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    original = corner.pinned(ROOT / "local/experiments/E311/fceux-transfer-001", phases.PARENT,
                             6769, phases.CHECKPOINT)
    assert rows.pop("baseline") == original
    summary = []
    for name, target in expected.items():
        sample = rows[name]
        assert list(sample) == list(original)
        contact_ram = sample[target["frame"]]
        pose, camera = corner.state(contact_ram)
        matching = (pose.x16, camera, pose.speed, contact_ram[0xCE], contact_ram[0x785],
                    contact_ram[0x490]) == (int(target["x"]*16)-16, target["camera"], 0, target["y"], 16, 254)
        end_ram = sample[phases.CHECKPOINT]
        end_pose, end_camera = corner.state(end_ram)
        separation = end_pose.x16//16-end_camera
        sha = receipt["candidate_sha256"][f"{name}.fm2"]
        movie = folder / "candidates" / f"{name}.fm2"
        assert hold.digest(movie) == sha
        live = (end_ram[0x0E], end_ram[0x75F], end_ram[0x75C]) == (8, 3, 1)
        qualifying = matching and live and end_pose.x16 >= 9026 and separation >= 132 and end_pose.speed == 40
        shelf = None
        for frame, ram in sample.items():
            if frame <= target["frame"] or (ram[0x0E], ram[0x1D], ram[0xCE]) != (8, 0, 112):
                continue
            support, support_camera = corner.state(ram)
            maximum = sum(min(40, support.speed+2*offset) for offset in range(1, phases.CHECKPOINT-frame+1))
            shelf = dict(frame=frame, x=support.x16/16, speed=support.speed, camera=support_camera,
                         ordinary_end_bound=(support.x16+maximum)/16)
            break
        summary.append(dict(name=name, sha256=sha, predicted_contact_matches=matching,
                            contact_frame=target["frame"], contact_x=pose.x16/16,
                            contact_y=contact_ram[0xCE], contact_camera=camera,
                            end_x=end_pose.x16/16, end_camera=end_camera, separation=separation,
                            raw_speed=end_pose.speed, live=live, qualifying=qualifying, first_shelf=shelf))
    return summary


def pinned_replays(native, play):
    ordered = sorted((r for r in native if r["predicted_contact_matches"]),
                     key=lambda r: (not r["qualifying"], not r["live"], r["separation"] < 132,
                                    -r["end_x"], -r["separation"], r["name"]))
    if not ordered:
        return []
    selected = [ordered[0]]
    if len(ordered) > 1:
        selected.append(min(ordered[1:], key=lambda branch: branch["contact_frame"]))
    branch_folder = OUT / "native-001"
    expected = {r["name"]: {} for r in selected}
    for row in hold.rows(branch_folder / "trace.csv"):
        samples = expected.get(row["episode_id"])
        if samples is not None:
            samples[int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    verification = []
    for branch in selected:
        name = branch["name"]
        movie = branch_folder / "candidates" / f"{name}.fm2"
        target = OUT / f"fceux-{name}-001"
        if play and not (target / "validation.json").exists():
            environment = os.environ | {"QT_QPA_PLATFORM": "offscreen", "SDL_VIDEODRIVER": "dummy"}
            validator = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
            subprocess.run([sys.executable, "-B", str(validator), "--movie", str(movie),
                            "--out", str(target), "--start", "6769", "--end", str(phases.CHECKPOINT)],
                           cwd=ROOT, env=environment, check=True, stdout=sys.stderr)
        samples = corner.pinned(target, movie, 6769, phases.CHECKPOINT)
        assert samples == expected[name], name
        keep = HERE / "candidates" / movie.name
        if play:
            keep.parent.mkdir(exist_ok=True)
            keep.write_bytes(movie.read_bytes())
        assert hold.digest(keep) == branch["sha256"]
        verification.append(dict(name=name, sha256=branch["sha256"], matched=len(samples),
                                 trace_sha256=hold.digest(target / "trace.csv")))
    return verification


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "replay", "pin", "report"))
    args = parser.parse_args()
    archive, phase3, tiles, _, corner_controls = phases.archived_controls()
    ground = phases.check_ground_recurrence(phase3, tiles)
    fixed_arc = vertical_path(6773, 11)
    for frame in range(6773, 6790):
        assert all(gravity.observed_vertical(r[frame]) == fixed_arc[frame] for r in (archive, phase3)), frame
    terrain = checked_terrain(archive, tiles)
    phase_roots, observed = phases.observed_roots(archive, phases.root_config(archive))
    roots = prepare(phase_roots, terrain)
    assert set(roots[6773]) == set(phases.preparations(phase_roots)[0])
    verification = dict(ground=ground, corner_controls=corner_controls, checked_gravity_updates=34,
                        phase_trace_sha256=observed["trace_sha256"])
    if args.stage == "check":
        print(json.dumps(verification, indent=2))
        return
    path = OUT / "screen.json"
    if args.stage == "screen":
        OUT.mkdir(parents=True, exist_ok=True)
        result = screen(roots, tiles, terrain)
        path.write_text(json.dumps(result, indent=2) + "\n")
    result = corner.load(path)
    replay = [] if args.stage == "screen" else checked_replays(result, args.stage == "replay")
    pinned = [] if args.stage in ("screen", "replay") else pinned_replays(replay, args.stage == "pin")
    print(json.dumps(dict(verification=verification, screen=result, native=replay, pinned=pinned), indent=2))


if __name__ == "__main__":
    main()
