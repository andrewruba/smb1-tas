#!/usr/bin/env python3
"""Reproduce measured three-update NES turn evidence."""

from collections import Counter, defaultdict
import json

from turn import OUT, ROOT, earlier, hop, scout


HERE = ROOT / "experiments/E223-eight-four-three-update-turn"
DEFINITION = "7d7efc00f484883bcfcc951b277ec1970d32322c"
LEADER = "p1-si-a8-c0-d0"


def read_json(path):
    return json.loads(path.read_text())


def pose(ram):
    speed, force, _, facing, *_ = hop.ram_state(ram)
    return dict(x=scout.x_ticks(ram) / 16, y=ram[0xce], state=ram[0x1d], speed=speed,
                force=force, facing=facing, camera=scout.camera_x(ram), destination=[ram[0x750], ram[0x751]])


def native(folder, selections):
    manifest = folder / "run.json"
    run = read_json(manifest)
    assert run["status"] == "complete"
    assert run["source"] == {"commit": DEFINITION, "dirty": False}
    assert (run["counters"]["episodes"], run["counters"]["control_replays"]) == (97, 1)
    for filename in ("trace.csv", "milestones.csv", "episodes.csv"):
        assert run["outputs_sha256"][filename] == scout.digest(folder / filename)
    milestones = Counter((row["episode_id"] == "baseline", row["milestone_id"], int(row["frame"]))
                         for row in scout.read_rows(folder / "milestones.csv"))
    assert milestones == {(False, "water-selected", 16516): 96, (True, "water-selected", 16515): 1,
                          (True, "water-pipe", 16549): 1, (True, "playable-water", 16719): 1}
    archive, _ = earlier.archived_roots()
    states = defaultdict(dict)
    for row in scout.read_rows(folder / "trace.csv"):
        if row["episode_id"] != "baseline":
            states[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    assert len(states) == 96
    for label, rows in states.items():
        pick = selections[int(label.split("-")[0][1:]) - 1]
        assert rows[16501] == archive[pick["root"]]
        floor = min(frame for frame in range(16525, 16533) if rows[frame][0x1d] == 0)
        assert floor == pick["floor"] and rows[floor][0xce] == 128
        end = pose(rows[16532])
        assert (end["x"] * 16, end["speed"], end["force"], end["facing"], end["camera"]) == (
            pick["x_ticks"], pick["raw_speed"], pick["force"], pick["facing"], 3345)
        assert end["destination"] == [2, 0]
    closest = states[LEADER][16548]
    assert scout.x_ticks(closest) == min(scout.x_ticks(rows[16548]) for rows in states.values())
    assert (scout.x_ticks(closest), closest[0xce], hop.ram_state(closest)[0]) == (54_725, 85, -24)
    return states[LEADER], scout.digest(manifest)


def pinned(folder, observed):
    replay = OUT / "fceux-return-001"
    path, trace = replay / "validation.json", replay / "trace.csv"
    validation = read_json(path)
    toolchain = read_json(ROOT / "toolchain.json")
    movie = scout.digest(HERE / "candidates/closest-return.fm2")
    assert movie == scout.digest(folder / "candidates" / f"{LEADER}.fm2") == validation["hashes"]["movie"]
    assert validation["status"] == "complete" and validation["trace_sha256"] == scout.digest(trace)
    assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    trace_rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in scout.read_rows(trace)}
    assert list(trace_rows) == list(range(16501, 16724))
    assert len(observed) == 31 and all(trace_rows[f] == ram for f, ram in observed.items())
    for ram in trace_rows.values():
        assert (ram[0x74e], ram[0x0e], ram[0x750], ram[0x751]) not in ((3, 3, 2, 0), (0, 8, 2, 0))
    return dict(movie_sha256=movie, verification_sha256=scout.digest(path),
                trace_sha256=scout.digest(trace), full_ram_matches=len(observed),
                checkpoints={f: pose(trace_rows[f]) for f in (16501, 16516, 16529, 16532, 16548, 16550)})


def main():
    model_path, picks_path = OUT / "screen.json", OUT / "selected.json"
    model, picks = read_json(model_path), read_json(picks_path)
    assert len(model) == 6 and len(picks) == 2
    assert [arm["preparations"] for arm in model] == [0, 196, 177, 0, 1083, 680]
    assert all(arm["qualifying"] == 0 for arm in model)
    assert [arm["loaded"] for arm in model] == [0, 17564, 0, 0, 9919, 0]
    updates = sum(arm["transitions"] for arm in model)
    projected = min(leader["bound_ticks"] for arm in model for leader in arm["leaders"])
    assert updates == 7_257_468 and projected == 54_525
    folder = OUT / "return-001"
    observed, report = native(folder, picks)
    model_groups = [{key: value for key, value in arm.items() if key != "leaders"} for arm in model]
    print(json.dumps(dict(definition=DEFINITION, model_sha256=scout.digest(model_path),
                          selections_sha256=scout.digest(picks_path), groups=model_groups, modeled_updates=updates,
                          projected_x=projected / 16, projected_short_pixels=(projected - hop.MOUTH) / 16,
                          changed_histories=96, first_correct_selection=16516, changed_latches=0,
                          changed_playable_water=0, baseline_latch=16549, baseline_playable_water=16719,
                          actual_short_pixels=(scout.x_ticks(observed[16548]) - hop.MOUTH) / 16,
                          native_manifest_sha256=report, pinned=pinned(folder, observed)), indent=2))


if __name__ == "__main__":
    main()
