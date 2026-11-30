#!/usr/bin/env python3
"""Compare the deep-foot inputs before the E220 upper-strip restart."""

from collections import Counter, defaultdict
from dataclasses import replace
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E220-four-two-upper-side-timer"))
import side

hold = side.hold
OUT = ROOT / "local/experiments/E337"
ROOT_FIRST, ROOT_LAST = 6910, 6921
TARGET, PACE = 132, 14586
WIDTH, BUDGET = 500_000, 8_000_000


def load_history(trace):
    histories = defaultdict(dict)
    for row in hold.rows(trace):
        frame = int(row["frame"])
        if ROOT_FIRST <= frame <= side.END:
            histories[row.get("episode_id", "pinned")][frame] = bytes.fromhex(row["ram_hex"])
    return histories


def foot_step(before, raw, y):
    pose, camera, timer = before
    moved = hold.contact.motion(pose, raw)
    x = moved.x16 // 16
    timer = max(0, timer - 1)
    if not timer and moved.x16 > pose.x16:
        camera += max(0, x - pose.x16 // 16)
    collision = None
    if 48 <= y <= 63 and any(800 <= x + probe < 832 for probe in (3, 12)):
        if y <= 52:
            return None
        collision = moved.moving
    elif 56 <= y <= 71:
        if 800 <= x + 2 < 832:
            collision = 2
        elif 800 <= x + 13 < 832:
            collision = 1
    if not 784 <= x <= 815:
        return None
    moved = replace(moved, collision=255)
    if collision:
        stops = moved.speed >= 0 if collision == 1 else moved.speed <= 0
        moved = hold.contact.physics.impede(moved, collision)
        if stops:
            timer = 16
    return moved, camera, timer


def root_at(saved):
    for frame in range(max(ROOT_FIRST, min(saved)), ROOT_LAST + 1):
        ram = saved[frame]
        if ram[0x785] == 16 and ram[0x57] == 0 and 53 <= ram[0xCE] <= 63:
            return frame
    raise ValueError("No archived deep upper contact")


def inspect(saved):
    branch = root_at(saved)
    vertical = tuple(saved[f][0xCE] for f in range(branch + 1, ROOT_LAST + 1))
    for frame, y in enumerate(vertical, branch + 1):
        before, after = saved[frame - 1], saved[frame]
        assert before[0xB5] == after[0xB5] == 1
        assert before[0x1D] == after[0x1D] == 1 and after[0x9F] < 128
        assert after[0x704] == before[0x723] == before[0x3A1] == 0
        result = foot_step(side.state(before), after[0x6FC], y)
        assert result == side.state(after), (frame, result, side.state(after))
    assert (saved[ROOT_LAST][0xCE], saved[ROOT_LAST][0x9F],
            saved[ROOT_LAST][0x416], saved[ROOT_LAST][0x433]) == (63, 3, 88, 120)
    return branch, side.state(saved[branch]), vertical


def collect():
    side.check_terrain()
    roots, evidence = {}, {}
    tools = json.loads((ROOT / "toolchain.json").read_text())
    for label, (trace_hash, manifest_hash, stem) in side.ARCHIVES.items():
        folder = side.ARCHIVE / f"{label}-001"
        receipt = folder / "run.json"
        archive = json.loads(receipt.read_text())
        trace = folder / "trace.csv"
        assert archive["status"] == "complete" and archive["counters"]["control_replays"] == 1
        assert hold.digest(receipt) == manifest_hash and hold.digest(trace) == trace_hash
        assert archive["outputs_sha256"]["trace.csv"] == trace_hash
        native = load_history(trace)
        counts = Counter()
        for key, saved in native.items():
            root = inspect(saved)
            movie = folder / "candidates" / f"{key}.fm2"
            assert archive["candidate_sha256"][movie.name] == hold.digest(movie)
            roots.setdefault(root, movie)
            counts["foot_updates"] += len(root[2])
            counts["recovery_updates"] += side.check_rows(saved)
        fceux = side.ARCHIVE / f"fceux-{label}-001"
        fceux_trace = fceux / "trace.csv"
        pinned = json.loads((fceux / "validation.json").read_text())
        movie = ROOT / "experiments/E218-four-two-first-strip-coast/candidates" / f"{stem}.fm2"
        assert pinned["status"] == "complete" and pinned["trace_sha256"] == hold.digest(fceux_trace)
        assert pinned["hashes"]["movie"] == hold.digest(movie)
        assert pinned["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
        assert pinned["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
        saved = load_history(fceux_trace)["pinned"]
        counts["pinned_foot_updates"] = len(inspect(saved)[2])
        counts["pinned_recovery_updates"] = side.check_rows(saved)
        evidence[label] = dict(histories=len(native), native_trace=trace_hash,
                               pinned_trace=pinned["trace_sha256"], **counts)
    return roots, evidence


def by_vertical(roots):
    groups = defaultdict(dict)
    for (branch, state, vertical), movie in roots.items():
        groups[vertical][state] = branch, movie, b""
    return groups


def upper(roots):
    finish, advances, peak, exclusions = {}, 0, 0, 0
    for vertical, active in by_vertical(roots).items():
        for index, y in enumerate(vertical):
            following = {}
            remaining = len(vertical) - index - 1
            for before, (branch, movie, pads) in active.items():
                for raw in side.AIR:
                    advances += 1
                    after = foot_step(before, raw, y)
                    if after is None:
                        exclusions += 1
                        continue
                    pose, camera, timer = after
                    # Even with a correction every remaining update, a farther
                    # west pose cannot reach either of E220's upper-side checks.
                    if pose.x16 + 16 * remaining < 797 * 16 or camera > 682 or timer <= remaining:
                        continue
                    following.setdefault(after, (branch, movie, pads + bytes((raw,))))
            active = following
            peak = max(peak, len(active))
            assert peak <= WIDTH and advances <= BUDGET
        for state, path in active.items():
            finish.setdefault(state, path)
    return finish, dict(advances=advances, peak=peak, exclusions=exclusions, handoffs=len(finish))


def recover(roots, used):
    active = {(state, False): path for state, path in roots.items()}
    terminal, advances, peak = {}, 0, len(active)
    for frame in range(side.START + 1, side.END + 1):
        following = {}
        for (before, hopped), (branch, movie, pads) in active.items():
            options = side.AIR if before[0].state else hold.GROUND + tuple(raw | 128 for raw in side.AIR)
            for raw in options:
                advances += 1
                assert used + advances <= BUDGET
                after = side.step(before, raw, frame)
                pose, camera, timer = after
                if frame >= 6923 and pose.x16 + hold.optimistic(pose.speed, timer - 1) < 16 * (camera + 131):
                    continue
                path = branch, movie, pads + bytes((raw,))
                if timer == 1:
                    terminal.setdefault((frame, after, hopped or bool(raw & 128)), path)
                else:
                    following.setdefault((after, hopped or bool(raw & 128)), path)
        active = following
        peak = max(peak, len(active))
        assert peak <= WIDTH
    assert not active

    def score(key):
        frame, (pose, camera, _), _ = key
        return pose.x16 - camera * 16, pose.x16 + hold.optimistic(pose.speed, side.BRIDGE - frame)

    def describe(key):
        frame, (pose, camera, timer), hopped = key
        branch, movie, pads = terminal[key]
        gap, pace = score(key)
        return dict(frame=frame, x=pose.x16 / 16, gap=gap / 16, camera=camera, timer=timer,
                    raw_speed=pose.speed, projected_x=pace / 16, hopped=hopped,
                    branch=branch, parent=str(movie.relative_to(ROOT)), masks=list(pads))

    ranked = sorted(terminal, key=score, reverse=True)
    qualifying = [key for key in ranked if score(key)[0] >= 16 * TARGET and score(key)[1] >= PACE]
    best_changed, distinct = [], set()
    for key in ranked:
        frame, (pose, camera, _), hopped = key
        group = frame, camera, pose.x16, pose.speed, hopped
        if group in distinct:
            continue
        best_changed.append(describe(key))
        distinct.add(group)
        if len(best_changed) == 8:
            break
    return dict(advances=advances, peak=peak, terminal=len(terminal), qualifying=len(qualifying),
                best=best_changed)


def export(report):
    folder = OUT / "candidates"
    folder.mkdir(exist_ok=True)
    for index, rank in enumerate(report["recovery"]["best"]):
        _, lines, indices, _ = hold.h.read_movie(ROOT / rank["parent"])
        edits = [dict(frame=frame, length=1, buttons=hold.contact.fm2_pad(raw))
                 for frame, raw in enumerate(rank["masks"], rank["branch"] + 1)]
        assert len(edits) == rank["frame"] - rank["branch"]
        (folder / f"hold-{index:02}.fm2").write_bytes(
            hold.h.edited_movie(lines, indices, dict(edits=edits))
        )


def replay_evidence(report):
    tools = json.loads((ROOT / "toolchain.json").read_text())
    evidence = []
    for index in (0, 1):
        folder = OUT / f"fceux-minimal-{index:02}"
        movie = OUT / "candidates" / f"hold-{index:02}.fm2"
        receipt = json.loads((folder / "validation.json").read_text())
        trace = folder / "trace.csv"
        assert receipt["status"] == "complete" and receipt["trace_sha256"] == hold.digest(trace)
        assert receipt["hashes"]["movie"] == hold.digest(movie)
        assert receipt["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
        assert receipt["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
        rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in hold.rows(trace)}
        assert list(rows) == list(range(6915, 6983))
        selection = report["recovery"]["best"][index]
        assert inspect(rows)[0] == selection["branch"]
        assert side.check_rows(rows) == selection["frame"] - ROOT_LAST
        observations = []
        for frame in (6915, 6921, 6923, 6938, 6982):
            ram = rows[frame]
            camera = hold.camera(ram)
            pose = hold.contact.physics.extract(ram)
            observations.append(dict(frame=frame, x=pose.x16 / 16, camera=camera,
                                     integer_gap=pose.x16 // 16 - camera, y=ram[0xce],
                                     speed=pose.speed, side_timer=ram[0x785]))
        last_held = observations[-2]
        assert last_held["x"] == selection["x"] and last_held["camera"] == selection["camera"]
        evidence.append(dict(movie_sha256=receipt["hashes"]["movie"],
                             trace_sha256=receipt["trace_sha256"],
                             modeled_updates=selection["frame"] - selection["branch"],
                             observations=observations))
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "export", "report"))
    arguments = parser.parse_args()
    if arguments.stage in ("export", "report"):
        report = json.loads((OUT / "screen.json").read_text())
        if arguments.stage == "export":
            export(report)
        else:
            report["replays"] = replay_evidence(report)
            print(json.dumps(report, indent=2))
        return
    roots, evidence = collect()
    report = dict(roots=len(roots), validation=evidence)
    if arguments.stage == "screen":
        handoffs, report["upper"] = upper(roots)
        report["recovery"] = recover(handoffs, report["upper"]["advances"])
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "screen.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
