#!/usr/bin/env python3
"""Follow the relaxed roof release gate from exact shifted E278 preparations."""

import csv
from collections import Counter
import json


from envelope import (
    CAP, EDGE, OUT, ROOT, WALL, compose, corner, ground_choices, return_allowance, roof,
)


ARCHIVE = ROOT / "local/experiments/E278/native-001"
GROUND_LIMIT, FALL_LIMIT, SELECT = 8_000_000, 4_000_000, 128


def read_json(path):
    return json.loads(path.read_text())


def roots():
    receipt = read_json(ARCHIVE / "run.json")
    trace = ARCHIVE / "trace.csv"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["outputs_sha256"][trace.name] == roof.digest(trace)
    assert receipt["hashes_sha256"]["movie"] == roof.MOVIE_SHA
    starts = {}
    with trace.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if int(row["frame"]) != roof.CAP or row["episode_id"] == "baseline":
                continue
            ram = bytes.fromhex(row["ram_hex"])
            x, motion, state, y, vy, force, fraction, mask = corner.pose(ram)
            if x == 15073:
                continue
            assert 15073 - 9 <= x < 15073 and (state, y, vy, force, fraction, mask) == (0, 32, 0, 0, 248, 255)
            assert (ram[0x6D6], ram[0x723], ram[0x71A], ram[0x71C]) == (6, 1, 3, 2)
            starts.setdefault((x, motion), row["episode_id"])
    assert starts
    originals = {}
    for trial in starts.values():
        path = ARCHIVE / "candidates" / f"{trial}.fm2"
        assert roof.digest(path) == receipt["candidate_sha256"][path.name]
        originals[trial] = roof.digest(path)
    return starts, dict(trace_sha256=roof.digest(trace), manifest_sha256=roof.digest(ARCHIVE / "run.json"),
                        distinct_roots=len(starts), distinct_offsets=sorted({x - 15073 for x, _ in starts}),
                        source_movie_hashes=originals)


def reverse_groups(groups):
    """Retain only ground position/speed states able to reach a relaxed exit."""
    last = max(groups)
    parents = {result: set() for result in range(-CAP, CAP + 1)}
    for speed in range(-CAP, CAP + 1):
        for result in ground_choices(speed):
            parents[result].add(speed)
    backward = {last: set()}
    for frame in range(last, roof.CAP, -1):
        targets = backward[frame] | groups.get(frame, set())
        backward[frame - 1] = {(x - speed, previous) for x, speed in targets if x - speed < EDGE
                                for previous in parents[speed]}
    return backward


def ground(starts, groups):
    eligible = reverse_groups(groups)
    frontier = {state: (trial, b"") for state, trial in starts.items()
                if (state[0], state[1][0]) in eligible[roof.CAP]}
    releases = {}
    advances = 0
    layers = []
    for frame in range(roof.CAP + 1, max(groups) + 1):
        following = {}
        winners = 0
        for (x, motion), (trial, history) in frontier.items():
            for raw, args in roof.GROUND_CHOICES:
                if advances == GROUND_LIMIT:
                    return releases, dict(advances=advances, interrupted_on=frame, layers=layers)
                advances += 1
                moved = roof.advance(motion, args)
                at = x + moved[0]
                loose = at, moved[0]
                if at >= EDGE:
                    if loose in groups.get(frame, set()):
                        releases.setdefault((frame, at, moved), (trial, history + bytes((raw,))))
                        winners += 1
                elif loose in eligible[frame]:
                    following.setdefault((at, moved), (trial, history + bytes((raw,))))
        frontier = following
        layers.append(dict(frame=frame, ground_states=len(frontier), release_hits=winners))
    return releases, dict(advances=advances, interrupted_on=None, layers=layers)


def airborne(terrain, releases):
    hits, advances = [], 0
    attempted = Counter()
    best = None
    order = sorted(releases, key=lambda entry: (-entry[0], entry[1], entry[2][0], entry[2][1:]))
    compose.ARCHIVED_BOUND = roof.MOUTH
    for departure in order[:SELECT]:
        frame, x, motion = departure
        attempted[frame] += 1
        trial, prefix = releases[departure]
        active = {(x, motion, 2, 32, 0, 0, 248, 255): b""}
        for date in range(frame + 1, frame + 29):
            next_states = {}
            for current, history in active.items():
                for raw in range(4) if current[3] < 56 else (2,):
                    if advances == FALL_LIMIT:
                        return dict(advances=advances, attempted=sum(attempted.values()), attempted_dates=attempted,
                                    selected=min(len(order), SELECT),
                                    interrupted_on=date, qualifiers=hits, best=best)
                    advances += 1
                    after = corner.step(current, raw, terrain, 144)
                    if after is None or after[0] >= WALL:
                        continue
                    sequence = history + bytes((raw,))
                    if (after[2], after[3]) == (0, 128):
                        projected = after[0] + return_allowance(after[1][0], roof.DEADLINE - date)
                        observation = dict(projected_x16=projected, at_frame=date, x16=after[0],
                                           raw_speed=after[1][0], root=list(departure),
                                           trial=trial, ground=list(prefix), fall=list(sequence))
                        if best is None or projected < best["projected_x16"]:
                            best = observation
                        if projected <= roof.MOUTH:
                            hits.append(observation)
                    elif after[2] and compose.can_match(date, after):
                        next_states.setdefault(after, sequence)
            active = next_states
            if not active:
                break
    return dict(advances=advances, attempted=sum(attempted.values()), attempted_dates=attempted,
                selected=min(len(order), SELECT),
                interrupted_on=None, qualifiers=hits, best=best)


def main():
    data = read_json(OUT / "envelope.json")
    groups = {int(f): {tuple(root) for root in cohort["profiles"]["248"]["qualifiers"]}
              for f, cohort in data["cohorts"].items()}
    groups = {f: choices for f, choices in groups.items() if choices}
    if not groups:
        print(json.dumps(dict(needed=False), indent=2))
        return
    starts, proof = roots()
    releases, frontier = ground(starts, groups)
    _ignore, terrain, _, _ = compose.model_inputs()
    print(json.dumps(dict(needed=True, roots=proof, ground=frontier, releases=len(releases),
                          release_dates=Counter(sorted(frame for frame, *_ in releases)),
                          air=airborne(terrain, releases)), indent=2))


if __name__ == "__main__":
    main()
