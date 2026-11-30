#!/usr/bin/env python3
"""Compare dry roof run-offs after a slower jump changed the retained force."""

import argparse
import csv
from functools import lru_cache
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E342-four-two-roof-release-envelope"))
import envelope

OUT = ROOT / "local/experiments/E348"
BUDGET, WIDTH = 28_000_000, 60_000
FORCES = (96, 112)
EARLIEST = 7626
RELEASES = tuple(range(EARLIEST, 7636))
roof = envelope.roof
OPEN = 7268
OPEN_X = 62 * 16 + 1
SLOW_JUMPS = {96: (30, 12), 112: (32, 10)}


class SearchLimit(Exception):
    pass


def dry_fall(gravity, fraction):
    y, speed, force = 32, 0, 0
    result = []
    while y < 128:
        carry, fraction = divmod(fraction + force, 256)
        y += speed + carry
        carry, force = divmod(force + gravity, 256)
        speed += carry
        if speed >= 4 and force >= 128:
            speed, force = 4, 0
        result.append(y)
    return tuple(result)


def signature(samples):
    return tuple(((y + 32) // 16, (y + 24) // 16, y // 16, y % 16 < 5, y >= 128) for y in samples)


def group_fractions(gravity):
    groups = {}
    for fraction in range(256):
        samples = dry_fall(gravity, fraction)
        key = signature(samples)
        if key not in groups:
            groups[key] = samples, []
        groups[key][1].append(fraction)
    return list(groups.values())


def setup():
    _, tiles, roof_x, _, checks = envelope.verified_setup()
    reference = group_fractions(144)
    assert len(reference) == checks["whole_roof_fraction_profiles"] == 2
    for initial in range(256):
        assert dry_fall(144, initial) == tuple(state[0] for state in envelope.force_profile(initial))
    assert checks["correction_updates"] == 6
    allowed = envelope.ground_limits(roof.CAP, roof_x)
    all_roots = {(envelope.EDGE + extra, speed)
                 for speed in range(1, envelope.CAP + 1) for extra in range(speed)}
    assert all(allowed[date] <= all_roots for date in RELEASES)
    terrain_path = ROOT / "local/experiments/E025/fresh-r000-001/columns.csv"
    assert roof.digest(terrain_path) == checks["terrain_sha256"]
    with terrain_path.open(newline="") as stream:
        canopy = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])[:2]
                  for row in csv.DictReader(stream) if row["visit"] == "10" and int(row["world_column"]) < 60}
    assert set(canopy) == set(range(60)) and all(set(tiles) <= {0, 0xC2} for tiles in canopy.values())
    enemies = (ROOT / "external/smb1-disassembly/src/levels/enemies.asm").read_text()
    assert enemies.split("E_GroundArea16:", 1)[1].splitlines()[1].strip() == ".db $ff"
    assert OPEN_X == int(envelope.return_bound.evidence()["opening_x"] * 16)
    return tiles, all_roots, allowed, checks


class Motion:
    def __init__(self, tiles, budget):
        self.checks = 0
        self.widest = 0
        self.budget = budget
        self.probe = lru_cache(maxsize=200_000)(lambda x, v, y: envelope.collision(x, v, y, tiles))

    def steps(self, at, old, y):
        low, high = max(-envelope.AIR_CAP, old - 2), min(envelope.CAP, old + 2)
        if self.checks + high - low + 1 > self.budget:
            raise SearchLimit("movement limit")
        self.checks += high - low + 1
        for raw in range(low, high + 1):
            yield from self.probe(at + raw, raw, y)

    def profile(self, roots, samples):
        layers = [roots]
        for y in samples:
            following = {(x, speed) for ox, ov in layers[-1]
                         for x, speed, contact in self.steps(ox, ov, y) if contact == "air"}
            self.widest = max(self.widest, len(following))
            if len(following) > WIDTH:
                raise SearchLimit("layer limit")
            layers.append(following)
        assert not layers[-1]
        future = {}
        for depth in range(len(samples) - 1, -1, -1):
            frame = EARLIEST + depth + 1
            still = roof.DEADLINE - frame
            assert still - (RELEASES[-1] - EARLIEST) >= 20
            current = {}
            for root in layers[depth]:
                best = [None, None]
                for x, speed, tag in self.steps(*root, samples[depth]):
                    if tag in ("roof", "wall"):
                        continue
                    if tag == "air":
                        options = future.get((x, speed))
                        if options is None:
                            continue
                    else:
                        item = x + envelope.return_allowance(speed, still), frame, x, speed
                        options = (item, None) if tag == "support" else (None, item)
                    for index, option in enumerate(options):
                        if option is not None and (best[index] is None or option < best[index]):
                            best[index] = option
                if any(option is not None for option in best):
                    current[root] = tuple(best)
            future = current
        self.probe.cache_clear()
        return future


def at_date(graph, roots, date):
    best = [None, None]
    qualified = []
    delay = date - EARLIEST
    for root in sorted(roots):
        candidates = graph.get(root, (None, None))
        survives = False
        for index, candidate in enumerate(candidates):
            if candidate is None:
                continue
            projected, frame, x, speed = candidate
            adjusted = projected + delay * envelope.CAP, frame + delay, x, speed, root
            survives = survives or adjusted[0] <= roof.MOUTH
            if best[index] is None or adjusted < best[index]:
                best[index] = adjusted
        if survives:
            qualified.append(root)
    labels = ("projected_x16", "contact_frame", "contact_x16", "contact_speed", "release")
    return dict(best_support=dict(zip(labels, best[0])) if best[0] is not None else None,
                best_bypass=dict(zip(labels, best[1])) if best[1] is not None else None,
                qualifiers=qualified)


def slow_jump_release_bound(gravity):
    rise, minimum = SLOW_JUMPS[gravity]
    assert minimum == 1 + (4 * 256 - rise + gravity - 1) // gravity
    slow_air = dict.fromkeys(range(-24, 25), 0)
    for _ in range(minimum):
        next_air = {}
        for speed, x in slow_air.items():
            for raw in range(max(-24, speed - 2), min(24, speed + 2) + 1):
                next_air[raw] = max(next_air.get(raw, -10_000), x + raw)
                correction = -16 if raw > 0 else 16
                next_air[0] = max(next_air.get(0, -10_000), x + raw + correction)
        slow_air = next_air
    ground = {}
    outgoing = {}
    for frame in range(OPEN + minimum, RELEASES[-1] + 1):
        still_ground = {}
        released = set()
        for speed, x in ground.items():
            for raw in envelope.ground_choices(speed):
                if frame in RELEASES and raw > 0:
                    released.update((previous + raw, raw)
                                    for previous in range(envelope.EDGE - raw, min(x, envelope.EDGE - 1) + 1))
                moved = min(envelope.EDGE - 1, x + raw)
                still_ground[raw] = max(still_ground.get(raw, -1), moved)
                if raw <= 0:
                    correction = min(envelope.EDGE - 1, x + 16)
                    still_ground[0] = max(still_ground.get(0, -1), correction)
        ideal_start = OPEN_X + envelope.CAP * (frame - minimum - OPEN)
        for speed, x in slow_air.items():
            # A slow jump may land on this update but cannot also release.
            arrived = min(envelope.EDGE - 1, ideal_start + x)
            still_ground[speed] = max(still_ground.get(speed, -1), arrived)
        ground = still_ground
        if frame in RELEASES:
            outgoing[frame] = released
    return outgoing


def screen(budget, completed):
    tiles, roots, allowed, controls = setup()
    mover = Motion(tiles, budget)
    reports = []
    total_profiles = sum(len(group_fractions(g)) for g in FORCES)
    interrupted = None
    for gravity in FORCES:
        with_jump = slow_jump_release_bound(gravity)
        for samples, fractions in group_fractions(gravity):
            if (gravity, fractions[0]) in completed:
                continue
            before = mover.checks
            try:
                graph = mover.profile(roots, samples)
            except SearchLimit as error:
                interrupted = dict(gravity=gravity, first_fraction=fractions[0], reason=str(error))
                break
            optimistic = at_date(graph, roots, EARLIEST)
            actual_dates = {frame: at_date(graph, allowed[frame], frame) for frame in RELEASES}
            charged = {frame: at_date(graph, with_jump[frame] & allowed[frame], frame) for frame in RELEASES}
            reports.append(dict(gravity=gravity, fractions=fractions, fall_updates=len(samples),
                                advances=mover.checks - before, earliest_all_pairs=optimistic,
                                ground_position_bounds=actual_dates, slow_jump_bounds=charged))
        if interrupted:
            break
    assert controls["wall_projection"] == 814.25 and int(controls["wall_projection"] * 16) > roof.MOUTH
    return dict(controls=controls, earliest_granted_date=EARLIEST, departure_pairs=len(roots),
                distinct_profiles=total_profiles, completed_profiles=len(reports),
                maximum_layer=mover.widest, advances=mover.checks,
                interrupted=interrupted, reports=reports)


def compact():
    initial = json.loads((OUT / "screen.json").read_text())
    remainder = json.loads((OUT / "remaining.json").read_text())
    assert initial["controls"] == remainder["controls"] == setup()[-1]
    _, geometric, allowed, _ = setup()
    assert all(allowed[frame] == geometric for frame in (7633, 7634, 7635))
    assert remainder["interrupted"] is None
    profiles = initial["reports"] + remainder["reports"]
    classes = {}
    for gravity in FORCES:
        reports = [report for report in profiles if report["gravity"] == gravity]
        assert sorted(fraction for report in reports for fraction in report["fractions"]) == list(range(256))
        minimum = SLOW_JUMPS[gravity][1]
        charged = slow_jump_release_bound(gravity)
        by_frame = {frame: dict(granted_pairs=len(allowed[frame]),
                                pairs_after_slow_jump=len(charged[frame] & allowed[frame]),
                                min_raw_after_slow_jump=min((raw for _, raw in charged[frame]), default=None),
                                relaxed_qualifiers=0, compatible_qualifiers=0)
                    for frame in RELEASES}
        compact_profiles = []
        for profile in reports:
            best = {"best_support": None, "best_bypass": None}
            for frame, data in profile["ground_position_bounds"].items():
                frame = int(frame)
                candidates = set(map(tuple, data["qualifiers"]))
                by_frame[frame]["relaxed_qualifiers"] += len(candidates)
                by_frame[frame]["compatible_qualifiers"] += len(candidates & charged[frame])
                if frame >= 7633:
                    assert not candidates
                for kind in best:
                    entry = data[kind]
                    if entry is not None and (best[kind] is None or entry["projected_x16"] < best[kind]["projected_x16"]):
                        best[kind] = dict(release_frame=frame, **entry)
            compact_profiles.append(dict(fractions=profile["fractions"], fall_updates=profile["fall_updates"],
                                         advances=profile["advances"], **best))
        classes[gravity] = dict(min_slow_jump_updates=minimum,
                               departure_dates=by_frame, profiles=compact_profiles)
    return dict(controls=initial["controls"], maximum_layer=max(initial["maximum_layer"], remainder["maximum_layer"]),
                advances=sum(report["advances"] for report in profiles),
                complete_profiles=len(profiles), initial_interruption=initial["interrupted"],
                late_all_edge_pairs=7633, classes=classes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budget", type=int, default=BUDGET)
    parser.add_argument("--remaining", type=Path)
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    assert 0 < args.budget <= BUDGET
    if args.report:
        print(json.dumps(compact(), indent=2))
        return
    completed = set()
    if args.remaining:
        prior = json.loads(args.remaining.read_text())
        completed = {(report["gravity"], report["fractions"][0]) for report in prior["reports"]}
    print(json.dumps(screen(args.budget, completed), indent=2))


if __name__ == "__main__":
    main()
