#!/usr/bin/env python3
"""Retune NES Mario's pre-contact fraction and check both west-camera side probes."""

from collections import Counter
from dataclasses import replace
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E464"
sys.path.insert(0, str(HERE.parent / "E458-four-two-stacked-strip-contact-phase"))
import contact

handoff, steering, side, hold, carry = contact.handoff, contact.steering, contact.side, contact.hold, contact.carry
carry.OUT = OUT
PARENT = HERE.parent / "E179-four-two-stacked-strip-crest/candidates/west-camera-stop.fm2"
VERIFY = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
FIRST, LAUNCH, FOOT, LAST, BRIDGE = 6896, 6898, 6914, 6922, 6982
MINIMUM, CAMERA, LEFT_EDGE = 12685, 680, 798 * 16
BUDGET, WIDTH = 2_000_000, 120_000


def read_roots():
    control, control_sha = carry.pin_samples(PARENT, handoff.ARCHIVE / "E179/fceux-west-001")
    toolchain = carry.load(ROOT / "toolchain.json")
    tiles = handoff.terrain(control[6909])
    checked_tiles, x16, pins = handoff.controls()
    assert tiles == checked_tiles and x16 == 11969
    assert pins["E179"]["trace_sha256"] == control_sha
    folder = side.ARCHIVE / "hold-001"
    receipt_path, trace = folder / "run.json", folder / "trace.csv"
    receipt = carry.load(receipt_path)
    trace_pin, receipt_pin, _ = side.ARCHIVES["hold"]
    assert carry.digest(receipt_path) == receipt_pin
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert receipt["outputs_sha256"]["trace.csv"] == carry.digest(trace) == trace_pin
    roots, stock = {}, None
    for name, frame, ram in carry.observed(folder):
        if frame != FIRST or not name.startswith("coast-"):
            continue
        assert (carry.x16(ram), carry.camera(ram), ram[0xCE], ram[0x57],
                ram[0x1D], ram[0x785], ram[0x490]) == (11969, 636, 112, 40, 0, 0, 255)
        assert handoff.terrain(ram) == tiles
        movie = folder / "candidates" / f"{name}.fm2"
        assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
        state = side.state(ram)
        assert state not in roots
        roots[state] = movie
        if name == "coast-00":
            stock = state
    assert {state[0].force for state in roots} == set(range(0, 256, 4))
    original_lines = carry.fm2.read_movie(PARENT)[3]
    assert original_lines[:FIRST] == carry.fm2.read_movie(roots[stock])[3][:FIRST]
    return roots, stock, control, tiles, dict(west_trace_sha256=control_sha, coast_trace_sha256=trace_pin)


def open_step(before, raw, frame, arc, tiles):
    pose, camera, timer = before
    assert not timer and pose.x16 // 16 - camera == 112
    if frame == LAUNCH:
        if pose.cache < 25:
            return None
        pose = replace(pose, state=1)
    if frame >= LAUNCH:
        return contact.move((pose, camera, timer), raw, arc[frame], tiles)
    moved = hold.contact.motion(pose, raw)
    assert 749 * 16 <= moved.x16 <= 751 * 16
    assert any(tiles[(probe + moved.x16 // 16) & ~15, 144] for probe in (3, 12))
    return moved, camera + max(0, moved.x16 // 16 - pose.x16 // 16), 0


def compare_control(stock, measured, arc, tiles):
    raw = carry.fm2.read_movie(PARENT)[3]
    current = stock
    for f in range(FIRST + 1, LAST + 1):
        # The FM2 reader uses wire order; the motion model uses NES RAM order.
        pad = int(f"{raw[f - 1][1]:08b}"[::-1], 2)
        if f <= FOOT:
            current = open_step(current, pad, f, arc, tiles)
        else:
            current = steering.foot_step(current, pad, arc[f][0])
        if f in measured:
            assert measured[f][0x6FC] == pad
            assert current == side.state(measured[f]), (f, current, side.state(measured[f]))
            actual_vertical = tuple(measured[f][address] for address in handoff.VERTICAL)
            assert (actual_vertical[0], carry.signed(actual_vertical[1]), *actual_vertical[2:]) == arc[f]
    return len([f for f in measured if FIRST < f <= LAST])


def opening(roots, arc, tiles):
    active = {state: (movie, b"") for state, movie in roots.items()}
    counts, advances = {}, 0
    for f in range(FIRST + 1, FOOT + 1):
        next_layer = {}
        a = 128 if LAUNCH <= f <= 6908 else 0
        for before, (movie, history) in active.items():
            for raw in side.AIR:
                advances += 1
                pad = raw | a
                after = open_step(before, pad, f, arc, tiles)
                if after is None:
                    continue
                pose, camera, timer = after
                if f == FOOT:
                    qualified = timer == 16 and camera == CAMERA and pose.x16 + 16 >= MINIMUM
                else:
                    qualified = (not timer and 0 <= pose.speed <= 40 and camera <= CAMERA
                                 and pose.x16 + (FOOT - f) * 40 >= MINIMUM)
                if qualified:
                    next_layer.setdefault(after, (movie, history + bytes((pad,))))
        active = next_layer
        counts[f] = len(active)
        assert len(active) <= WIDTH and advances <= BUDGET
    return active, dict(advances=advances, widths=counts,
                        contact_xs=dict(sorted(Counter(p.x16 / 16 for p, _, _ in active).items())))


def probe(before, raw, vertical, tiles):
    pose, camera, timer = before
    moved = hold.contact.motion(pose, raw)
    hit = handoff.probe(tiles, moved.x16, vertical[0], vertical[1] >= 0)
    after = steering.foot_step(before, raw, vertical[0])
    if after is not None:
        assert after[1] == camera and timer > 0
    return after, moved, hit


def describe(f, before, moved, after, hit):
    old, _, _ = before
    pose, camera, timer = after
    return dict(frame=f, prior_x=old.x16 / 16, x_before_probe=moved.x16 / 16, x=pose.x16 / 16,
                facing=moved.facing, moving=moved.moving, raw_before_probe=moved.speed,
                raw_after=pose.speed, force=pose.force, timer=timer, camera=camera, probe=hit,
                east_step=hit == "left" and pose.x16 == moved.x16 + 16)


def next_hold_bound(point):
    # With both upper-side updates spent, the next tile touch is the lower
    # support. Give positive acceleration of two speed units per update.
    end = point["frame"] + point["timer"] - 1
    x16, speed = round(point["x"] * 16), point["raw_after"]
    for f in range(point["frame"] + 1, end + 1):
        speed = min(24 if f <= 6933 else 40, speed + 2)
        x16 += speed
    return x16


def carry_contact(active, arc, tiles, spent):
    all_counts, advances, leaders = {}, 0, {}
    for f in range(FOOT + 1, LAST + 1):
        following, samples = {}, []
        for before, (movie, history) in active.items():
            for raw in side.AIR:
                advances += 1
                after, moved, hit = probe(before, raw, arc[f], tiles)
                if after is None:
                    continue
                recipe = movie, history + bytes((raw,))
                following.setdefault(after, recipe)
                if f >= 6921:
                    samples.append((describe(f, before, moved, after, hit), recipe))
        active = following
        all_counts[f] = dict(distinct=len(active))
        assert len(active) <= WIDTH and advances + spent <= BUDGET
        if samples:
            counts = Counter(item[0]["probe"] for item in samples)
            accepted = sum(item[0]["east_step"] for item in samples)
            all_counts[f].update(probes=counts, accepted_east=accepted)
            if f == LAST and counts["left"]:
                brushed = [point for point, _ in samples if point["probe"] == "left" and not point["east_step"]]
                all_counts[f]["optimistic_last_held_x"] = max(map(next_hold_bound, brushed)) / 16
            ranked = sorted(samples, key=lambda item: (item[0]["east_step"], item[0]["probe"] == "left",
                                                         item[0]["x"], item[0]["x_before_probe"],
                                                         item[0]["raw_after"]), reverse=True)
            leaders[f] = ranked[0]
    return leaders, dict(advances=advances, layers=all_counts)


def summary_point(frame, ram):
    return contact.checkpoint(frame, ram) | dict(facing=ram[0x33], moving=ram[0x45], collision=ram[0x490])


def export(label, case):
    expected, (parent, pads) = case
    _, lines, indices, _ = carry.fm2.read_movie(parent)
    edits = [dict(frame=f, length=1, buttons=hold.contact.fm2_pad(button))
             for f, button in enumerate(pads, FIRST + 1)]
    # The diagnostic uses the exact E179 tail so its motion can be compared.
    _, base_lines, base_indices, _ = carry.fm2.read_movie(PARENT)
    for f in range(expected["frame"] + 1, BRIDGE + 1):
        buttons = base_lines[base_indices[f - 1]].decode("ascii").split("|")[2]
        edits.append(dict(frame=f, length=1, buttons=buttons))
    target = OUT / f"{label}.fm2"
    target.write_bytes(carry.fm2.edited_movie(lines, indices, dict(edits=edits)))
    return target, dict(parent=parent.name, pads=list(pads), probe=expected, movie_sha256=carry.digest(target))


def pin(movie, label):
    for folder in (OUT / f"pin-{label}", OUT / f"pin-{label}-retry"):
        receipt = folder / "validation.json"
        if receipt.exists() and carry.load(receipt)["status"] == "complete":
            return carry.pin_samples(movie, folder)
        if not folder.exists():
            run = subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                                  "--start", str(FIRST), "--end", str(BRIDGE)], cwd=ROOT, stdout=sys.stderr,
                                 env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"))
            if run.returncode == 0:
                return carry.pin_samples(movie, folder)
    raise RuntimeError(f"No completed power-on replay for {label}")


def trial_inputs(movie):
    _, lines, indices, _ = carry.fm2.read_movie(movie)
    return [lines[index].decode("ascii").split("|")[2].replace(" ", ".")
            for index in indices[FIRST:BRIDGE]]


def recovery_summary(rows):
    held = next((f for f in range(6929, 6941) if rows[f][0x785] == 1), None)
    floor = next((f for f in range(6929, 6941) if rows[f][0x1D] == 0 and rows[f][0xCE] == 112), None)
    return dict(held=summary_point(held, rows[held]) if held else None,
                lower_support=summary_point(floor, rows[floor]) if floor else None,
                bridge=summary_point(BRIDGE, rows[BRIDGE]), live=carry.live(rows[BRIDGE]))


def recovery_cases(movies, control):
    baseline = trial_inputs(PARENT)
    plans = {}
    for label, movie in movies.items():
        inherited = trial_inputs(movie)
        assert carry.fm2.read_movie(movie)[3][:FIRST] == carry.fm2.read_movie(PARENT)[3][:FIRST]
        for setup in ("plain", "delay", "turn-6933", "turn-6934"):
            for jump in (6944, 6946):
                rows = inherited.copy()
                for f in range(6923, BRIDGE + 1):
                    rows[f - FIRST - 1] = "R.....B."
                if setup == "delay":
                    rows[6923 - FIRST - 1] = "......B."
                if setup.startswith("turn"):
                    start = int(setup.split("-")[1])
                    for f in range(start, start + 4):
                        rows[f - FIRST - 1] = "RL....B."
                rows[jump - FIRST - 1] = "R.....BA"
                assert rows != baseline
                plans[f"{label}-{setup}-{jump}"] = tuple(rows)
    assert len(plans) <= 32
    windows = ((6909, 6923), (6929, 6940), (BRIDGE, BRIDGE))
    job = carry.job_for(PARENT, FIRST, BRIDGE, tuple(plans.items()), windows)
    assert job["limits"]["max_emulated_frames"] <= 33_000
    observations, receipt = carry.batch("recovery", PARENT, job, True)
    expected = {frame: control[frame] for a, b in windows for frame in range(a, b + 1)}
    assert observations.pop("baseline") == expected
    assert set(observations) == set(plans)
    outcome = {label: recovery_summary(rows) for label, rows in observations.items()}
    def score(label):
        result = outcome[label]
        point = result["bridge"]
        return result["live"], point["speed"] == 40, point["gap"], point["x"]
    best = max(outcome, key=score)
    handoff_index = LAST - FIRST
    matched_masks = tuple(baseline[:handoff_index]) + plans[best][handoff_index:]
    comparison = carry.job_for(PARENT, FIRST, BRIDGE, (("matched-restart", matched_masks),), windows)
    matched, match_receipt = carry.batch("matched-restart", PARENT, comparison, True)
    assert matched.pop("baseline") == expected
    assert match_receipt["advances"] + receipt["advances"] <= 33_000
    folder = OUT / receipt["batch"] / "candidates"
    movie = folder / f"{best}.fm2"
    assert receipt["candidates"][movie.name] == carry.digest(movie)
    actual, sha = pin(movie, best)
    assert all(actual[f] == ram for f, ram in observations[best].items())
    retained = HERE / "candidates" / "west-side-fraction.fm2"
    retained.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, retained)
    del receipt["candidates"]
    del match_receipt["candidates"]
    return dict(receipt=receipt, control_matches=len(expected), best=best,
                selected=outcome[best], outcomes=outcome, trace_sha256=sha,
                matched_restart=recovery_summary(matched["matched-restart"]), matched_receipt=match_receipt,
                movie_sha256=carry.digest(retained), matching_samples=len(observations[best]))


def run(confirm):
    roots, stock, control, tiles, controls = read_roots()
    arc = dict(handoff.arc(LAUNCH, 11, LAST))
    checked = compare_control(stock, control, arc, tiles)
    candidates, prepare = opening(roots, arc, tiles)
    leads, contact_checks = carry_contact(candidates, arc, tiles, prepare["advances"])
    report = dict(controls=controls | {"matching_movement_updates": checked, "measured_roots": len(roots)},
                  opening=prepare, contact=contact_checks,
                  control=[summary_point(f, control[f]) for f in (6914, 6920, 6921, 6922, 6937, BRIDGE)])
    replay_movies = {}
    for frame, case in leads.items():
        label = f"west-{frame}"
        movie, result = export(label, case)
        report[label] = result
        changed = case[0]
        if confirm and (changed["probe"] == "left" or changed["x"] > carry.x16(control[frame]) / 16):
            actual, sha = pin(movie, label)
            current = side.state(actual[FIRST])
            assert roots[current] == case[1][0]
            for f in range(FIRST + 1, frame + 1):
                raw = actual[f][0x6FC]
                if f <= FOOT:
                    current = open_step(current, raw, f, arc, tiles)
                else:
                    current = steering.foot_step(current, raw, arc[f][0])
                assert current == side.state(actual[f]), (f, current, side.state(actual[f]))
            assert (carry.x16(actual[frame]) / 16, carry.camera(actual[frame]), actual[frame][0x785]) == (
                changed["x"], changed["camera"], changed["timer"])
            date = next((f for f in range(6923, BRIDGE + 1) if actual[f][0x785] == 1), None)
            date = [] if date is None else [date]
            result["pin"] = dict(trace_sha256=sha, state_updates=frame-FIRST,
                                 points=[summary_point(f, actual[f]) for f in sorted(set(
                [6914, 6920, 6921, 6922, 6933, BRIDGE] + date))])
            if changed["probe"] == "left":
                replay_movies[label] = movie
    if replay_movies:
        report["recovery"] = recovery_cases(replay_movies, control)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pin", action="store_true")
    OUT.mkdir(parents=True, exist_ok=True)
    print(json.dumps(run(parser.parse_args().pin), indent=2))
