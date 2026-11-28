#!/usr/bin/env python3
"""Reproduce E221 from the archived turn arithmetic and NES replay evidence."""

from collections import Counter, defaultdict
import json

from turn import CAP, DEADLINE, END, FLOOR_CHECK, OUT, ROOT, START, archived_roots, hop, scout


HERE = ROOT / "experiments/E221-eight-four-outbound-turn-recross"
DEFINITION = "9e975b7433e3af40989c15cfb40c3228aeeb0dfe"
LEADER = "p1-si-a8-c0-d0"
MOUTH_TICKS = 3404 * 16 + 15


def read_json(path):
    return json.loads(path.read_text())


def pose(ram):
    speed, force, _, facing, *_ = hop.ram_state(ram)
    return dict(x=scout.x_ticks(ram) / 16, y=ram[0xce], movement_state=ram[0x1d],
                speed=speed, force=force, facing=facing, camera=scout.camera_x(ram),
                destination=[ram[0x750], ram[0x751]])


def native_observations(folder, selections):
    archive, _ = archived_roots()
    observations = defaultdict(dict)
    for row in scout.read_rows(folder / "trace.csv"):
        observations[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    counts = Counter()
    for label, rows in observations.items():
        if label == "baseline":
            continue
        pick = selections[int(label.split("-")[0][1:]) - 1]
        assert rows[START] == archive[pick["root"]], label
        ram = rows[FLOOR_CHECK]
        assert (scout.x_ticks(ram), *hop.ram_state(ram)[:2], ram[0x33]) == (
            pick["x_ticks"], pick["raw_speed"], pick["force"], pick["facing"]), label
        assert (ram[0xce], ram[0x1d], scout.camera_x(ram)) == (128, 0, CAP)
        before, after = rows[16515], rows[16516]
        assert (scout.x_ticks(before), scout.camera_x(before), before[0x750], before[0x751]) == (
            3456 * 16 + 15, 3344, 101, 1)
        assert (scout.x_ticks(after), scout.camera_x(after), after[0x750], after[0x751]) == (
            3457 * 16, 3345, 2, 0)
        counts[scout.x_ticks(rows[DEADLINE])] += 1
    assert counts.total() == 192 and min(counts) == scout.x_ticks(observations[LEADER][DEADLINE])
    return observations[LEADER]


def verify_pinned(folder, observed):
    replay = OUT / "fceux-return-001"
    report, trace = replay / "validation.json", replay / "trace.csv"
    validation = read_json(report)
    toolchain = read_json(ROOT / "toolchain.json")
    movie = scout.digest(HERE / "candidates/closest-return.fm2")
    assert movie == scout.digest(folder / "candidates" / f"{LEADER}.fm2") == validation["hashes"]["movie"]
    assert validation["status"] == "complete" and validation["trace_sha256"] == scout.digest(trace)
    assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    ram = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in scout.read_rows(trace)}
    assert list(ram) == list(range(START, END + 1))
    assert len(observed) == 27 and all(ram[frame] == observation for frame, observation in observed.items())
    for row in ram.values():
        assert (row[0x74e], row[0x0e], row[0x750], row[0x751]) not in ((3, 3, 2, 0), (0, 8, 2, 0))
    return dict(movie_sha256=movie, verification_sha256=scout.digest(report),
                trace_sha256=scout.digest(trace), full_ram_matches=len(observed),
                checkpoints={frame: pose(ram[frame])
                             for frame in (START, 16515, 16516, FLOOR_CHECK, DEADLINE, 16551)})


def main():
    model_path, picks_path = OUT / "screen.json", OUT / "selected.json"
    model, selections = read_json(model_path), read_json(picks_path)
    groups = [dict(hold=int(hold), **{key: value for key, value in group.items() if key != "leaders"})
              for hold, arms in model.items() for group in arms]
    ticks = min(leader["bound_ticks"] for arms in model.values() for group in arms for leader in group["leaders"])
    updates = sum(group["transitions"] for group in groups)
    assert len(groups) == len(selections) == 4 and updates == 13_108_892
    assert all(group["qualifying"] == 0 for group in groups) and ticks == 54_517

    folder = OUT / "return-001"
    manifest = folder / "run.json"
    run = read_json(manifest)
    assert run["status"] == "complete" and run["source"]["commit"] == DEFINITION
    assert (run["counters"]["episodes"], run["counters"]["control_replays"]) == (193, 1)
    for name in ("trace.csv", "milestones.csv", "episodes.csv"):
        assert run["outputs_sha256"][name] == scout.digest(folder / name)
    milestones = Counter((row["episode_id"] == "baseline", row["milestone_id"], int(row["frame"]))
                         for row in scout.read_rows(folder / "milestones.csv"))
    assert milestones == {(False, "water-selected", 16516): 192, (True, "water-selected", 16515): 1,
                          (True, "water-pipe", 16549): 1, (True, "playable-water", 16719): 1}
    observed = native_observations(folder, selections)
    at_gate = observed[DEADLINE]
    assert (scout.x_ticks(at_gate), at_gate[0xce], hop.ram_state(at_gate)[0]) == (54_585, 78, -39)
    pinned = verify_pinned(folder, observed)
    print(json.dumps(dict(definition=DEFINITION, model_sha256=scout.digest(model_path),
                          selected_sha256=scout.digest(picks_path), groups=groups,
                          modeled_updates=updates, projected_x=ticks / 16, modeled_short_pixels=(ticks - MOUTH_TICKS) / 16,
                          changed_histories=192, correct_selections=192, first_selection=16516,
                          changed_latches=0, changed_playable_water=0, actual_short_pixels=(scout.x_ticks(at_gate) - MOUTH_TICKS) / 16,
                          baseline_latch=16549, baseline_playable_water=16719,
                          native_manifest_sha256=scout.digest(manifest), native_source=run["source"],
                          pinned=pinned), indent=2))


if __name__ == "__main__":
    main()
