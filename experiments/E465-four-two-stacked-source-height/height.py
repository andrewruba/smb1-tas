#!/usr/bin/env python3
"""Compare ordinary dry source descents on E463's plant-free NES route."""

from collections import Counter
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E465"
PREVIOUS = HERE.parent / "E455-four-two-descending-source-phase/descent.py"
spec = importlib.util.spec_from_file_location("descent", PREVIOUS)
descent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(descent)
contact, carry, recovery = descent.contact, descent.carry, descent.recovery
E463 = HERE.parent / "E463-four-two-stacked-shore-vine"
MOVIE = E463 / "candidates/stacked-shore-cap.fm2"
OUT_PARENT = OUT.parent / "E463"
BRANCH, ROOT_FRAME, GATE, END = 7099, 7146, 7160, 7163
descent.MOVIE = MOVIE
carry.OUT = OUT


def has_source_plant(ram):
    return any(ram[0x0F + slot] and ram[0x16 + slot] == 13
               and ram[0x6E + slot] * 256 + ram[0x87 + slot] == 1352
               for slot in range(6))


def controls():
    evidence = carry.load(E463 / "evidence.json")
    archived = evidence["capped"]["pinned"]
    pinned, trace_sha = carry.pin_samples(MOVIE, OUT_PARENT / ("pin-" + archived["label"]))
    movie_sha = carry.digest(MOVIE)
    assert (archived["movie_sha256"], archived["trace_sha256"]) == (movie_sha, trace_sha)
    folder = OUT_PARENT / "initial"
    receipt = carry.load(folder / "run.json")
    checksum = carry.digest(folder / "trace.csv")
    rom_sha = carry.load(ROOT / "toolchain.json")["baseline"]["rom_file_sha256"]
    assert receipt["hashes_sha256"]["rom"] == rom_sha
    assert checksum == receipt["outputs_sha256"]["trace.csv"] == evidence["by_batch"]["initial"]["trace_sha256"]
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    expected = {"v7005-n7061a29-f7100a18": {}, archived["label"]: {}}
    for label, frame, ram in carry.observed(folder):
        if label in expected:
            expected[label][frame] = ram
    assert expected.pop(archived["label"]) == pinned
    assert (carry.x16(pinned[BRANCH]), pinned[BRANCH][0xce], pinned[BRANCH][0x1d]) == (19325, 112, 0)
    assert (pinned[BRANCH][0x57], carry.camera(pinned[BRANCH])) == (40, 1076)
    assert all(not has_source_plant(pinned[f]) for f in range(ROOT_FRAME, END + 1))
    for path, expected_sha in recovery.audit.GAME_SOURCE.items():
        assert carry.digest(recovery.audit.GAME_DIR / path) == expected_sha
    return pinned, next(iter(expected.values())), dict(movie_sha256=movie_sha, trace_sha256=trace_sha,
                                                        native_trace_sha256=checksum)


def replay(pinned, early):
    cases = [(f"{jump}-a{hold}", carry.route(BRANCH, END, ((jump, hold),)))
             for jump in (7100, 7101) for hold in range(1, 41)]
    samples, receipt = descent.run("early-height-001", END, cases, ((BRANCH, END),), pinned, 14_000)
    assert samples["7100-a18"] == {frame: early[frame] for frame in range(BRANCH, END + 1)}
    assert samples["7101-a18"] == {frame: pinned[frame] for frame in range(BRANCH, END + 1)}
    return samples, receipt


def source_states(samples, pinned):
    first_stop, first_top, clearance = Counter(), Counter(), Counter()
    best, by_label, roots, eligible = None, {}, {}, {}
    for label, trace in samples.items():
        launch = int(label[:4])
        clear = all(descent.normal(trace[f]) and not trace[f][0x785] for f in range(BRANCH, 7113))
        clearance[launch] += clear
        stop = next((f for f in range(ROOT_FRAME, GATE + 1) if descent.normal(trace[f]) and trace[f][0x785] == 16), None)
        top = next((f for f in range(ROOT_FRAME, GATE + 1)
                    if carry.live(trace[f]) and trace[f][0xce] == 128 and trace[f][0x1d] == 0), None)
        if stop is not None:
            first_stop[launch, stop] += 1
        if top is not None:
            first_top[launch, top] += 1
        if not clear or any(has_source_plant(trace[f]) for f in range(ROOT_FRAME, END + 1)):
            continue
        safe = None
        for frame in range(ROOT_FRAME, GATE + 1):
            ram = trace[frame]
            if not descent.normal(ram) or carry.camera(ram) > contact.CAMERA:
                continue
            row = contact.point(frame, ram) | {"label": label}
            if row["x16"] >= contact.MOUTH and ram[0xce] == 128 and ram[0x1d] == 0:
                eligible.setdefault(label, row)
            if ram[0xce] == 128 and ram[0x1d] == 0:
                rank = lambda point: (point["x16"], -point["frame"])
                if safe is None or rank(row) > rank(safe):
                    safe = row
                if best is None or rank(row) > rank(best):
                    best = row
        state_ram = trace[ROOT_FRAME]
        if (descent.normal(state_ram) and state_ram[0x785] == 0
                and carry.x16(state_ram) == carry.x16(pinned[ROOT_FRAME])
                and carry.signed(state_ram[0x9f]) >= 0):
            state = recovery.state(state_ram)
            roots.setdefault((launch, state), label)
        by_label[label] = dict(first_stop=stop, first_top=top, safe=safe)
    counts = lambda counter: {f"{label}-{frame}": value for (label, frame), value in sorted(counter.items())}
    return roots, by_label, dict(clearance_by_launch=clearance, first_source_stops=counts(first_stop),
                                 first_source_support=dict(counts(first_top)), farthest_camera_safe_support=best,
                                 observed_roots=len(roots), camera_safe_mouths=list(eligible.values()))


def screen(samples, roots, by_label, pinned):
    tiles = recovery.terrain(pinned[ROOT_FRAME])
    collision = recovery.collision_model(tiles)
    recovery.FIRST, recovery.MAX_ADVANCES = ROOT_FRAME, 6_000_000
    recovery.future_reach = contact.foot_reach
    checked, seen = [], set()
    for launch in (7100, 7101):
        possible = [(state, label) for (date, state), label in roots.items() if date == launch]
        early = min(((state, label) for state, label in possible
                     if state not in seen and by_label[label]["first_stop"] is not None),
                    key=lambda pair: pair[0][-1], default=None)
        late = min(((state, label) for state, label in possible
                    if state not in seen and by_label[label]["first_top"] is not None),
                   key=lambda pair: (abs(by_label[pair[1]]["first_top"] - 7155), pair[0][-1]), default=None)
        for origin in (early, late):
            if not origin:
                continue
            state, label = origin
            seen.add(state)
            trace = samples[label]
            assert all(not trace[f][0x723] and not trace[f][0x3a1] and recovery.terrain(trace[f]) == tiles
                       for f in range(ROOT_FRAME, GATE + 1))
            assert all(recovery.check_pair(trace[f - 1], trace[f], collision) is not None
                       for f in range(ROOT_FRAME + 1, GATE + 1))
            checked.append(dict(label=label, root=state, model=recovery.screen({state: label}, collision)))
    return checked


def late_contact_bound(pinned, reset):
    tiles = recovery.terrain(pinned[ROOT_FRAME])
    assert all(tiles[x, y] == 0 for x in recovery.COLUMNS for y in range(48, 160, 16))
    assert all(tiles[x, y] for x in (1344, 1360) for y in range(160, 225, 16))
    dry = recovery.gravity
    returns, max_drop = {}, 0
    for speed in (0, 16, 25):
        first_returns = []
        for hold in range(1, 41):
            current = (128, *dry.leap(speed)[1:])
            for age in range(1, 80):
                after = dry.fall(current, age <= hold)
                max_drop = max(max_drop, after[0] - current[0])
                current = after
                if current[0] >= 128 and current[1] >= 0:
                    first_returns.append(age)
                    break
            else:
                raise AssertionError((speed, hold))
        returns[speed] = min(first_returns)
    assert max_drop == 5
    cap_first_support = BRANCH + (1332 * 16 - carry.x16(pinned[BRANCH]) + contact.CAP - 1) // contact.CAP
    assert cap_first_support + min(returns.values()) > GATE
    # A first deep foot at Y133 or a right-side probe at Y136 needs
    # previous Y >= 128. If the preceding right foot was on this tile,
    # it would already have collided. A late first west correction has
    # to reach the source from at most the last sixteenth of open air.
    first_eligible = reset["earliest_west_reset"]
    right_foot_open = 1332 * 16 - 1
    best_terminal = right_foot_open + contact.CAP - 16 + contact.foot_reach(0, GATE - first_eligible)
    return dict(right_foot_open_x16=right_foot_open, late_reset_earliest=first_eligible,
                terminal_x16_if_prev_foot_open=best_terminal, maximum_dry_drop=max_drop,
                earliest_shallow_support=cap_first_support, earliest_dry_rehop_return_age=returns)


def witness(samples, receipt, by_label):
    options = [(row["safe"]["x16"], -row["first_top"], label) for label, row in by_label.items()
               if label.startswith("7100-") and row["safe"] is not None]
    if not options:
        return None
    _, _, label = max(options)
    movie = OUT / receipt["batch"] / "candidates" / f"{label}.fm2"
    assert carry.digest(movie) == receipt["candidates"][movie.name]
    folder = OUT / f"fceux-{label}"
    if not folder.exists():
        verify = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
        subprocess.run([sys.executable, "-B", str(verify), "--movie", str(movie), "--out", str(folder),
                        "--start", str(BRANCH), "--end", str(END)], cwd=ROOT, check=True,
                       stdout=sys.stderr, env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"))
    pinned, trace_sha = carry.pin_samples(movie, folder)
    assert pinned == samples[label]
    selected = HERE / "candidates/earlier-stacked-source-support.fm2"
    selected.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, selected)
    return dict(label=label, movie=selected.relative_to(HERE).as_posix(), movie_sha256=carry.digest(movie),
                trace_sha256=trace_sha, matching_samples=len(pinned), score=by_label[label],
                checkpoints=[contact.point(f, pinned[f]) for f in (7099, 7100, 7110, 7148, 7149, 7152, 7155)])


def main():
    pinned, early, control_proof = controls()
    samples, receipt = replay(pinned, early)
    roots, by_label, summary = source_states(samples, pinned)
    proof = witness(samples, receipt, by_label)
    del receipt["candidates"]
    reset = contact.reset_bounds(carry.x16(pinned[BRANCH]))
    report = dict(controls=control_proof, receipt=receipt, summary=summary, pinned=proof,
                  selected_cases={key: by_label[key] for key in ("7100-a18", "7100-a19", "7100-a20", "7101-a18")},
                  terminal_reset_bound=reset, late_contact_bound=late_contact_bound(pinned, reset))
    (OUT / "native-report.json").write_text(json.dumps(report, indent=2) + "\n")
    report["ordered"] = screen(samples, roots, by_label, pinned)
    evidence = json.dumps(report, indent=2) + "\n"
    (OUT / "report.json").write_text(evidence)
    sys.stdout.write(evidence)


if __name__ == "__main__":
    main()
