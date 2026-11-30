#!/usr/bin/env python3
"""Compare exact turns from the pinned 4-2 warp lock in both dry fall phases."""

import argparse
from collections import defaultdict
import csv
from functools import cache
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E162 = ROOT / "experiments/E162-four-two-roof-landing-phase"
E162_LOCAL = ROOT / "local/experiments/E162"
E132_LOCAL = ROOT / "local/experiments/E132/phase-001"
OUT = ROOT / "local/experiments/E345"
sys.path.insert(0, str(ROOT / "experiments/E342-four-two-roof-release-envelope"))
import envelope

corner, compose, roof = envelope.corner, envelope.compose, envelope.roof
LOCK, LIFT, LANDED = 7596, 7542, 7558
GROUND_LIMIT, GROUND_WIDTH = 20_000_000, 130_000
AIR_LIMIT, AIR_WIDTH = 21_000_000, 200_000
ENVELOPE_LIMIT, ENVELOPE_WIDTH = 36_000_000, 250_000
REVERSE_LIMIT, MATCH_LIMIT, MATCH_WIDTH = 18_000_000, 25_000_000, 220_000
PHASES = (0, 248)
RELEASE_ORDER = (7630, 7631, 7629, 7628, 7627, 7632)
GROUND = {roof.input_class(lr | down | up | b, True, True): lr | down | up | b
          for lr, down, up, b in reversed(tuple(product(range(4), (0, 4), (0, 8), (0, 64))))}
ZERO_MOVIE = E162 / "candidates/zero-fraction-roof.fm2"


def pinned(label, movie):
    folder = E162_LOCAL / label
    report = json.loads((folder / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    path = folder / "trace.csv"
    assert report["status"] == "complete" and report["trace_sha256"] == roof.digest(path)
    assert report["hashes"]["movie"] == roof.digest(movie)
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    with path.open(newline="") as stream:
        rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    return rows, report["trace_sha256"]


def check_ground(before, after):
    x, motion, player_state, *vertical, bits = corner.pose(before)
    assert player_state == 0 and bits == 255
    advanced = roof.advance(motion, roof.input_class(after[0x6FC], True, True))
    moved = x + advanced[0]
    assert corner.pose(after) == (moved, advanced, 2 if moved >= roof.EDGE else 0, *vertical, 255)


def setup():
    stock, _, roof_x, stock_release, checks = envelope.verified_setup()
    stock_tiles = roof.terrain(stock[roof.CAP])
    zero, trace_sha = pinned("fceux-phase-001", ZERO_MOVIE)
    for frame in range(LIFT + 1, LANDED + 1):
        previous, current = zero[frame - 1], zero[frame]
        h = roof.ram_state(previous)
        assert h[0] == 40 and h[2:5] == (40, 1, 1) and previous[0x1D] == 1
        assert current[0x6FC] == 65 and current[0x490] == 255
        assert roof.position(current) == roof.position(previous) + 40
        advanced = corner.lateral(h, 1, 255)
        assert advanced == roof.ram_state(current)
        assert (advanced[1] - h[1]) % 256 == 228
    assert corner.pose(zero[LANDED])[2:] == (0, 32, 0, 0, 0, 255)
    for frame in range(LANDED + 1, roof.CAP + 1):
        check_ground(zero[frame - 1], zero[frame])
    fall_checks = {}
    for label, movie in (("fceux-drop-001", "clear-drop.fm2"),
                         ("fceux-contact-001", "corner-contact.fm2")):
        rows, sha = pinned(label, E162 / "candidates" / movie)
        ground_checks = movement_checks = 0
        for frame in range(roof.CAP + 1, max(rows) + 1):
            before, after = rows[frame - 1], rows[frame]
            if before[0x1D] == 0 and before[0xCE] == 128:
                break
            if not before[0x1D]:
                check_ground(before, after)
                ground_checks += 1
            else:
                predicted = corner.step(corner.pose(before), after[0x6FC] & 3, stock_tiles, 144)
                assert predicted == corner.pose(after), frame
                movement_checks += 1
        fall_checks[movie] = dict(trace_sha256=sha, ground_updates=ground_checks, air_updates=movement_checks)
    assert roof.terrain(zero[roof.CAP]) == stock_tiles
    for fraction, parent in ((0, zero), (248, stock)):
        lock = parent[LOCK]
        assert (roof.position(lock), lock[0x57], lock[0x416], lock[0x70A]) == (882 * 16 + 1, 40, fraction, 144)
        assert (lock[0x723], lock[0x6D6], lock[0x071A], lock[0x071C], lock[0x490]) == (1, 6, 3, 2, 255)
    evidence = dict(checks, zero_trace_sha256=trace_sha, zero_fall_checks=fall_checks,
                    zero_cap_updates=roof.CAP - LIFT)
    return stock_tiles, stock, zero, stock_release, evidence


def load_gates():
    path = envelope.OUT / "envelope.json"
    report = json.loads(path.read_text())
    tracked = json.loads((envelope.HERE / "evidence.json").read_text())
    # Corresponding cohorts and control hashes are also retained in the
    # archived envelope receipt. The local report retains each exact gate.
    assert tracked["relaxed_report_sha256"] == roof.digest(path)
    assert report["advances"] == 6_113_892 and report["qualifiers"] == 386
    assert report["checks"]["stock_geometry_updates"] == 28
    gates = {}
    for phase in PHASES:
        groups = {int(f): {tuple(root) for root in cohort["ground_from_lock"][str(phase)]["qualifiers"]}
                  for f, cohort in report["cohorts"].items()}
        gates[phase] = {f: roots for f, roots in groups.items() if roots}
        assert set(gates[phase]) <= set(RELEASE_ORDER)
    return gates, roof.digest(path), roof.digest(envelope.HERE / "evidence.json")


def cap_roots(stock, zero, phase):
    if phase == 248:
        x, h = roof.pose(stock[LOCK])[:2]
        return {(x, h): (0, b"")}
    x, exact = roof.pose(zero[LOCK])[:2]
    landing = roof.ram_state(zero[LANDED])
    starts = {(landing[0], (landing[1] + 28 * coast) % 256, *landing[2:]): (coast, b"")
              for coast in range(16)}
    for _ in range(LANDED + 1, LOCK + 1):
        following = {}
        for h, (coast, history) in starts.items():
            for raw in (64, 65):
                advanced = roof.advance(h, roof.input_class(raw, True, True))
                if advanced[0] == 40:
                    following.setdefault(advanced, (coast, history + bytes((raw,))))
        starts = following
    assert exact in starts
    controls = {(x, h): witness for h, witness in starts.items()}
    controls[x, exact] = 0, bytes((65,)) * (LOCK - LANDED)
    return controls


def reverse(groups, start=LOCK):
    parents = {raw: set() for raw in range(-40, 41)}
    for raw in parents:
        for advanced in envelope.ground_choices(raw):
            parents[advanced].add(raw)
    layers = {max(groups): set()}
    for frame in range(max(groups), start, -1):
        targets = layers[frame] | groups.get(frame, set())
        layers[frame - 1] = {(x - raw, prev) for x, raw in targets if x - raw < roof.EDGE
                             for prev in parents[raw]}
    return layers


@cache
def ground_moves(key):
    distinct = {}
    for arguments, raw in GROUND.items():
        distinct.setdefault(roof.advance(key, arguments), raw)
    return tuple(distinct.items())


def release_states(initial, groups, start=LOCK, limits=(GROUND_LIMIT, GROUND_WIDTH), exact=None):
    cap, width = limits
    layers = reverse(groups, start)
    forces = defaultdict(set)
    if exact is not None:
        for date, targets in exact.items():
            for x, (raw, force, _, face, _, running, _) in targets:
                forces[date, x, raw, face, running].add(force)
    frontier = {(x, h): witness for (x, h), witness in initial.items() if (x, h[0]) in layers[start]}
    if not frontier:
        return {}, dict(setups=len(initial), admitted=0, layers=[], advances=0, interrupted=None)
    admits = len(frontier)
    releases, layers_report, advances = {}, [], 0
    nearest = None
    for frame in range(start + 1, max(groups) + 1):
        following = {}
        release_set, continue_set = groups.get(frame, set()), layers[frame]
        edge_case = set()
        for (x, motion), (prep, history) in frontier.items():
            for advanced, raw in ground_moves(motion):
                if advances >= cap or len(following) >= width:
                    return releases, dict(setups=len(initial), admitted=admits, layers=layers_report,
                                          advances=advances, interrupted=frame, nearest=nearest)
                advances += 1
                moved = x + advanced[0]
                if (moved, advanced[0]) in release_set:
                    key = frame, moved, advanced
                    match = exact is None or (moved, (*advanced[:6], 0)) in exact[frame]
                    if not match:
                        residues = forces[frame, moved, advanced[0], advanced[3], advanced[5]]
                        candidate = min((abs(force - advanced[1]) for force in residues), default=256)
                        if nearest is None or candidate < nearest["force_delta"]:
                            nearest = dict(frame=frame, release_x=moved / 16, release_motion=advanced,
                                           force_delta=candidate, coast=prep[0], prep=list(prep[1]),
                                           ground=list(history + bytes((raw,))),
                                           measured_trial=prep[2] if len(prep) > 2 else None)
                    if match and key not in releases:
                        releases[key] = prep, history + bytes((raw,))
                        edge_case.add(key)
                elif (moved, advanced[0]) in continue_set and (moved, advanced) not in following:
                    following[moved, advanced] = prep, history + bytes((raw,))
        frontier = following
        layers_report.append(dict(frame=frame, live=len(frontier), released=len(edge_case)))
        if not frontier:
            break
    return releases, dict(setups=len(initial), admitted=admits, layers=layers_report,
                          advances=advances, interrupted=None, nearest=nearest)


@cache
def optimistic_return(frame, speed):
    return roof.optimistic_x(frame, 0, speed)


def viable(frame, state, mouth=roof.MOUTH):
    x, forward, _, y, speed, force, remainder, _ = state
    elapsed = compose.until_pipe(y, speed, force, remainder)
    if x >= roof.EDGE and forward[0] > 0 and (forward[0] + 1) // 2 <= elapsed:
        # Before reversal across the open drop shaft, only the independently
        # excluded east wall can reset positive movement. Count unavoidable
        # east steps, then grant a pixel of westward correction for free.
        delta = compose.late_release_displacement(frame, forward[0], elapsed)
    else:
        delta = compose.relaxed_displacement(frame, forward[0], elapsed)
    return x + delta <= mouth


def fall_step(state, direction, tiles):
    if state[0] + corner.lateral(state[1], direction, state[-1])[0] >= envelope.WALL:
        return None
    return corner.step(state, direction, tiles, 144)


def air_phase(releases, phase, tiles, budget=AIR_LIMIT, width=AIR_WIDTH, chronological=False,
              projection_limit=roof.MOUTH):
    scores = {}
    total = 0
    dates = sorted(RELEASE_ORDER) if chronological else RELEASE_ORDER
    for release in dates:
        starts = {(x, h, 2, 32, 0, 0, phase, 255): (prep, history, b"")
                  for (when, x, h), (prep, history) in releases.items() if when == release}
        if not starts:
            continue
        layers, winners = [], {}
        initial = len(starts)
        active = {state: (*path, state[:2]) for state, path in starts.items()
                  if viable(release, state, projection_limit)}
        admits = len(active)
        support_count = 0
        best = None
        interrupt = None
        from_total = total
        elapsed = compose.until_pipe(32, 0, 0, phase)
        for frame in range(release + 1, release + elapsed + 1):
            following = {}
            for state, (prep, ground, path, origin) in active.items():
                for direction in range(4):
                    if total == budget or len(following) >= width:
                        interrupt = frame
                        break
                    total += 1
                    after = fall_step(state, direction, tiles)
                    if after is None:
                        continue
                    x, motion, person, y, *_ = after
                    if y >= 128:
                        kind = "support" if not person and y == 128 else "bypass"
                        support_count += 1
                        projection = x + optimistic_return(frame, motion[0])
                        score = (projection, frame, x, motion)
                        witness = dict(frame=frame, x=x / 16, speed=motion[0], projection=projection / 16,
                                       ground=list(ground), air=list(path + bytes((direction,))),
                                       coast=prep[0], prep=list(prep[1]), release=release, phase=phase,
                                       kind=kind, release_x=origin[0] / 16, release_motion=origin[1],
                                       measured_trial=prep[2] if len(prep) > 2 else None)
                        if best is None or score < best[0]:
                            best = score, witness
                        if projection <= roof.MOUTH:
                            winners.setdefault(score, witness)
                    elif person and viable(frame, after, projection_limit) and after not in following:
                        following[after] = prep, ground, path + bytes((direction,)), origin
                if interrupt:
                    break
            layers.append(len(following))
            if interrupt or not following:
                break
            active = following
        scores[release] = dict(releases=initial, admitted=admits, supports=support_count,
                               advances=total - from_total, widest=max(layers, default=0),
                               interrupted=interrupt, best=best[1] if best else None,
                               qualifiers=len(winners), winners=[winners[k] for k in sorted(winners)[:8]])
        print(f"{phase=} {release=} roots={initial} admitted={admits} advances={total - from_total} "
              f"qualifiers={len(winners)}", file=sys.stderr, flush=True)
        if total >= budget:
            break
    return dict(advances=total, dates=scores)


def screen():
    tiles, stock, zero, stock_release, controls = setup()
    gates, gate_sha, envelope_sha = load_gates()
    assert (stock_release[0], stock_release[1][0]) in gates[248][7631]
    phases = {}
    for phase in PHASES:
        initial = {k: (prep, b"") for k, prep in cap_roots(stock, zero, phase).items()}
        releases, ground = release_states(initial, gates[phase])
        print(f"{phase=} ground advances={ground['advances']} released={len(releases)}",
              file=sys.stderr, flush=True)
        air = air_phase(releases, phase, tiles)
        phases[phase] = dict(ground=ground, releases=len(releases), air=air)
    return dict(controls=controls, gate_sha256=gate_sha, envelope_receipt_sha256=envelope_sha,
                phases=phases)


def force_envelope():
    tiles, stock, zero, _, controls = setup()
    gates, gate_sha, envelope_sha = load_gates()
    assert all(roof.ram_state(parent[LOCK])[1] % 4 == 0 for parent in (stock, zero))
    phases = {}
    for phase in PHASES:
        grants = {
            (date, x, (raw, force, raw, face, 1, running, 0)): ((0, b""), b"")
            for date, positions in gates[phase].items()
            for x, raw in sorted(positions)
            for force, face, running in product(range(0, 256, 4), (1, 2, 3), (True, False))
        }
        air = air_phase(grants, phase, tiles, ENVELOPE_LIMIT, ENVELOPE_WIDTH, chronological=True)
        phases[phase] = dict(granted=len(grants), air=air)
    return dict(controls=controls, gate_sha256=gate_sha, envelope_receipt_sha256=envelope_sha,
                phases=phases)


def reverse_falls(tiles, date, phase, pairs):
    starts = {(x, (raw, force, raw, face, 1, running, 0), 2, 32, 0, 0, phase, 255)
              for x, raw in sorted(pairs)
              for force, face, running in product(range(0, 256, 4), (1, 2, 3), (True, False))}
    layers = [{state for state in starts if viable(date, state)}]
    horizon = compose.until_pipe(32, 0, 0, phase)
    advances = 0
    for frame in range(date + 1, date + horizon):
        following = set()
        for state in layers[-1]:
            for direction in range(4):
                if advances >= REVERSE_LIMIT or len(following) >= ENVELOPE_WIDTH:
                    raise RuntimeError(f"Forward fall limit at {phase=}, {date=}, {frame=}, {advances=}")
                advances += 1
                moved = fall_step(state, direction, tiles)
                if moved is not None and moved[2] and moved[3] < 128 and viable(frame, moved):
                    following.add(moved)
        layers.append(following)
    forward_advances = advances
    winning = {}
    reverse_counts = []
    for index in range(len(layers) - 1, -1, -1):
        earlier = {}
        frame = date + index + 1
        for state in layers[index]:
            for direction in range(4):
                if advances >= REVERSE_LIMIT:
                    raise RuntimeError(f"Backward fall limit at {phase=}, {date=}, {frame=}, {advances=}")
                advances += 1
                moved = fall_step(state, direction, tiles)
                if moved is None:
                    continue
                if moved[3] >= 128:
                    projected = moved[0] + optimistic_return(frame, moved[1][0])
                    option = projected, frame, moved
                    if projected > roof.MOUTH:
                        continue
                    path = bytes((direction,))
                elif moved in winning:
                    option, continuation = winning[moved]
                    path = bytes((direction,)) + continuation
                else:
                    continue
                choice = option, path
                if state not in earlier or choice < earlier[state]:
                    earlier[state] = choice
        winning = earlier
        reverse_counts.append(len(winning))
    exact = {state[:2]: value for state, value in winning.items()}
    evidence = dict(granted=len(starts), forward_advances=forward_advances, backward_advances=advances - forward_advances,
                    peak=max(map(len, layers)), reverse_counts=reverse_counts[::-1], qualifying=len(exact),
                    release_position_speed_pairs=sorted({(x / 16, h[0]) for x, h in exact}),
                    facing=sorted({h[3] for _, h in exact}), running=sorted({h[5] for _, h in exact}))
    return exact, evidence


def cap_until(initial, frame):
    frontier = {k: (prep, b"") for k, prep in initial.items()}
    for _ in range(LOCK + 1, frame + 1):
        following = {}
        for (x, motion), (prep, history) in frontier.items():
            for raw in (64, 65):
                advanced = roof.advance(motion, roof.input_class(raw, True, True))
                if advanced[0] == 40:
                    following.setdefault((x + 40, advanced), (prep, history + bytes((raw,))))
        frontier = following
    return frontier


def stop_match():
    tiles, stock, zero, _, controls = setup()
    gates, gate_sha, receipt_sha = load_gates()
    cohorts = {0: (7630,), 248: (7630, 7631)}
    phases = {}
    for phase, dates in cohorts.items():
        exact, evidence = {}, {}
        for date in dates:
            exact[date], evidence[date] = reverse_falls(tiles, date, phase, gates[phase][date])
            print(f"{phase=} {date=} winning roots={len(exact[date])} "
                  f"x/speed pairs={len(evidence[date]['release_position_speed_pairs'])}", file=sys.stderr, flush=True)
        groups = {date: {(x, h[0]) for x, h in roots} for date, roots in exact.items()}
        phases[phase] = dict(reversed=evidence, branches={}, matches=[])
        hits, remaining = {}, MATCH_LIMIT
        for cut in (7620, 7616, 7612, LOCK):
            starts = cap_until(cap_roots(stock, zero, phase), cut)
            releases, branch = release_states(starts, groups, cut, (remaining, MATCH_WIDTH), exact)
            remaining -= branch["advances"]
            phases[phase]["branches"][cut] = branch
            print(f"{phase=} {cut=} new ground advances={branch['advances']} exact matches={len(releases)}",
                  file=sys.stderr, flush=True)
            for (date, x, motion), (prep, ground) in releases.items():
                key = x, (*motion[:6], 0)
                (projection, frame, state), fall = exact[date][key]
                outcome = dict(release=date, release_x=x / 16, release_motion=motion,
                               coast=prep[0], prep=list(prep[1]), ground=list(ground), air=list(fall),
                               phase=phase, cap_to=cut, support_frame=frame, support_x=state[0] / 16,
                               support_y=state[3], support_motion=state[1], projection=projection / 16)
                group = frame, state[0], state[1][:6], state[2:]
                hits.setdefault(group, outcome)
            if hits or remaining <= 0:
                break
        ranked = sorted(hits.values(), key=lambda match: (match["projection"], -match["support_motion"][1]))
        phases[phase]["matches"] = ranked[:32]
        phases[phase]["distinct_matching_supports"] = len(hits)
    return dict(controls=controls, gate_sha256=gate_sha, envelope_receipt_sha256=receipt_sha,
                phases=phases)


def measured_roots():
    path = E132_LOCAL / "trace.csv"
    receipt = E132_LOCAL / "run.json"
    report = json.loads(receipt.read_text())
    tracked = json.loads((ROOT / "experiments/E132-four-two-earlier-roof-force/evidence.json").read_text())
    sha = roof.digest(path)
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    assert report["outputs_sha256"][path.name] == sha
    assert report["hashes_sha256"]["movie"] == "b99164e0af62427c6d02ec3a8b6f1145af6a8f111d83ff48f409f9d7e3229d75"
    assert tracked["verified_force_timer_pairs"] == 76
    assert tracked["outputs"][path.name] == sha and tracked["manifest_sha256"] == roof.digest(receipt)
    initial = {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if int(row["frame"]) == LOCK and row["episode_id"] != "baseline":
                ram = bytes.fromhex(row["ram_hex"])
                mode = tuple(ram[a] for a in (0x723, 0x6D6, 0x71A, 0x71C, 0x70A))
                assert mode == (1, 6, 3, 2, 144)
                x, motion, *vertical = corner.pose(ram)
                assert x == 882 * 16 + 1 and vertical == [0, 32, 0, 0, 248, 255]
                assert (motion[0], motion[2:]) == (40, (40, 1, 1, True, 10))
                initial.setdefault((x, motion), (0, b"", row["episode_id"]))
    assert len(initial) == 64
    prefixes = {}
    for _, _, trial in initial.values():
        movie = E132_LOCAL / "candidates" / f"{trial}.fm2"
        prefixes[trial] = roof.digest(movie)
        assert prefixes[trial] == report["candidate_sha256"][movie.name]
    return initial, dict(trace_sha256=sha, manifest_sha256=roof.digest(receipt),
                         measured_states=len(initial), selected_movie_hashes=prefixes)


def measured_match():
    tiles, _, _, _, controls = setup()
    gates, gate_sha, receipt_sha = load_gates()
    phase, dates = 248, (7630, 7631)
    exact, reversed_evidence = {}, {}
    for date in dates:
        exact[date], reversed_evidence[date] = reverse_falls(tiles, date, phase, gates[phase][date])
    groups = {date: {(x, h[0]) for x, h in roots} for date, roots in exact.items()}
    initial, measured = measured_roots()
    branches, matches, close = {}, {}, {}
    remaining = MATCH_LIMIT
    for cut in (7620, 7616, 7612, LOCK):
        starts = cap_until(initial, cut)
        releases, branch = release_states(starts, groups, cut, (remaining, MATCH_WIDTH), exact)
        remaining -= branch["advances"]
        branches[cut] = branch
        print(f"measured {cut=} ground={branch['advances']} exact={len(releases)}", file=sys.stderr, flush=True)
        for (date, x, motion), (prep, ground) in releases.items():
            (projection, frame, state), fall = exact[date][x, (*motion[:6], 0)]
            match = dict(projection=projection / 16, frame=frame, x=state[0] / 16, y=state[3], motion=state[1],
                         release=date, release_x=x / 16, release_motion=motion, phase=phase,
                         prep=[], coast=0, measured_trial=prep[2], ground=list(ground), air=list(fall))
            matches.setdefault((frame, state), match)
        if branch["nearest"] is not None:
            nearest = branch["nearest"]
            x, h = round(nearest["release_x"] * 16), tuple(nearest["release_motion"])
            close.setdefault((nearest["frame"], x, h),
                             ((0, b"", nearest["measured_trial"]), bytes(nearest["ground"])))
        if matches or remaining <= 0:
            break
    ranked_matches = sorted(matches.values(), key=lambda m: (m["projection"], m["frame"], m["x"], m["motion"]))
    near = None
    if not ranked_matches and close:
        near = air_phase(close, phase, tiles, budget=3_000_000, projection_limit=roof.MOUTH + 4 * 16)
    return dict(controls=controls, gate_sha256=gate_sha, envelope_receipt_sha256=receipt_sha,
                measured=measured, reversed=reversed_evidence, branches=branches, close=near,
                matching_supports=len(matches), matches=ranked_matches[:8])


def export_witness(summary):
    select = summary["matches"]
    if not select:
        comparison = summary.get("close") or {}
        select = [date["best"] for date in comparison.get("dates", {}).values() if date["best"] is not None]
    if not select:
        return dict(exported=0)
    result = []
    for index, candidate in enumerate(sorted(select, key=lambda hit: hit["projection"])[:8], 1):
        source = E132_LOCAL / "candidates" / f"{candidate['measured_trial']}.fm2"
        assert roof.digest(source) == summary["measured"]["selected_movie_hashes"][candidate["measured_trial"]]
        lines = source.read_text().splitlines()
        rows = [idx for idx, line in enumerate(lines) if line.startswith("|")]
        changed = set()
        def put(frame, raw):
            row = rows[frame - 1]
            fields = lines[row].split("|")
            fields[2] = roof.mask(raw)
            lines[row] = "|".join(fields)
            changed.add(frame)
        for frame, raw in enumerate(candidate["ground"] + candidate["air"], LOCK + 1):
            put(frame, raw)
        stop = candidate["frame"]
        assert stop == LOCK + len(changed)
        if candidate["projection"] <= roof.MOUTH / 16:
            parent = corner.pads_from_movie(roof.MOVIE)
            for frame in range(stop + 1, 7711):
                ref = 7659 + frame - stop
                pad = parent[min(ref, 7710) - 1]
                put(frame, sum(1 << bit for bit, char in enumerate(pad) if char != "."))
            put(7710, 4)
        movie = OUT / f"witness-{index:02}.fm2"
        movie.write_text("\n".join(lines) + "\n")
        assert len(rows) == sum(line.startswith("|") for line in movie.read_text().splitlines())
        for before, after in zip(source.read_text().splitlines(), movie.read_text().splitlines()):
            if before.startswith("|"):
                assert before.split("|")[:2] == after.split("|")[:2]
                assert before.split("|")[3:] == after.split("|")[3:]
            else:
                assert before == after
        end = 7935 if candidate["projection"] <= roof.MOUTH / 16 else stop
        target = OUT / f"fceux-witness-{index:02}"
        driver = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
        env = dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy")
        subprocess.run([sys.executable, "-B", str(driver), "--movie", str(movie), "--out",
                        str(target), "--start", str(LOCK), "--end", str(end)], env=env, check=True,
                       stdout=sys.stderr)
        validation = json.loads((target / "validation.json").read_text())
        assert validation["status"] == "complete"
        path = target / "trace.csv"
        assert roof.digest(path) == validation["trace_sha256"]
        with path.open(newline="") as stream:
            frames = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
        release = frames[candidate["release"]]
        support = frames[stop]
        assert roof.position(release) / 16 == candidate["release_x"]
        assert roof.ram_state(release) == tuple(candidate["release_motion"])
        assert roof.position(support) / 16 == candidate["x"]
        assert (support[0x1D], support[0xCE]) == (0, 128)
        projected = roof.optimistic_x(stop, roof.position(support), roof.ram_state(support)[0]) / 16
        assert projected == candidate["projection"]
        pipe = next((frame for frame in sorted(frames) if frames[frame][0x75F] == 7
                     and frames[frame][0x000E] == 3), None)
        ready = next((frame for frame in sorted(frames) if frames[frame][0x75F] == 7
                      and frames[frame][0x075C] == 0 and frames[frame][0x000E] == 8), None)
        result.append(dict(movie=movie.name, movie_sha256=roof.digest(movie),
                           trace_sha256=validation["trace_sha256"], release=roof.pose(release),
                           support=roof.pose(support), candidate=candidate,
                           projected_miss_pixels=projected - roof.MOUTH / 16,
                           world_eight_pipe=pipe, playable_eight_one=ready))
        if not summary["matches"]:
            break
    return dict(exported=len(result), witnesses=result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "envelope", "match", "measured", "replay"))
    args = parser.parse_args()
    operations = {"check": lambda: setup()[-1], "screen": screen, "envelope": force_envelope,
                  "match": stop_match, "measured": measured_match,
                  "replay": lambda: export_witness(json.loads((OUT / "measured.json").read_text()))}
    result = operations[args.stage]()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
