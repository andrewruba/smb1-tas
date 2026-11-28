#!/usr/bin/env python3
"""Rebuild the E230 descent, flag and playable-split facts."""

import json

from contact import EPISODE, MOVIE_SHA, OUT, PARENT, ROOT, earlier, physics, scout


HERE = ROOT / "experiments/E230-one-one-overlooked-flag-descent"
DEFINITION = "ad2b492215eaebe07c6da03455af0c095e36c573"
LEADER = "model-02"


def read_json(path):
    return json.loads(path.read_text())


def trace(path, label=None):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"])
            for row in physics.rows(path) if label is None or row["episode_id"] == label}


def snapshot(ram):
    return dict(x=256 * ram[0x6d] + ram[0x86] + ram[0x400] / 256, y=ram[0xce],
                moving=ram[0x45], speed=physics.signed(ram[0x57]), engine=ram[0x0e],
                position_fraction=ram[0x400], horizontal_force=ram[0x705])


def native(folder):
    manifest = folder / "run.json"
    data = read_json(manifest)
    assert data["status"] == "complete" and data["source"]["commit"] == DEFINITION
    assert (data["counters"]["episodes"], data["counters"]["control_replays"],
            data["counters"]["emulated_frames"]) == (4, 1, 8408)
    for name in ("trace.csv", "milestones.csv", "episodes.csv"):
        assert data["outputs_sha256"][name] == scout.digest(folder / name)
    timings = {}
    for row in physics.rows(folder / "milestones.csv"):
        timings.setdefault(row["episode_id"], {})[row["milestone_id"]] = int(row["frame"])
    expected = {"direct-flag": 1288, "castle": 1414, "timer-write": 1817, "one-two": 2486}
    assert timings["baseline"] == timings["stock-repeat"] == expected
    assert timings["near-edge"] == {"near-edge-pose": 1281}
    assert timings[LEADER] == {"near-edge-pose": 1281, "direct-flag": 1288,
                               "castle": 1415, "timer-write": 1818, "one-two": 2486}
    observed = trace(folder / "trace.csv", LEADER)
    diagnostic = trace(folder / "trace.csv", "near-edge")
    archive = earlier.ARCHIVE / f"scout-{PARENT}-001/milestones.csv"
    row = next(row for row in physics.rows(archive) if row["episode_id"] == EPISODE and row["milestone_id"] == "approach")
    initial = bytes.fromhex(row["ram_hex"])
    assert initial == observed[1278] == diagnostic[1278]
    assert observed[1281] == diagnostic[1281]
    return observed, timings, data["source"], scout.digest(manifest)


def pinned(folder, observed):
    replay = OUT / "fceux-contact-001"
    report, trace_path = replay / "validation.json", replay / "trace.csv"
    data = read_json(report)
    tools = read_json(ROOT / "toolchain.json")
    movie = scout.digest(HERE / "candidates/left-facing-direct-grab.fm2")
    assert movie == scout.digest(folder / "candidates" / f"{LEADER}.fm2") == data["hashes"]["movie"]
    assert data["status"] == "complete" and data["trace_sha256"] == scout.digest(trace_path)
    assert data["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
    assert data["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
    replayed = trace(trace_path)
    assert list(replayed) == list(range(1278, 2521))
    assert len(observed) == 43 and all(replayed[f] == ram for f, ram in observed.items())
    checkpoints = {f: snapshot(replayed[f]) for f in (1278, 1281, 1288, 1413, 1415, 1818, 2486)}
    assert (checkpoints[1281]["x"], checkpoints[1281]["y"], checkpoints[1281]["speed"]) == (3155.9375, 161, 35)
    assert (checkpoints[1288]["x"], checkpoints[1288]["y"], checkpoints[1288]["moving"]) == (3161, 164, 2)
    assert checkpoints[1413]["x"] == 3265.3125
    return dict(movie_sha256=movie, fceux_report_sha256=scout.digest(report), trace_sha256=data["trace_sha256"],
                full_ram_matches=len(observed), checkpoints=checkpoints)


def main():
    model_path = OUT / "model.json"
    model = read_json(model_path)
    assert model["complete"] and len(model["results"]) == 1
    assert model["layers"][-1]["advances"] == 22_572
    assert sum(layer["contacts"] for layer in model["layers"]) == 8
    assert model["results"] == read_json(OUT / "selected.json")
    direct = model["results"][0]
    assert (direct["frame"], direct["y"], direct["projected_timer_start"]) == (1288, 164, 1818)
    folder = OUT / "replay-001"
    observed, timings, source, sha = native(folder)
    verification = pinned(folder, observed)
    print(json.dumps(dict(definition=DEFINITION, archived_start_sha256=MOVIE_SHA,
                          model_sha256=scout.digest(model_path), model_advances=22_572,
                          modeled_direct_contacts=8, modeled_contact=direct,
                          native_manifest_sha256=sha, native_source=source, native_timings=timings,
                          castle_short_pixels=3267 - verification["checkpoints"][1413]["x"],
                          playable_frames_saved=0, pinned=verification), indent=2))


if __name__ == "__main__":
    main()
