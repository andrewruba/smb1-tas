#!/usr/bin/env python3
"""Bound late first roof supports and their ordinary 4-2 returns."""

import importlib.util
import json
from pathlib import Path
import sys
from traceback import extract_tb


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
LOCAL = HERE.parents[1] / "local/experiments"
PREVIOUS = EXPERIMENTS / "E417-four-two-delayed-slower-roof-envelope"
BOUNDARY, FIRST, PLANNED_LAST, FALLBACK_LAST = 7569, 7570, 7597, 7598
TREADS = {48: 768, 64: 752, 80: 736, 96: 720, 112: 704}
VERTICAL_CAP = 25_000
SPARE = {0: 7, 248: 24}

spec = importlib.util.spec_from_file_location("prior_roof", PREVIOUS / "delayed_slower.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
archive, stairs, jump = prior.archive, prior.early.stairs, prior.archive.jump


def pinned_stairs():
    terrain = stairs.setup_terrain()
    controls = {}
    for label, name, folder, movie_name, evidence_name in (
        ("E310", "E310-four-two-early-main-roof", "fceux-pilot-001", "early-main-roof.fm2", "evidence.json"),
        ("E402", "E402-four-two-left-facing-zero-roof", "fceux-left-b-001", "left-facing-zero-roof.fm2", "evidence.json"),
    ):
        experiment = EXPERIMENTS / name
        movie = experiment / "candidates" / movie_name
        rows, trace_sha = stairs.pinned(LOCAL / label / folder, movie, 7534, 7546)
        source = json.loads((experiment / evidence_name).read_text())
        evidence = source if label == "E310" else source["observation"]
        movie_key = "pilot_movie_sha256" if label == "E310" else "changed_movie_sha256"
        trace_key = "pilot_trace_sha256" if label == "E310" else "changed_trace_sha256"
        assert archive.digest(movie) == evidence[movie_key] and trace_sha == evidence[trace_key]
        poses = {date: stairs.pose(ram) for date, ram in rows.items()}
        for date, pose in poses.items():
            assert pose.x == prior.pace(date) and pose.motion[0] == 40
            assert rows[date][0x0E] == 8 and not rows[date][0x70E]
            if date > 7534:
                assert stairs.wall.step(poses[date - 1], rows[date][0x6FC]) == pose
        assert (poses[7534].state, poses[7534].y) == (0, 64)
        assert (poses[7546].state, poses[7546].y) == (0, 32)
        controls[label] = dict(trace_sha256=trace_sha, movie_sha256=evidence[movie_key], verified_updates=12)

    map_source = EXPERIMENTS / "E025-next-route-tests/roof"
    folder = LOCAL / "E025/roof-fceux-no-ascent-001"
    trace = folder / "trace.csv"
    movie = map_source / "candidates/no-ascent-rb.fm2"
    pinned = json.loads((folder / "validation.json").read_text())
    runtime = json.loads((HERE.parents[1] / "toolchain.json").read_text())
    assert pinned["status"] == "complete" and pinned["original_start"]
    assert pinned["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert pinned["hashes"]["movie"] == archive.digest(movie)
    assert pinned["output_sha256"][trace.name] == archive.digest(trace)
    rows = stairs.trace(trace, 7547, 7549)
    poses = {date: stairs.pose(ram) for date, ram in rows.items()}
    for date in (7548, 7549):
        assert stairs.wall.step(poses[date - 1], rows[date][0x6FC]) == poses[date]
    assert poses[7547].motion[0] == 40 and poses[7548].motion[0] == 0
    assert poses[7548].x == poses[7547].x + 40 - 16 and poses[7549].motion[0] <= 2
    controls["E025_side"] = dict(trace_sha256=pinned["output_sha256"][trace.name],
                                 movie_sha256=pinned["hashes"]["movie"],
                                 position_advance=24, next_raw=poses[7549].motion[0])
    return dict(terrain_sha256=terrain, controls=controls)


def vertical_windows():
    heights = (0, 32, *TREADS, 128, 144, 160, 176)
    windows = {height: {} for height in heights}
    head_states = set()
    advances = 0

    def sample(trajectory, height, kind):
        for age, y, raw, _, _ in trajectory:
            if raw >= 0 and 32 <= height + y <= 36:
                windows[height][kind] = max(age, windows[height].get(kind, 0))

    def move(state, gravity):
        nonlocal advances
        assert advances < VERTICAL_CAP
        advances += 1
        return jump.advance_vertical(*state, gravity)

    profiles = 0
    for fall, speed, rise, low, _ in jump.CLASSES:
        for hold in range(1, (-speed * 256 + rise - 1) // rise + 1):
            profiles += 1
            state, trajectory = (0, speed, 0, 0), []
            for age in range(1, 80):
                state = move(state, rise if age <= hold and state[1] < 0 else fall)
                trajectory.append((age, *state))
                if low == 25 and state[1] < 0:
                    y, _, force, fraction = state
                    head_states.add((age, y, 1, force, fraction))
                if state[0] > 36:
                    break
            else:
                raise AssertionError("Unfinished no-head profile")
            for height in heights:
                sample(trajectory, height, str(fall))

    for previous_age, *state in sorted(head_states):
        trajectory = [(previous_age, *state)]
        for age in range(previous_age + 1, 80):
            state = move(state, 144)
            trajectory.append((age, *state))
            if state[0] > 36:
                break
        else:
            raise AssertionError("Unfinished head-contact profile")
        for height in heights:
            sample(trajectory, height, "head")

    assert profiles == 99
    assert all(not windows[height] for height in heights if height >= 128)
    return windows, dict(vertical_advances=advances, profiles=profiles, granted_head_states=len(head_states))


def physical_deadline(spare):
    receipt = pinned_stairs()
    windows, vertical = vertical_windows()
    solid = stairs.wall.solid
    rows, rising_side_verified, geometry_checks = [], True, 0
    for height, wall in TREADS.items():
        # The tile raises the next tread by 16 pixels. Its right probe
        # stays in that row on the first running rise (height - 5).
        side, foot, inner = wall - 13, wall - 12, wall - 2
        assert solid(wall - 1, height + 32) and not solid(wall - 1, height + 24)
        assert solid(wall, height + 24) and not solid(wall, height + 8)
        assert not solid(wall - 1, height + 19)
        assert foot * 16 - 1 + 40 < inner * 16
        for y in range(height - 5, height):
            assert (y + 32) // 16 == (height + 16) // 16
            assert y % 16 >= 5
            assert solid(wall, y + 32)
            geometry_checks += 1
        y = height - 5
        rise_clear = all(solid(x + 13, y + 24) and not solid(x + 2, y + 24)
                         and not solid(x + 8, y + 18) for x in range(side, side + 3))
        geometry_checks += 9
        rising_side_verified &= rise_clear
        last_open = max(date for date in range(7400, FIRST) if prior.pace(date) - spare < side * 16)
        assert prior.pace(last_open) <= side * 16 + 23
        last_launch = last_open if rise_clear else last_open + 1
        age = max(windows[height].get(key, 0) for key in ("144", "head"))
        rows.append(dict(height=height, right_stop=side, first_rise_y=y,
                         first_rise_side_y=y + 24, first_rise_obstruction=rise_clear,
                         last_launch=last_launch, maximum_age=age,
                         last_roof=last_launch + age - 1))

    # Older raised platforms that could still reach Y32 end on X559.
    # To the west of the tracked columns, even a height-zero departure
    # cannot reach the roof. The west pipe and deeper floor are too low.
    assert solid(559, 64) and not solid(560, 64)
    for x in range(560, 704, 16):
        assert not any(solid(x, y) for y in range(32, 128, 16))
        geometry_checks += 6
    old_west = 512 * 16 - 1 + max(windows[0].values()) * 40
    old_platform = 557 * 16 - 1 + max(windows[32].values()) * 40
    assert max(old_west, old_platform) < prior.FLOOR
    assert solid(768, 64) and not solid(767, 64)
    assert prior.pace(7545) < prior.FLOOR <= prior.pace(7546)
    for x in range(752, prior.pace(FALLBACK_LAST) // 16 + 16, 16):
        assert not solid(x, 56)
        geometry_checks += 1
    last = max(row["last_roof"] for row in rows)
    expected = PLANNED_LAST if rising_side_verified else FALLBACK_LAST
    assert last <= expected
    return last, dict(receipt, **vertical, geometry_checks=geometry_checks, rows=rows,
                      latest=last, first_rise_verified=rising_side_verified,
                      roof_bands=windows, older_west_max_x=old_west / 16,
                      raised_platform_max_x=old_platform / 16)


def masks(phase, goals, previous, remaining):
    reference, release = archive.bit_masks(goals, prior.pace)
    detail = []
    interval, audit = prior.distance_projection(goals, detail)
    reversed_masks, checks = prior.reverse_positions(goals, remaining - audit["relaxations"])
    audit["relaxations"] += checks
    differences, allowed = [], {}
    for date, signed in sorted(interval.items()):
        allowed[date] = {}
        for raw in prior.SPEEDS:
            old = reference[date].get(raw, 0)
            exact = reversed_masks[date].get(raw, 0)
            wide = signed.get(raw, 0)
            if old != exact or (old | exact) & ~wide:
                differences.append((date, raw, old.bit_count(), exact.bit_count(), wide.bit_count()))
            allowed[date][raw] = old | exact
    if differences:
        for date, signed in interval.items():
            for raw, wide in signed.items():
                allowed[date][raw] |= wide

    tails = {(7630, 12): 154, (7631, 10): 184, (7631, 11): 177}
    expected = all(row["cap_maximizes_displacement"]
                   and row["tail_losses"] == [tails.get((row["release"], row["raw"]))]
                   for row in audit["release_pairs"])
    spare = max(max(row["spare"]) for row in audit["release_pairs"])
    audit.update(unexplained_differences=differences, late_tail_as_expected=expected,
                 maximum_spare=spare, expected_spare=SPARE[phase])
    assert audit["relaxations"] <= remaining
    assert all(allowed[BOUNDARY][raw] == reference[BOUNDARY].get(raw, 0) for raw in prior.SPEEDS) or differences
    assert allowed[BOUNDARY][40].bit_count() * 128 >= previous["roots"]["by_date"][str(BOUNDARY)]["full_speed"]
    return allowed, release, audit, detail


def ordinary_window(phase, goals, previous, data, full_speed):
    allowed, release, audit, _ = data
    dates = prior.DATES
    prior.DATES = (BOUNDARY,)
    _, old = prior.seeds(phase, allowed, full_speed, audit)
    boundary = old["by_date"][BOUNDARY]
    if audit["late_tail_as_expected"] and not audit["unexplained_differences"]:
        assert boundary == previous["roots"]["by_date"][str(BOUNDARY)]
    prior.DATES = dates
    origins, roots = prior.seeds(phase, allowed, full_speed, audit)
    admissions = sum(row["full_speed"] + row["slower_grants"] for row in roots["by_date"].values())
    if roots["complete"] and admissions <= prior.ROOT_CAP:
        result = prior.forward(phase, goals, allowed, release, origins)
    else:
        result = dict(interrupted={"limit": "origins"})
    return dict(audit=audit, boundary_7569=boundary, roots=roots, admitted=admissions, forward=result)


def main():
    full_speed, _, controls = prior.controls()
    earlier = json.loads((PREVIOUS / "evidence.json").read_text())
    assert json.loads(json.dumps(controls)) == earlier["controls"]
    opening = json.loads((EXPERIMENTS / "E146-four-two-warp-opening-jumps/evidence.json").read_text())["model"]
    cap_line = controls["delayed"]["cap_line"]
    assert cap_line["cap_anchor"] == opening["terminal_frame"]
    assert cap_line["cap_anchor_x"] == opening["terminal_x"]
    assert archive.digest(HERE.parents[1] / opening["report"]) == opening["report_sha256"]
    _, tiles, prelock = archive.first.prelock.controls()
    prior.START, prior.LAST = BOUNDARY, FALLBACK_LAST
    prior.DATES = range(BOUNDARY, FALLBACK_LAST + 1)
    prior.MOVES = {0: 25_000_000, 248: 75_000_000}
    prior.WIDTH_CAP = 300_000
    builders = {0: archive.zero.backwards, 248: archive.first.phases.grounded.backward_falls}
    targets, audits, phases, remaining = {}, {}, {}, prior.AUDIT_CAP
    for phase, builder in builders.items():
        goals, receipt = builder(tiles)
        expected = {7630: 56} if phase == 0 else {7630: 416, 7631: 528}
        assert {date: len(rows) for date, rows in goals.items()} == expected
        previous = earlier["phases"][str(phase)]
        assert json.loads(json.dumps(receipt)) == previous["fall_gates"]
        targets[phase] = goals
        audits[phase] = masks(phase, goals, previous, remaining)
        remaining -= audits[phase][2]["relaxations"]
        phases[phase] = dict(fall_gates=receipt)
        print(f"Signature {phase} established {sum(expected.values())} previous gates", file=sys.stderr, flush=True)

    last, deadline_problem = FALLBACK_LAST, None
    try:
        assert all(audit[2]["late_tail_as_expected"] and audit[2]["maximum_spare"] == SPARE[phase]
                   for phase, audit in audits.items())
        last, physical = physical_deadline(max(SPARE.values()))
    except AssertionError as error:
        deadline_problem = str(error) or extract_tb(error.__traceback__)[-1].line
        print(f"Physical deadline proof incomplete ({deadline_problem})", file=sys.stderr, flush=True)
        physical = None
    prior.START, prior.LAST = FIRST, last
    prior.DATES = range(FIRST, last + 1)
    for phase, goals in targets.items():
        previous = earlier["phases"][str(phase)]
        phases[phase].update(ordinary_window(phase, goals, previous, audits[phase], full_speed))
        winner = phases[phase]["forward"].get("witness")
        if winner:
            print(json.dumps({"qualifier": winner}), file=sys.stderr, flush=True)

    details = {phase: result[3] for phase, result in audits.items()}
    out = LOCAL / "E421"
    out.mkdir(parents=True, exist_ok=True)
    distances = out / "per-release-distance.json"
    distances.write_text(json.dumps(details, sort_keys=True, separators=(",", ":")) + "\n")
    result = dict(controls=controls, prelock=prelock, physical=physical, deadline_problem=deadline_problem,
                  opening_bound=opening,
                  range=[FIRST, last], phases=phases, movement_caps=prior.MOVES,
                  width_cap=prior.WIDTH_CAP, seconds_per_phase=prior.TIME_CAP,
                  release_distance_sha256=archive.digest(distances))
    print(json.dumps(result, indent=2, sort_keys=True))


def report():
    path = LOCAL / "E421/comparison.json"
    comparison = json.loads(path.read_text())
    for phase in comparison["phases"].values():
        phase["audit"].pop("release_pairs")
        phase["forward"].pop("added_by_date", None)
    comparison.pop("prelock")
    controls = comparison.pop("controls")
    line = controls["delayed"]["cap_line"]
    comparison["cap_line"] = {key: line[key] for key in ("cap_anchor", "cap_anchor_x", "ceiling")}
    comparison["pinned_brake_updates"] = controls["native_pinned_agreement_samples"]
    comparison["comparison_sha256"] = archive.digest(path)
    print(json.dumps(comparison, indent=2, sort_keys=True))


if __name__ == "__main__":
    if sys.argv[1:] == ["--report"]:
        report()
    elif len(sys.argv) == 1:
        main()
    else:
        raise SystemExit("usage: late_support.py [--report]")
