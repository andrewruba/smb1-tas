#!/usr/bin/env python3
"""Compare controller inputs from archived right-facing 4-2 brick contacts."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E224-four-two-second-strip-combined"))
import strip as model


ARCHIVE = ROOT / "local/experiments/E130/edge-6924-001"
OUT = ROOT / "local/experiments/E307"
PARENT = ROOT / "experiments/E130-four-two-shelf-descent/candidates/fast-descent.fm2"
PARENT_HASH = "fd9ade2042b3dfac28a0e0df5a33a52f935c3291e4c2d1887a8e5ec1e414df16"
MANIFEST_HASH = "7b24a371668ca559d4434aa797ac61ebf4b2c2d6d01e209b4d2eb591dfc020d0"
TRACE_HASH = "d17a7b36b2d13b2b1236672e9a24a093799b912efa13e9b96c326f09c582a2d9"
CONTROL = "run-h11-coast6-brake6"
CONTROL_RAM_HASH = "c0868baf5019093a5fa7152fc78dce0b836291ae5bbc67575e0ed439758f8103"
ARCHIVE_END = 6951
MAX_ADVANCES = 2_000_000
MAX_LAYER = 160_000
WALKING_MASKS = model.hold.GROUND + tuple(raw | 128 for raw in model.AIR)
CAMERA_GOAL, BRIDGE_GOAL = 132, 911.625


def read_trace(path):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"])
            for row in model.hold.rows(path) if model.START <= int(row["frame"]) <= model.BRIDGE}


def pinned_left_control():
    relative, movie = model.PINNED["original"]
    folder = ROOT / "local/experiments" / relative
    receipt = json.loads((folder / "validation.json").read_text())
    timing = json.loads((ROOT / "toolchain.json").read_text())
    trace = folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == model.hold.digest(trace)
    assert receipt["hashes"]["movie"] == model.hold.digest(ROOT / "experiments" / movie)
    assert receipt["hashes"]["emulator"] == timing["fceux"]["binary_sha256"]
    assert receipt["hashes"]["rom"] == timing["baseline"]["rom_file_sha256"]
    count = model.trace_check(read_trace(trace))
    assert count == 23
    return count


def pinned_floor():
    folder = ROOT / "local/experiments/E130/fceux-fast-descent-001"
    trace = folder / "trace.csv"
    receipt = json.loads((folder / "validation.json").read_text())
    timing = json.loads((ROOT / "toolchain.json").read_text())
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == model.hold.digest(trace)
    assert receipt["hashes"]["movie"] == PARENT_HASH
    assert receipt["hashes"]["emulator"] == timing["fceux"]["binary_sha256"]
    assert receipt["hashes"]["rom"] == timing["baseline"]["rom_file_sha256"]
    ram = next(bytes.fromhex(row["ram_hex"]) for row in model.hold.rows(trace) if row["frame"] == "6921")
    assert (ram[0x6D], ram[0x86], ram[0x400], ram[0xCE], ram[0x1D], ram[0x57]) == (3, 42, 144, 176, 0, 40)


def eligible(ram):
    return (ram[0xCE], ram[0x9F], ram[0x57], ram[0x785], ram[0x33], ram[0x45],
            model.hold.camera(ram)) == (118, 0, 0, 16, 1, 1, 745)


def check_archive_updates(frames):
    count = 0
    for frame in range(model.START + 1, ARCHIVE_END + 1):
        before, observed = frames[frame - 1], frames[frame]
        assert observed[0xCE] == model.HEIGHTS[frame - model.START]
        actual = model.state(observed)
        predicted = model.step(model.state(before), observed[0x6FC], frame)
        assert predicted == actual, (frame, predicted, actual)
        count += 1
    return count


def archived():
    model.check_terrain()
    pinned_floor()
    report_file, trace = ARCHIVE / "run.json", ARCHIVE / "trace.csv"
    report = json.loads(report_file.read_text())
    assert model.hold.digest(report_file) == MANIFEST_HASH
    assert model.hold.digest(trace) == report["outputs_sha256"][trace.name] == TRACE_HASH
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    assert model.hold.digest(PARENT) == PARENT_HASH
    _, _, _, parent_inputs = model.hold.h.read_movie(PARENT)
    frames_by_name = defaultdict(dict)
    for row in model.hold.rows(trace):
        frame = int(row["frame"])
        if model.START <= frame <= ARCHIVE_END:
            frames_by_name[row["episode_id"]][frame] = bytes.fromhex(row["ram_hex"])

    exact_roots, roots = set(), {}
    highest_forces = set()
    histories = checked_updates = 0
    for name, frames in sorted(frames_by_name.items()):
        ram = frames[model.START]
        if not eligible(ram):
            continue
        assert (ram[0x416], ram[0x433], ram[0x1D], ram[0x490]) == (88, 24, 1, 254)
        motion, camera, timer = model.state(ram)
        assert 13_698 <= motion.x16 <= 13_711
        if motion.x16 == 13_711:
            highest_forces.add(motion.force)
        movie = ARCHIVE / "candidates" / f"{name}.fm2"
        assert model.hold.digest(movie) == report["candidate_sha256"][movie.name]
        _, _, _, inputs = model.hold.h.read_movie(movie)
        assert inputs[:6921] == parent_inputs[:6921]
        assert [(pad[0], pad[2]) for pad in inputs] == [(pad[0], pad[2]) for pad in parent_inputs]
        checked_updates += check_archive_updates(frames)
        histories += 1
        exact_roots.add(ram)
        roots.setdefault((motion, camera, timer), movie)

    assert sha256(frames_by_name[CONTROL][model.START]).hexdigest() == CONTROL_RAM_HASH
    assert histories == 48 and len(exact_roots) == 44
    assert highest_forces == {48, 136, 192, 248}
    checks = {"archived_histories": histories, "exact_ram_roots": len(exact_roots),
              "modeled_roots": len(roots), "root_forces_at_maximum_x": sorted(highest_forces),
              "native_updates": checked_updates, "pinned_left_updates": pinned_left_control()}
    return roots, checks


def screen(roots):
    active = {(state, False): (movie, b"") for state, movie in roots.items()}
    comparison = json.loads((Path(model.__file__).parent / "evidence.json").read_text())
    control_masks = comparison["screen"]["best"]["masks"]
    # Seed the score with a legal fixed recovery. Once all terrain contacts
    # have passed, discard only branches whose best possible X is worse.
    floor = 0
    checks = 0
    for start in roots:
        state = start
        for frame, pad in enumerate(control_masks, model.START + 1):
            if state[0].state:
                assert pad in model.AIR
            else:
                assert pad in WALKING_MASKS
            state = model.step(state, pad, frame)
            checks += 1
            pose, camera, timer = state
            if timer == 1:
                floor = max(floor, pose.x16 - 16 * camera)
                break
    assert floor > 0

    advances = checks
    terminals = held_passes = joint_passes = 0
    peak = len(active)
    best = best_joint = None
    for frame in range(model.START + 1, model.END + 1):
        following = {}
        for (before, hopped), (movie, path) in active.items():
            masks = model.AIR if before[0].state else WALKING_MASKS
            for pad in masks:
                assert advances < MAX_ADVANCES
                advances += 1
                state = model.step(before, pad, frame)
                pose, camera, timer = state
                minimum = min(floor, CAMERA_GOAL * 16)
                if frame >= model.LAST_SIDE and pose.x16 + model.hold.optimistic(
                        pose.speed, timer - 1) < 16 * camera + minimum:
                    continue
                path_next = path + bytes((pad,))
                jumped = hopped or bool(pad & 128)
                if timer != 1:
                    following.setdefault((state, jumped), (movie, path_next))
                    continue
                terminals += 1
                separation = pose.x16 - 16 * camera
                projected = pose.x16 + model.hold.optimistic(pose.speed, model.BRIDGE - frame)
                score = (separation, projected, -frame)
                witness = (score, frame, camera, pose, projected, movie, path_next, jumped)
                if best is None or score > best[0]:
                    best = witness
                    floor = max(floor, separation)
                if separation >= CAMERA_GOAL * 16:
                    held_passes += 1
                    if projected >= BRIDGE_GOAL * 16:
                        joint_passes += 1
                        if best_joint is None or score > best_joint[0]:
                            best_joint = witness
        assert len(following) <= MAX_LAYER
        peak = max(peak, len(following))
        active = following
    assert not active
    assert best is not None and best[0][0] == floor

    def record(witness):
        if witness is None:
            return None
        _, frame, camera, pose, projected, movie, path, jumped = witness
        return {"frame": frame, "x": pose.x16 / 16, "camera": camera,
                "separation": pose.x16 / 16 - camera, "raw_speed": pose.speed,
                "projected_x_6982": projected / 16, "hopped": jumped,
                "parent": str(movie.relative_to(ROOT)), "masks": list(path)}

    return {"advances": advances, "fixed_recovery_updates": checks,
            "peak_states": peak, "terminal_holds_evaluated": terminals,
            "held_passes": held_passes, "joint_passes": joint_passes,
            "best": record(best), "best_joint": record(best_joint)}


def export(report):
    selected = report["screen"]["best_joint"] or report["screen"]["best"]
    if selected is None:
        raise SystemExit("No modeled terminal hold to export")
    movie = ROOT / selected["parent"]
    _, lines, indices, _ = model.hold.h.read_movie(movie)
    masks = selected["masks"] + [65] * (model.BRIDGE - selected["frame"])
    edits = [{"frame": frame, "length": 1, "buttons": model.hold.contact.fm2_pad(mask)}
             for frame, mask in enumerate(masks, model.START + 1)]
    destination = OUT / "right-facing-hold.fm2"
    destination.write_bytes(model.hold.h.edited_movie(lines, indices, {"edits": edits}))
    return {"movie": str(destination.relative_to(ROOT)), "sha256": model.hold.digest(destination)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "export"))
    stage = parser.parse_args().stage
    if stage == "export":
        report = export(json.loads((OUT / "screen.json").read_text()))
    else:
        roots, checks = archived()
        report = {"checks": checks}
        if stage == "screen":
            report["screen"] = screen(roots)
            OUT.mkdir(parents=True, exist_ok=True)
            (OUT / "screen.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
