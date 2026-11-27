#!/usr/bin/env python3
"""Check the faster NES 4-2 opening and the clip and source observations."""

from collections import Counter
import csv
import json

import carry
import clip
import opening
import pipe
import recover
from opening import HERE, OUT, digest, position, ram_state


OPENING = "j6625-last6654-shift1-right"
CLIP = "j6773-h11-c3-b8-t6790-p1"
RECOVERY = "j6799-p18-a1-h1-t1"


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def point(frame, ram):
    x = position(ram) / 16
    camera = pipe.camera(ram)
    speed, force, cache, facing, moving, _, _ = ram_state(ram)
    return dict(frame=frame, x=x, y=ram[0xCE], camera=camera, separation=x - camera,
                raw_x=speed, x_force=force, cache=cache, facing=facing, moving=moving,
                state=ram[0x1D], side_timer=ram[0x785], pointer=ram[0x750], entrance=ram[0x751])


def batch(label, definition, bound):
    folder = OUT / f"{label}-001"
    path = folder / "run.json"
    record = read(path)
    assert record["status"] == "complete" and record["config"] == definition
    assert (record["counters"]["episodes"], record["counters"]["control_replays"],
            record["counters"]["emulated_frames"]) == (len(definition["trials"]) + 1, 1, bound)
    for name in ("trace.csv", "milestones.csv"):
        assert digest(folder / name) == record["outputs_sha256"][name]
    observations = [(r["episode_id"], r["milestone_id"], int(r["frame"]), bytes.fromhex(r["ram_hex"]))
                    for r in rows(folder / "milestones.csv") if r["episode_id"] != "baseline"]
    counts = Counter(f"{name}/{f}" for _, name, f, _ in observations)
    return dict(manifest_sha256=digest(path), source=record["source"], counters=record["counters"],
                milestones=dict(sorted(counts.items())), hashes=record["hashes_sha256"],
                outputs=record["outputs_sha256"]), observations


def verify(label, source, trial, candidate, frames, count):
    folder = OUT / f"fceux-{label}-001"
    native = OUT / f"{source}-001"
    report = read(folder / "validation.json")
    manifest = read(native / "run.json")
    movie = HERE / "candidates" / f"{candidate}.fm2"
    assert digest(movie) == report["hashes"]["movie"] == manifest["candidate_sha256"][f"{trial}.fm2"]
    assert report["status"] == "complete" and digest(folder / "trace.csv") == report["trace_sha256"]
    pinned = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(folder / "trace.csv")}
    online = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(native / "trace.csv")
              if row["episode_id"] == trial}
    assert len(online) == count and all(len(ram) == 2048 and pinned[f] == ram for f, ram in online.items())
    return dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"], overlap=len(online),
                checkpoints=[point(f, pinned[f]) for f in frames]), pinned


def main():
    assert opening.main() == read(HERE / "model-evidence.json")
    configs = {"carry": (carry.config(), 69746), "clip-model": (clip.config(), 34482),
               "clip-right": (clip.config(), 34482), "recover": (recover.config(), 135668)}
    batches = {label: batch(label, *definition) for label, definition in configs.items()}
    first, _ = verify("opening", "carry", OPENING, "faster-opening",
                       (6618, 6624, 6625, 6632, 6636, 6680, 6774, 6787), 30)
    contact, contact_ram = verify("clip", "clip-model", CLIP, "earlier-clip-floor", (6789, 6796, 6797, 6798), 5)
    trace = batches["clip-model"][1]
    assert [(trial, f) for trial, name, f, _ in trace if name == "clip-floor"] == [(CLIP, 6796)]
    assert all(ram == contact_ram[f] for trial, _, f, ram in trace if trial == CLIP)
    approach, _ = verify("approach", "recover", RECOVERY, "leading-source-approach", (6843, 7149, 7152), 19)
    native_approaches = [dict(trial=trial, **point(f, ram)) for trial, name, f, ram in batches["recover"][1]
                         if name == "source-approach"]
    fastest = max(native_approaches, key=lambda item: item["x"])
    best_separated = max((v for v in native_approaches if int(v["x"]) - v["camera"] >= 132), key=lambda v: v["x"])
    assert (fastest["x"], best_separated["x"]) == (1336.0625, 1332.125)
    pipe_evidence = read(OUT / "pipe-model.json")
    assert pipe_evidence == pipe.model() and not pipe_evidence["leaders"]
    return dict(batches={label: evidence for label, (evidence, _) in batches.items()}, opening_replay=first,
                clip_replay=contact, approach_replay=approach, fastest_approach=fastest,
                best_approach_with_separation=best_separated, down_screen=pipe_evidence)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
