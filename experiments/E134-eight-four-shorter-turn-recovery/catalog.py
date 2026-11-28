#!/usr/bin/env python3
"""Check the shorter stock NES turn and grounded recovery against replay."""

import csv
import json

from recover import BRANCH, END, HERE, MOVIE_SHA, OUT, ROOT, config, digest, ram_state, x_ticks


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def main():
    path = OUT / "recovery-model.json"
    model = json.loads(path.read_text())
    source = OUT / "recovery-001"
    manifest = source / "run.json"
    run = json.loads(manifest.read_text())
    assert run["status"] == "complete" and run["config"] == config(model["arms"])
    assert run["counters"]["episodes"] == 17 and run["counters"]["control_replays"] == 1
    for name in ("trace.csv", "milestones.csv"):
        assert digest(source / name) == run["outputs_sha256"][name]
    events = {(r["episode_id"], r["milestone_id"]): r for r in rows(source / "milestones.csv")}
    final = {r["episode_id"]: bytes.fromhex(r["ram_hex"]) for r in rows(source / "trace.csv")
             if int(r["frame"]) == END}
    for arm in model["arms"]:
        for index, leader in enumerate(arm["leaders"], 1):
            episode = f"j{arm['jump']}-r{index:02d}"
            x, h = x_ticks(final[episode]), ram_state(final[episode])
            assert (x, h[0], h[1], h[3]) == tuple(leader[k] for k in ("x_ticks", "raw_speed", "force", "facing"))
            assert int(events[(episode, "floor")]["frame"]) == arm["ground_on"]
            assert int(events[(episode, "water-loaded")]["frame"]) < END
            assert (final[episode][0x750], final[episode][0x751]) == (2, 0)

    witness = "j16504-r01"
    movie = HERE / "candidates/closest-recovery.fm2"
    directory = OUT / "fceux-near-001"
    verify = json.loads((directory / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert verify["status"] == "complete"
    assert digest(movie) == verify["hashes"]["movie"] == run["candidate_sha256"][witness + ".fm2"]
    assert verify["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert verify["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert verify["trace_sha256"] == digest(directory / "trace.csv")
    pinned = {int(r["frame"]): r["ram_hex"] for r in rows(directory / "trace.csv")}
    native = {int(r["frame"]): r["ram_hex"] for r in rows(source / "trace.csv") if r["episode_id"] == witness}
    assert len(native) == END - BRANCH and all(pinned[frame] == ram for frame, ram in native.items())
    compact = [{key: value for key, value in arm.items() if key not in ("frames", "leaders")} for arm in model["arms"]]
    return dict(parent_movie_sha256=MOVIE_SHA, model_sha256=digest(path),
                parent_trace_sha256=model["parent_trace_sha256"], checked_updates=model["checked_updates"],
                arms=compact, native=dict(manifest_sha256=digest(manifest), counters=run["counters"],
                                          trace_sha256=run["outputs_sha256"]["trace.csv"]),
                replay=dict(hashes=verify["hashes"], trace_sha256=verify["trace_sha256"],
                            matched_full_ram_observations=len(native),
                            loaded_frame=int(events[(witness, "water-loaded")]["frame"]),
                            grounded_frame=int(events[(witness, "floor")]["frame"]),
                            best_recovery=model["arms"][-1]["leaders"][0]))


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
