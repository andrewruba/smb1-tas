#!/usr/bin/env python3
"""Match archived Super Mario Bros. roof supports to an earlier World 8 return."""

import argparse
from collections import Counter, defaultdict
import csv
import importlib.util
import json
from pathlib import Path
import sys
from time import monotonic


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"


def load_module(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


first = load_module("first_roof_support", "experiments/E371-four-two-first-roof-support-steering/first.py")
zero = load_module("zero_roof_support", "experiments/E364-four-two-earlier-zero-fraction-steering/zero.py")
turn, jump, digest = first.turn, first.jump, first.roof.digest
FIRST, LAST = 7546, 7620
CAP, FAR_EDGE = jump.CAP, jump.EDGE
MAX_MOVES, MAX_WIDTH, MAX_SECONDS = 65_000_000, 500_000, 120
ARCHIVES = (
    ("E122", ("fceux-retimed-roof-001",)),
    ("E123", ("fceux-earlier-high-floor-001", "terrain-001")),
    ("E146", ("fceux-short-001", "opening-001")),
    ("E162", ("fceux-contact-001", "fceux-drop-001", "fceux-phase-001", "scout-001", "turn-001", "wide-001")),
    ("E197", ("fceux-prelock-pipe-support-001", "scout-001")),
    ("E310", ("fceux-near-lip-001", "fceux-pilot-001", "fceux-support-001", "follow-001", "pilot-001")),
)


def authenticate(folder, toolchain):
    pinned = (folder / "validation.json").is_file()
    receipt = json.loads((folder / ("validation.json" if pinned else "run.json")).read_text())
    assert receipt["status"] == "complete"
    if pinned:
        hashes = receipt["hashes"]
        assert hashes["emulator"] == toolchain["fceux"]["binary_sha256"]
        command = receipt["command"]
        movie = Path(command[command.index("--playmov") + 1])
        trace_sha = receipt["trace_sha256"]
    else:
        assert receipt["counters"]["control_replays"] == 1
        hashes = receipt["hashes_sha256"]
        movie = Path(receipt["movie"])
        trace_sha = receipt["outputs_sha256"]["trace.csv"]
    assert hashes["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert digest(folder / "trace.csv") == trace_sha and digest(movie) == hashes["movie"]
    return dict(trace_sha256=trace_sha, source_movie=str(movie.relative_to(ROOT)), source_sha256=hashes["movie"],
                pinned=pinned), receipt.get("candidate_sha256", {})


def read_origins():
    files = [(f"{family}/{label}", LOCAL / family / label) for family, labels in ARCHIVES for label in labels]
    size = sum((folder / "trace.csv").stat().st_size for _, folder in files)
    assert len(files) <= 18 and size <= 55 * 1024 * 1024
    signature = jump.envelope.falls.signature
    profiles = {signature(fraction): fraction for fraction in (0, 248)}
    classes = {fraction: profiles[signature(fraction)] for fraction in range(256)}
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    counts, fraction_counts, origins, receipts = Counter(), Counter(), defaultdict(dict), {}
    for name, folder in files:
        proof, candidates = authenticate(folder, toolchain)
        pinned = proof["pinned"]
        stats = Counter()
        with (folder / "trace.csv").open(newline="") as stream:
            for row in csv.DictReader(stream):
                stats["read"] += 1
                assert counts["read"] + stats["read"] <= 80_000
                date = int(row["frame"])
                if not FIRST <= date <= LAST:
                    continue
                stats["selected"] += 1
                ram = bytes.fromhex(row["ram_hex"])
                assert len(ram) == 2048
                intended = tuple(ram[i] for i in (0x75F, 0x75C, 0x770, 0x772, 0x74E, 0x750, 0x751, 0x0E, 0xB5))
                if intended != (3, 1, 1, 3, 1, 47, 0, 8, 1):
                    stats["outside_playable_room"] += 1
                    continue
                x, motion, player_state, y, vy, y_force, fraction, sides = turn.corner.pose(ram)
                if player_state or y != 32 or not first.WEST_SUPPORT <= x < FAR_EDGE:
                    stats["other_pose"] += 1
                    continue
                if (vy or y_force or sides != 255 or ram[0x70A] != 144 or ram[0x754] != 1
                        or any(ram[i] for i in (0x704, 0x716, 0x70E, 0x747, 0x785))):
                    stats["unsupported_motion"] += 1
                    continue
                assert motion[1] % 4 == 0
                stats["accepted"] += 1
                assert counts["accepted"] + stats["accepted"] <= 15_000
                fraction_counts[fraction] += 1
                episode = row.get("episode_id", "baseline")
                if episode == "baseline":
                    movie, sha = proof["source_movie"], proof["source_sha256"]
                else:
                    filename = f"{episode}.fm2"
                    movie = str((folder / "candidates" / filename).relative_to(ROOT))
                    sha = candidates.get(filename)
                camera = ram[0x71A] * 256 + ram[0x71C]
                locked = ram[0x723] == 1 and ram[0x6D6] == 6 and camera == 770
                candidate = dict(archive=name, movie=movie, movie_sha256=sha, episode=episode,
                                 pinned=pinned, fraction=fraction, camera=camera, locked=locked)
                origin = origins[classes[fraction], date]
                existing = origin.get((x, motion))
                if existing is None or (pinned and not existing["pinned"]) or (sha and not existing["movie_sha256"]):
                    origin[x, motion] = candidate
        receipts[name] = dict(proof, counts=stats)
        counts.update(stats)
    return origins, dict(archive_bytes=size, archive_counts=counts, observed_fractions=fraction_counts, archives=receipts)


def bit_masks(goals, pace):
    pairs = {date: {(x, motion[0]) for x, motion in nodes} for date, nodes in goals.items()}
    reachable = {}
    for date, nodes in turn.reverse(pairs, start=FIRST).items():
        mask = defaultdict(int)
        for x, speed in nodes:
            if first.WEST_SUPPORT <= x <= pace(date):
                mask[speed] |= 1 << (pace(date) - x)
        reachable[date] = mask
    release = {}
    for date, nodes in goals.items():
        mask = defaultdict(int)
        for x, motion in nodes:
            if x <= pace(date):
                mask[motion[:6]] |= 1 << (pace(date) - x)
        release[date] = mask
    return reachable, release


def trace_start(seed, layers, date, motion, loss, pace):
    pad = []
    while True:
        x = pace(date) - loss
        start = seed.get(date, {}).get((x, motion))
        if start is not None:
            return dict(start, frame=date, x=x / 16, motion=motion, ground=pad[::-1])
        loss -= CAP - motion[0]
        bit = 1 << loss
        previous = next(((prior, mask) for prior, bits in layers[date - 1].items() if bits & bit
                         for candidate, mask in turn.ground_moves(prior) if candidate == motion), None)
        assert previous is not None, (date, motion, loss)
        motion, mask = previous
        pad.append(mask)
        date -= 1


def search(phase, goals, origins, benchmark):
    seed = {date: states for (kind, date), states in origins.items() if kind == phase}
    offsets = sorted({x - (benchmark + (date - FIRST) * CAP) for date, states in seed.items() for x, _ in states})
    ahead = max(offsets, default=0)
    baseline = benchmark + max(0, ahead)

    def pace(date):
        return baseline + (date - FIRST) * CAP

    valid, release = bit_masks(goals, pace)
    layers, matches, counts = {}, {}, Counter()
    problem, active = None, {}
    admitted_dates = set()
    end = monotonic() + MAX_SECONDS
    for date in range(FIRST, max(goals) + 1):
        following = defaultdict(int)
        for motion, locations in active.items():
            for after, _ in turn.ground_moves(motion):
                counts["phase_advances"] += 1
                counts["advances"] += locations.bit_count()
                if counts["advances"] > MAX_MOVES or (counts["phase_advances"] % 4096 == 0 and monotonic() >= end):
                    problem = dict(date=date, limit="movement" if counts["advances"] > MAX_MOVES else "time")
                    break
                moved = locations << (CAP - after[0])
                ordinary = moved & valid[date].get(after[0], 0)
                if ordinary:
                    following[after] |= ordinary
                winners = moved & release.get(date, {}).get(after[:6], 0)
                while winners:
                    bit = winners & -winners
                    loss = bit.bit_length() - 1
                    matches[date, after, loss] = goals[date][pace(date) - loss, (*after[:6], 0)]
                    winners ^= bit
            if problem:
                break
        if problem:
            break
        for x, motion in seed.get(date, {}):
            counts["distinct_origins"] += 1
            bit = 1 << (pace(date) - x)
            if not valid[date].get(motion[0], 0) & bit:
                continue
            counts["admitted_origins"] += 1
            admitted_dates.add(date)
            if not following[motion] & bit:
                counts["added_origins"] += 1
            following[motion] |= bit
        width = sum(bits.bit_count() for bits in following.values())
        counts["widest"] = max(counts["widest"], width)
        if width > MAX_WIDTH:
            problem = dict(date=date, limit="width")
            break
        layers[date] = active = following
        if date in (7558, 7596, 7620, *goals):
            print(f"Fraction {phase}, frame {date}: {width:,} states, {counts['advances']:,} moves", file=sys.stderr, flush=True)
    selections = []
    for (date, motion, loss), ((score, support_date, support), air) in sorted(matches.items(), key=lambda row: row[1][0])[:8]:
        start = trace_start(seed, layers, date, motion, loss, pace)
        assert digest(ROOT / start["movie"]) == start["movie_sha256"]
        selections.append(dict(start=start, release=date, release_x=(pace(date) - loss) / 16,
                               release_motion=motion, support_date=support_date, support=support,
                               fall=list(air), projection=score / 16))
    counts["matches"] = len(matches)
    earliest = [dict(root, x=x / 16, motion=motion) for (x, motion), root in seed[min(seed)].items()] if seed else []
    return dict(counts=counts, offsets_from_running_ceiling=[delta / 16 for delta in offsets],
                earliest_archived_supports=earliest, first_admitted=min(admitted_dates, default=None),
                last_admitted=max(admitted_dates, default=None), last_complete=max(layers, default=None),
                interrupted=problem, selected=selections)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    option = parser.add_mutually_exclusive_group(required=True)
    option.add_argument("--phase", choices=("0", "248"))
    option.add_argument("--report", action="store_true")
    args = parser.parse_args()
    if args.report:
        reports = {}
        for phase in (0, 248):
            path = LOCAL / "E397" / f"phase-{phase}.json"
            reports[phase] = json.loads(path.read_text()) | {"report_sha256": digest(path)}
        shared = {}
        for key in ("controls", "benchmark", "archives"):
            shared[key] = reports[0].pop(key)
            assert shared[key] == reports[248].pop(key)
        print(json.dumps(shared | {"phases": reports}, indent=2))
        return

    phase = int(args.phase)
    parent, tiles, controls = first.prelock.controls()
    assert parent.x == 852 * 16 + 1
    benchmark, benchmark_receipt = first.support()
    origins, receipts = read_origins()
    targets, fall_receipt = zero.backwards(tiles) if phase == 0 else first.phases.grounded.backward_falls(tiles)
    result = search(phase, targets, origins, benchmark.x)
    print(json.dumps(dict(controls=controls, benchmark=benchmark_receipt, phase=phase, fall_receipt=fall_receipt,
                          archives=receipts, result=result), indent=2))


if __name__ == "__main__":
    main()
