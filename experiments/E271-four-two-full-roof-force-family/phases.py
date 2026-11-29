#!/usr/bin/env python3
"""Search independent roof turns from every measured 4-2 force phase."""

import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E271"
E132 = ROOT / "experiments/E132-four-two-earlier-roof-force"
ARCHIVE = LOCAL / "E132/phase-001"
sys.path.insert(0, str(ROOT / "experiments/E266-four-two-roof-release-composition"))
import compose  # noqa: E402


roof = compose.roof
corner = compose.corner
GROUND_LIMIT = 40_000_000
CORNER_LIMIT = 90_000_000
FRAME_ORDER = (7631, 7630, 7632, 7629, 7628, 7627, 7626)
VERTICAL = (32, 0, 0, 248)
PINNED_WORLD_EIGHT = (3, 1, 1, 3, 1, 8, 6)


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def roof_roots(expected_tiles):
    evidence = json.loads((E132 / "evidence.json").read_text())
    run_path, trace = ARCHIVE / "run.json", ARCHIVE / "trace.csv"
    run = json.loads(run_path.read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    assert roof.digest(run_path) == evidence["manifest_sha256"]
    assert roof.digest(trace) == evidence["outputs"]["trace.csv"] == run["outputs_sha256"]["trace.csv"]
    phases = {}
    archived = 0
    for row in rows(trace):
        name = row["episode_id"]
        if int(row["frame"]) != roof.CAP or name == "baseline":
            continue
        ram = bytes.fromhex(row["ram_hex"])
        area = tuple(ram[address] for address in (0x75F, 0x75C, 0x770, 0x772, 0x74E, 0x0E, 0x6D6))
        assert area == PINNED_WORLD_EIGHT
        x, motion, state, *vertical = roof.pose(ram)
        assert (x, motion[0], motion[2], state, tuple(vertical)) == (15073, 40, 40, 0, VERTICAL)
        assert tuple(ram[a] for a in (0x490, 0x70A, 0x723, 0x704)) == (255, 144, 1, 0)
        assert ram[0x71A] * 256 + ram[0x71C] == 770
        if (x, motion) not in phases:
            assert roof.terrain(ram) == expected_tiles
            movie = ARCHIVE / "candidates" / f"{name}.fm2"
            movie_hash = roof.digest(movie)
            assert movie_hash == run["candidate_sha256"][movie.name]
            phases[x, motion] = (name, movie_hash)
        archived += 1
    assert len(phases) == evidence["verified_force_timer_pairs"] == 76
    assert len({(motion[1], motion[-1]) for _, motion in phases}) == len(phases)
    return phases, dict(native_trace_sha256=roof.digest(trace), archived_rows=archived,
                        distinct_phases=len(phases), manifest_sha256=roof.digest(run_path))


def check_pinned_e132(tiles):
    folder = LOCAL / "E132/fceux-nearest-001"
    movie = E132 / "candidates/nearest-support.fm2"
    trace = folder / "trace.csv"
    check = json.loads((folder / "validation.json").read_text())
    evidence = json.loads((E132 / "evidence.json").read_text())
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert check["status"] == "complete" and check["hashes"]["movie"] == roof.digest(movie)
    assert check["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert check["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert check["trace_sha256"] == roof.digest(trace) == evidence["replay"]["trace_sha256"]
    samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    current = corner.pose(samples[roof.CAP])
    for frame in range(roof.CAP + 1, 7660):
        raw = samples[frame][0x6FC]
        if current[2] == 0:
            motion = roof.advance(current[1], roof.input_class(raw, True, True))
            x = current[0] + motion[0]
            current = (x, motion, 0 if x < roof.EDGE else 2, *current[3:])
        else:
            current = corner.step(current, raw & 3, tiles, compose.GRAVITY)
        assert current == corner.pose(samples[frame]), (frame, current)
    return dict(trace_sha256=check["trace_sha256"], compared_updates=7659 - roof.CAP)


def wall_bounds(tiles):
    geometry = compose.validate_late_geometry(tiles)
    first_wall = (992 - 13 - 1) * 16
    elapsed, earliest_wall = geometry["air_updates_to_pipe"], geometry["wall_updates"]
    result = {release: first_wall - 24 * (elapsed - earliest_wall)
              - 40 * (roof.DEADLINE - release - elapsed) for release in FRAME_ORDER}
    assert all(result[f] == v for f, v in geometry["wall_reset_projection_ticks"].items())
    return result


def collect_ground(phases):
    active = {state: bytes((index,)) for index, state in enumerate(phases)}
    cohorts, layers = defaultdict(list), []
    advances, interruption = 0, None
    for frame in range(roof.CAP + 1, roof.RELEASE_END + 1):
        following = {}
        releases = {}
        for (x, state), path in active.items():
            for raw, args in roof.GROUND_CHOICES:
                if advances == GROUND_LIMIT or len(following) == compose.MAX_STATES:
                    interruption = frame
                    break
                advances += 1
                after = roof.advance(state, args)
                moved = x + after[0]
                if moved >= roof.EDGE:
                    if moved <= roof.LAST_X:
                        releases.setdefault((moved, after), path + bytes((raw,)))
                    continue
                if moved + 40 * (roof.RELEASE_END - frame) >= roof.EDGE:
                    following.setdefault((moved, after), path + bytes((raw,)))
            if interruption is not None:
                break
        cohorts[frame] = [(x, motion, path) for (x, motion), path in releases.items()]
        layer = dict(frame=frame, grounded=len(following), releases=len(releases), advances=advances)
        layers.append(layer)
        print(json.dumps(layer), flush=True)
        if interruption is not None:
            break
        active = following
    return cohorts, dict(complete=interruption is None, interrupted_on=interruption,
                         advances=advances, layers=layers, releases=sum(map(len, cohorts.values())))


def score(phases, cohorts, tiles, wall):
    compose.ARCHIVED_BOUND = roof.MOUTH
    ranked = []
    remaining = CORNER_LIMIT
    records = list(phases.values())
    assert set(release for release, states in cohorts.items() if states) <= set(FRAME_ORDER)
    for release in FRAME_ORDER:
        roots = cohorts.get(release, ())
        if not roots or not remaining:
            continue
        use_tighter_cut = wall[release] > roof.MOUTH
        result = compose.search_cohort(release, roots, VERTICAL, tiles, remaining,
                                       compose.MAX_STATES, use_tighter_cut)
        remaining -= result["advances"]
        result["tight_brake_bound"] = use_tighter_cut
        for support in result["best"].values():
            index, *support["grounded_masks"] = support["grounded_masks"]
            support["source"], support["source_sha256"] = records[index]
        ranked.append(result)
        print(json.dumps(result), flush=True)
    return ranked


def export():
    report = json.loads((OUT / "cohorts.json").read_text())
    supports = [support for cohort in report["corner"] for support in cohort["best"].values()
                if support["deadline_ticks"] <= roof.MOUTH]
    for index, support in enumerate(sorted(supports, key=lambda r: r["deadline_ticks"]), 1):
        source = ARCHIVE / "candidates" / f"{support['source']}.fm2"
        assert roof.digest(source) == support["source_sha256"]
        lines = source.read_bytes().splitlines(keepends=True)
        movie_rows = [i for i, line in enumerate(lines) if line.startswith(b"|")]
        masks = support["grounded_masks"] + support["falling_masks"]
        assert len(masks) == support["frame"] - roof.CAP
        for frame, raw in enumerate(masks, roof.CAP + 1):
            row = movie_rows[frame - 1]
            fields = lines[row].split(b"|")
            assert fields[1] == b"0"
            fields[2] = roof.mask(raw).encode("ascii")
            lines[row] = b"|".join(fields)
        movie = OUT / f"support-{index:02d}.fm2"
        movie.write_bytes(b"".join(lines))
        print(f"{movie.name} {roof.digest(movie)}")
    return len(supports)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "export"))
    args = parser.parse_args()
    if args.stage == "export":
        print(f"{export()} qualifying supports")
        return
    _, tiles, control_hash, validation = compose.model_inputs()
    phases, archive = roof_roots(tiles)
    pinned = check_pinned_e132(tiles)
    wall = wall_bounds(tiles)
    checks = dict(control_trace_sha256=control_hash, corner_checks=validation, source=archive,
                  pinned_e132=pinned, wall_reset_ticks=wall, mouth_ticks=roof.MOUTH)
    print(json.dumps(checks), flush=True)
    if args.stage == "check":
        return
    OUT.mkdir(parents=True, exist_ok=True)
    cohorts, ground = collect_ground(phases)
    results = score(phases, cohorts, tiles, wall)
    completed = {r["release"] for r in results if not r["interruption"]}
    expected = {frame for frame, roots in cohorts.items() if roots}
    qualified = sum(support["deadline_ticks"] <= roof.MOUTH
                    for row in results for support in row["best"].values())
    output = dict(checks=checks, ground=ground, corner=results, completed=sorted(completed),
                  incomplete=sorted(expected - completed), complete=ground["complete"] and completed == expected,
                  corner_advances=sum(row["advances"] for row in results), qualifying_leaders=qualified)
    (OUT / "cohorts.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
